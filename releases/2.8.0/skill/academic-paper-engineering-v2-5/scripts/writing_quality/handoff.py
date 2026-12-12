"""Read-only adapter for explicit revision, evidence and decision snapshots."""

from bisect import bisect_left
from collections import defaultdict
from hashlib import sha256

from .document import inline_spans


RELATION_KEYS = ("CLM-ID", "SRC-ID", "EVID-ID", "target_atomic_clause", "direction")
EDGE_DETAILS = ("scope", "source_sha256", "strength", "dimensions")


def require_text(value, key):
    if not isinstance(value, str) or not value.strip():
        raise ValueError(f"缺少有效的 {key}")
    return value


def rows(snapshot, key):
    value = snapshot.get(key, [])
    if not isinstance(value, list) or not all(isinstance(row, dict) for row in value):
        raise ValueError(f"{key} 必须是对象列表")
    return value


def validate_anchor(doc, row):
    start, end = row.get("start_byte"), row.get("end_byte")
    quote = require_text(row.get("quote"), "quote")
    if type(start) is not int or type(end) is not int or not 0 <= start < end <= len(doc.raw):
        raise ValueError("位置字节范围无效")
    if doc.raw[start:end] != quote.encode("utf-8"):
        raise ValueError("位置与当前冻结稿字节不符")
    char_start, char_end = (bisect_left(doc.byte_offsets, offset) for offset in (start, end))
    if doc.byte_offsets[char_start] != start or doc.byte_offsets[char_end] != end:
        raise ValueError("位置不在 UTF-8 字符边界")
    block = next((block for block in doc.blocks if block.start <= char_start < char_end <= block.end), None)
    anchor = doc.anchor(char_start, char_end, block)
    citations = []
    if block and block.kind == "prose":
        for span in inline_spans(block.text):
            if span.kind == "citation" and char_start <= block.start + span.start < block.start + span.end <= char_end:
                citations.append(span.text)
    return {"anchor": anchor, "quote": quote, "observed_citations": citations,
            "block_context_sha256": sha256(block.text.encode("utf-8")).hexdigest() if block else None}


def read_snapshot(doc, snapshot):
    if not isinstance(snapshot, dict):
        raise ValueError("台账快照必须是对象")
    if snapshot.get("REV-ID") != doc.revision or snapshot.get("sha256") != doc.digest:
        raise ValueError("台账快照的 REV-ID 或 SHA-256 与稿件不符")

    occurrences, relations, gaps = {}, {}, []
    for row in rows(snapshot, "occurrences"):
        claim = require_text(row.get("CLM-ID"), "CLM-ID")
        identifier = require_text(row.get("id"), "occurrence id")
        key = claim, identifier
        if key in occurrences:
            raise ValueError("同一主张出现 ID 重复")
        if isinstance(row.get("location"), str) and "start_byte" not in row and "end_byte" not in row:
            gaps.append({"CLM-ID": claim, "id": identifier, "legacy_location": row["location"],
                         "reason": "历史文本位置未经当前字节绑定"})
            occurrences[key] = None
            continue
        position = validate_anchor(doc, row)
        if position["anchor"]["block"] is None:
            gaps.append({"CLM-ID": claim, "id": identifier,
                         "reason": "位置通过字节核验但无法绑定单个结构块"})
        for field in ("CIT-IDs", "DATA-IDs"):
            values = row.get(field, [])
            if not isinstance(values, list):
                raise ValueError(f"{field} 必须是列表")
            position[field] = [require_text(value, field) for value in values]
        occurrences[key] = position

    for row in rows(snapshot, "relations"):
        key = require_text(row.get("id"), "relation id")
        if key in relations:
            raise ValueError("关系 ID 重复")
        if not all(isinstance(row.get(field), str) and row[field].strip() for field in RELATION_KEYS):
            gaps.append({"relation_id": key, "CLM-ID": row.get("CLM-ID"),
                         "reason": "关系目标、方向或来源身份缺失"})
        for field in RELATION_KEYS:
            if row.get(field) is not None and not isinstance(row[field], str):
                raise ValueError(f"{field} 必须是文本")
        relations[key] = {field: row.get(field) for field in RELATION_KEYS + EDGE_DETAILS + ("status",)}

    return occurrences, relations, gaps


def position_change(old, new):
    if old is None or new is None:
        return ["unbound_occurrence"]
    fields = ("quote", "block_context_sha256", "observed_citations", "CIT-IDs", "DATA-IDs")
    reasons = [field for field in fields if old[field] != new[field]]
    for field in ("section", "start_byte", "end_byte"):
        if old["anchor"][field] != new["anchor"][field]:
            reasons.append(field)
    return reasons


def snapshot_handoff(old, new, snapshots):
    if snapshots is None:
        return {"scope": "no ledger snapshots supplied", "occurrence_changes": [],
                "relation_review": [], "gaps": [], "coverage_certified": False}
    if not isinstance(snapshots, dict) or not {"old", "new"} <= snapshots.keys():
        raise ValueError("必须提供 old 和 new 台账快照")
    before, old_edges, old_gaps = read_snapshot(old, snapshots["old"])
    after, new_edges, new_gaps = read_snapshot(new, snapshots["new"])

    affected = defaultdict(set)
    occurrence_changes = []
    for key in sorted(before.keys() | after.keys()):
        left, right = before.get(key), after.get(key)
        if key not in before:
            reasons = ["added"]
        elif key not in after:
            reasons = ["removed"]
        else:
            reasons = position_change(left, right)
        if reasons:
            claim, identifier = key
            affected[claim].update(reasons)
            occurrence_changes.append({"CLM-ID": claim, "id": identifier, "observed_changes": reasons,
                                       "before": left, "after": right})

    relation_review = []
    bound_old = {key[0] for key, value in before.items() if value and value["anchor"]["block"] is not None}
    bound_new = {key[0] for key, value in after.items() if value and value["anchor"]["block"] is not None}
    gapped_relations = {gap["relation_id"] for gap in old_gaps + new_gaps if "relation_id" in gap}
    for identifier in sorted(old_edges.keys() | new_edges.keys()):
        left, right = old_edges.get(identifier), new_edges.get(identifier)
        reasons = {"relation_fields_incomplete"} if identifier in gapped_relations else set()
        if left is None:
            reasons.add("added_relation")
        elif right is None:
            reasons.add("removed_relation")
        else:
            reasons.update(field for field in RELATION_KEYS + EDGE_DETAILS + ("status",)
                           if left[field] != right[field])
        for edge in (left, right):
            if edge and isinstance(edge["CLM-ID"], str):
                reasons.update(affected.get(edge["CLM-ID"], ()))
        if old.raw != new.raw:
            if (left and left["CLM-ID"] not in bound_old) or (right and right["CLM-ID"] not in bound_new):
                reasons.add("missing_bound_occurrence")
        if reasons:
            relation_review.append({
                "id": identifier, "observed_changes": sorted(reasons),
                "before_supplied": left, "after_supplied": right,
                "recommended_review": "交原数据、技术或引用角色复核，旧状态仅作快照",
                "relation_status_assessed": False,
            })

    gaps = [{"input": label, **gap} for label, group in (("old", old_gaps), ("new", new_gaps)) for gap in group]
    return {"scope": "supplied occurrences and relation fields only", "occurrence_changes": occurrence_changes,
            "relation_review": relation_review, "gaps": gaps, "coverage_certified": False}


def decision_records(review, source):
    if source is None:
        return []
    if not isinstance(source, dict):
        raise ValueError("修订决定必须是对象")
    if source.get("old") != review["old"] or source.get("new") != review["new"]:
        raise ValueError("修订决定未绑定这两个稿件身份")
    changes = {change["id"] for change in review["changes"]}
    seen, result = set(), []
    for row in rows(source, "decisions"):
        identifier = require_text(row.get("DEC-ID"), "DEC-ID")
        change = require_text(row.get("change_id"), "change_id")
        if identifier in seen or change not in changes:
            raise ValueError("DEC-ID 重复或差异编号未知")
        decision = require_text(row.get("decision"), "decision")
        if decision not in {"accept", "reject", "revise", "defer"}:
            raise ValueError("未知修订决定")
        seen.add(identifier)
        result.append({"DEC-ID": identifier, "change_id": change, "decision": decision,
                       "reason": require_text(row.get("reason"), "reason"),
                       "actor": require_text(row.get("actor"), "actor"),
                       "actor_and_reason_supplied": True, "applied_by_prototype": False})
    return result

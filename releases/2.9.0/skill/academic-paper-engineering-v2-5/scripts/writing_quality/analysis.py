"""Advisory language checks and conservative revision comparison."""

import re
from bisect import bisect_left
from collections import Counter
from difflib import SequenceMatcher
from hashlib import sha256

from .document import CLAUSE_END, SENTENCE_END, inline_spans, masked, split_ranges


RULESET = "wq-alpha-1"
PROFILES = ("general", "review", "experimental")
FILLER = re.compile(r"^(?:总体而言|综上所述|总而言之|值得注意的是|毋庸置疑|it is worth noting that)\s*[,，:：]?\s*", re.I)
VAGUE = re.compile(r"意义重大|十分重要|具有重要意义|产生了深远的影响|发挥了重要作用|具有广阔的应用前景|is of great importance", re.I)
AUTHORITY = re.compile(r"^(?:已有研究|研究|大量研究)(?:表明|显示|证明)|^(?:previous )?studies (?:show|suggest)", re.I)
NAVIGATION = re.compile(r"^(?:首先|其次|最后|一方面|另一方面)[，,:：]")
RESULT = re.compile(r"(?:本文|试验|实验|仿真|模型|结果|数据显示|测得|预测|we measured|our results)", re.I)
NUMBER = r"[+\-−＋－]?[0-9０-９]+(?:[,，][0-9０-９]{3})*(?:[.．][0-9０-９]+)?(?:[eE][+\-−]?[0-9]+)?(?:[ \t]*[×x][ \t]*10[⁻⁺⁰¹²³⁴⁵⁶⁷⁸⁹^+\-0-9{}]+)?"
UNIT = (
    r"个百分点|百分点|percentage[ \t]+points?|％|%|‰|°[CF]|℃|℉|K\b|"
    r"(?:[A-Za-zμµΩ°]+(?:[⁰¹²³⁴⁵⁶⁷⁸⁹⁻⁺]+|\^[+\-−]?\d+)?(?:[/·][A-Za-zμµΩ]+(?:[⁰¹²³⁴⁵⁶⁷⁸⁹⁻⁺]+|\^[+\-−]?\d+)?)*)|"
    r"毫秒|千克|千牛|毫米|厘米|千米|摄氏度|分钟|小时|秒|牛|米|克|年|月|天|度|次|件"
)
KNOWN_UNIT = re.compile(
    r"(?:(?:[kMGTmμµnu]?)(?:N|Pa|W|J|Hz|V|A|s|m|g|L|mol|F|Ω|bar|Wh|B)|"
    r"rpm|dB|psi|ft|lb|h|min|kmol|ppb|ppm|mAh|eV|(?:k|m|G)?bit)", re.I
)
QUANTITY = re.compile(
    rf"(?<![A-Za-z0-9０-９_])(?P<number>{NUMBER}(?:[ \t]*(?:±|–|—|~|～|至|(?<=\d)-(?=\d))[ \t]*{NUMBER})?)"
    rf"(?:(?P<gap>[ \t\u00a0\u202f]*)(?P<unit>{UNIT}))?",
    re.I,
)
SYMBOL = re.compile(r"(?<![A-Za-z0-9_])[A-Za-zα-ωΑ-Ω](?:[_^](?:\{[^{}\r\n]+\}|[+\-A-Za-z0-9_α-ωΑ-Ω]+)|[₀-₉⁰-⁹₊₋⁺⁻]+)|[α-ωΑ-Ω][₀-₉⁰-⁹]+")
SIGNALS = {
    "measurement": re.compile(r"实测|测得|实验(?:结果|测量)|试验(?:结果|测量)|\bmeasur(?:ed|ement)\b|\bobserved\b", re.I),
    "prediction": re.compile(r"模型(?:预测|估算)|预测|仿真|模拟|\b(?:predict(?:s|ed|ion)?|simulat(?:ed|ion)|modeled)\b", re.I),
    "association": re.compile(r"相关(?:性)?|关联|\bcorrelat\w*\b|\bassociated\b", re.I),
    "causality": re.compile(r"导致|引起|致使|所致|归因于|产生了|\bcaus(?:e[ds]?|ing|al)\b|\bleads? to\b", re.I),
    "scope": re.compile(r"(?:条件下|范围内|只适用|仅限|仅在|仅对|限于|当[^。；\r\n]{1,40}时|在[^。；\r\n]{1,40}(?:下|内)|\bonly\b|\bunder\b|\bwithin\b)", re.I),
    "uncertainty": re.compile(r"可能|或许|置信区间|不确定|估计|误差|标准差|大约|(?<!条)约(?=\s*\d)|(?:未|无)显著|\b(?:may|might|uncertain|approximately|confidence interval|standard deviation|not significant)\b", re.I),
    "trend": re.compile(r"增加|增长|升高|降低|下降|减少|\b(?:increas\w*|decreas\w*|reduc\w*)\b", re.I),
    "polarity": re.compile(r"未能|不能|并非|并不|未见|未观察|不存在|不支持|无明显|\b(?:no|not|never|without)\b", re.I),
}
TOKEN_LABELS = {"quantity": "量值或单位", "formula": "公式", "symbol": "科学符号",
                "citation": "引用标记", "term": "登记术语", "link": "链接或交叉引用",
                "code": "行内代码", "opaque_inline": "未解析行内对象"}
MAX_EVENTS = 8_000
DOC_NOTICE = "本工具比较文本与声明的绑定；科学语义、证据支持和论文验收需另行复核。"


def tidy(text):
    return " ".join(text.split())


def finding(code, reason, question, anchor, **details):
    return {"rule": code, "reason": reason, "question": question, "anchor": anchor, **details}


def diagnostics(doc, profile="general"):
    findings = []
    previous = {}
    navigation_run = 0
    for block in doc.blocks:
        if block.kind != "prose":
            navigation_run = 0
            continue
        spans = inline_spans(block.text)
        if any(span.kind == "opaque_inline" for span in spans):
            navigation_run = 0
            continue
        view = masked(block.text, spans)
        positions = [item.start for item in spans]
        nav_in_block = False
        for start, end in split_ranges(view, SENTENCE_END):
            visible = view[start:end]
            leading = len(visible) - len(visible.lstrip())
            sentence = visible.strip()
            offset = start + leading
            substantive = re.sub(r"[\s。，,、！？!?.]+", "", sentence)
            if not substantive:
                continue
            anchor = doc.anchor(block.start + offset, block.start + end, block)
            if len(substantive) >= 24:
                key = block.section, tidy(block.text[start:end])
                if key in previous and block.ordinal != previous[key]["block"]:
                    findings.append(finding("REPEATED_SENTENCE", "同一章节的不同段落出现相同长句",
                                            "两处是否承担不同论证职责？", anchor, earlier=previous[key]))
                else:
                    previous[key] = anchor
            opening = FILLER.match(sentence)
            if opening and VAGUE.search(sentence) and not RESULT.search(sentence):
                findings.append(finding("VAGUE_EVALUATION", "惯用引入后只有未具体化的评价",
                                        "能否指出评价对象、实际发现及适用范围？", anchor))
            if start == 0 and NAVIGATION.match(sentence):
                nav_in_block = True
                if profile != "experimental" and navigation_run >= 2 and not RESULT.search(sentence):
                    findings.append(finding("PARALLEL_OPENINGS", "相邻三个段落都由序列提示语开头",
                                            "这些段落是在组织必要的步骤，还是可以用比较对象直接推进？", anchor))
            # Bibliographic and numeric citations may provide useful local context.
            sentence_spans = spans[bisect_left(positions, start):bisect_left(positions, end)]
            cited = any(item.kind in {"citation", "link"} for item in sentence_spans)
            has_structural_context = any(item.kind in {"formula", "code"} for item in sentence_spans)
            following = view[end:end + 64].lstrip()
            adjacent_source_pointer = False
            if following.startswith(("来源见", "出处见", "参见", "See ")):
                following_end = next((mark.end() for mark in SENTENCE_END.finditer(view, end)), len(view))
                following_spans = spans[bisect_left(positions, end):bisect_left(positions, following_end)]
                adjacent_source_pointer = any(item.kind in {"citation", "link"} for item in following_spans)
            if AUTHORITY.match(sentence) and not cited and not has_structural_context and not adjacent_source_pointer:
                findings.append(finding("CHECK_ATTRIBUTION", "本句泛指研究，当前句未见受支持的引标形式",
                                        "相邻段或表是否已定位来源？如有，应核对实际支持范围。", anchor))
            han = len(re.findall(r"[\u3400-\u9fff]", sentence))
            words = len(re.findall(r"\b[A-Za-z]+\b", sentence))
            if (han > 100 or words > 65) and len(CLAUSE_END.findall(sentence)) >= 3:
                findings.append(finding("DENSE_SENTENCE", "长句含多处分句连接",
                                        "分开报告对象、条件和观察是否更清楚？应保留限定作用域。", anchor))
            if profile == "review" and block.section and block.section[-1] in {"讨论", "Discussion"}:
                if VAGUE.search(sentence) and len(substantive) < 24 and not cited and not RESULT.search(sentence):
                    findings.append(finding("REVIEW_SYNTHESIS", "综述讨论中的短评价未显示比较或来源",
                                            "是否应指出研究间的共识、分歧或口径差异？", anchor))
        navigation_run = navigation_run + 1 if nav_in_block else 0
    return findings


def quantity_parts(match):
    unit = match["unit"] or ""
    if match["gap"] and re.fullmatch(r"[A-Za-z]+", unit) and not KNOWN_UNIT.fullmatch(unit):
        unit = ""
    end = match.end() if unit else match.end("number")
    return match.start(), end, match["number"], unit


def lexical_events(document, blocks, terms_pattern):
    events = []
    for block in blocks:
        if block.kind == "formula_block":
            events.append({"kind": "formula", "literal": block.text,
                           "anchor": document.anchor(block.start, block.end, block),
                           "context": "", "sentence": ""})
        if block.kind != "prose":
            continue
        spans = inline_spans(block.text)
        view = masked(block.text, spans)
        candidates = [(item.kind, item.start, item.end, None, None) for item in spans if item.kind != "escape"]
        symbols = list(SYMBOL.finditer(view))
        numeric_view = list(view)
        for symbol in symbols:
            numeric_view[symbol.start():symbol.end()] = " " * len(symbol[0])
        for match in QUANTITY.finditer("".join(numeric_view)):
            start, end, number, unit = quantity_parts(match)
            candidates.append(("quantity", start, end, number, unit))
        candidates.extend(("symbol", *match.span(), None, None) for match in symbols)
        if terms_pattern:
            candidates.extend(("term", *match.span(), None, None) for match in terms_pattern.finditer(view))
        for group, pattern in SIGNALS.items():
            candidates.extend((group, *match.span(), None, None) for match in pattern.finditer(view))
        # Associate events with their local sentence and clause. These are readable
        # context cues, with no automatic assignment of entities or entailment.
        for kind, start, end, number, unit in sorted(candidates, key=lambda item: (item[1], item[2], item[0])):
            sentence_left = max((mark.end() for mark in SENTENCE_END.finditer(view, max(0, start - 240), start)), default=max(0, start - 240))
            sentence_right = next((mark.end() for mark in SENTENCE_END.finditer(view, end, min(len(view), end + 240))), min(len(view), end + 240))
            clause_left = max((mark.end() for mark in CLAUSE_END.finditer(view, max(sentence_left, start - 100), start)), default=max(sentence_left, start - 100))
            clause_right = next((mark.start() for mark in CLAUSE_END.finditer(view, end, min(sentence_right, end + 100))), min(sentence_right, end + 100))
            event = {
                "kind": kind, "literal": block.text[start:end],
                "anchor": document.anchor(block.start + start, block.start + end, block),
                "context": tidy(block.text[clause_left:clause_right]),
                "sentence": tidy(block.text[sentence_left:sentence_right]),
            }
            if kind == "quantity":
                event.update(number=number, unit=unit)
            events.append(event)
            if len(events) > MAX_EVENTS:
                raise ValueError(f"差异组超过 {MAX_EVENTS} 个保护事件，请按章检查")
    return events


def term_regex(terms):
    if not terms:
        return None
    alternatives = []
    for term in sorted(set(terms), key=lambda value: (-len(value), value)):
        prefix = r"(?<![A-Za-z0-9_])" if term[0].isascii() and term[0].isalnum() else ""
        suffix = r"(?![A-Za-z0-9_])" if term[-1].isascii() and term[-1].isalnum() else ""
        alternatives.append(prefix + re.escape(term) + suffix)
    return re.compile("|".join(alternatives))


def event_delta(before, after):
    kinds = {event["kind"] for event in before + after}
    alerts = []
    for kind in sorted(kinds):
        old = [entry for entry in before if entry["kind"] == kind]
        new = [entry for entry in after if entry["kind"] == kind]
        literals_old = [item["literal"] for item in old]
        literals_new = [item["literal"] for item in new]
        cues = []
        if literals_old != literals_new:
            cues.append("literal_or_order")
        if [(i["literal"], i["context"], i["sentence"]) for i in old] != [
                (i["literal"], i["context"], i["sentence"]) for i in new]:
            cues.append("occurrence_context")
        if kind == "quantity":
            if [(i["number"], i["unit"]) for i in old] != [(i["number"], i["unit"]) for i in new]:
                cues.append("number_unit_binding")
            if Counter(literals_old) == Counter(literals_new) and cues:
                cues.append("same_inventory_check_object")
        if kind == "citation" and literals_old == literals_new and cues:
            cues.append("same_marker_check_claim")
        if cues:
            alerts.append({"kind": kind, "label": TOKEN_LABELS.get(kind, kind),
                           "observed_changes": cues, "before": old, "after": new})
    return alerts


def block_view(doc, block):
    return {"kind": block.kind, "anchor": doc.anchor(block.start, block.end, block),
            "text": block.text}


def compare(old, new, terms=()):
    old_keys = [block.key for block in old.blocks]
    new_keys = [block.key for block in new.blocks]
    # Use exact bytes and section for alignment and normalized line endings
    # solely to identify repeated or relocated content.
    old_content = [(block.kind, block.text.rstrip("\r\n")) for block in old.blocks]
    new_content = [(block.kind, block.text.rstrip("\r\n")) for block in new.blocks]
    old_counts, new_counts = Counter(old_content), Counter(new_content)
    old_refs = [key if old_counts[marker] == new_counts[marker] == 1 else None
                for key, marker in zip(old_keys, old_content)]
    new_refs = [key if old_counts[marker] == new_counts[marker] == 1 else False
                for key, marker in zip(new_keys, new_content)]
    changes = []
    event_count = 0
    terms_pattern = term_regex(terms)
    if old.raw != new.raw or old.format != new.format:
        matcher = SequenceMatcher(None, old_refs, new_refs, autojunk=False)
        for tag, a, b, c, d in matcher.get_opcodes():
            if tag == "equal":
                continue
            left, right = old.blocks[a:b], new.blocks[c:d]
            left_events, right_events = lexical_events(old, left, terms_pattern), lexical_events(new, right, terms_pattern)
            event_count += len(left_events) + len(right_events)
            if event_count > MAX_EVENTS:
                raise ValueError(f"比较超过 {MAX_EVENTS} 个保护事件，请按章检查")
            reasons = ["semantic_review"] if any(block.kind == "prose" for block in left + right) else []
            if any(item["kind"] == "opaque_inline" for item in left_events + right_events):
                reasons.append("unparsed_inline_review")
            if any(block.kind != "prose" for block in left + right):
                reasons.append("structure_or_opaque_bytes")
            if any((old_counts[key] > 1 or new_counts[key] > 1) for key in old_content[a:b] + new_content[c:d]):
                reasons.append("repeated_block_ambiguous")
            if any(key in new_counts for key in old_content[a:b]) or any(key in old_counts for key in new_content[c:d]):
                reasons.append("possible_move_or_realign")
            changes.append({
                "id": f"CHG-{len(changes) + 1:04d}", "operation": tag, "review_reasons": reasons,
                "before": [block_view(old, item) for item in left],
                "after": [block_view(new, item) for item in right],
                "protected_changes": event_delta(left_events, right_events),
            })
    if (old.raw != new.raw or old.format != new.format) and not changes:
        changes.append({"id": "CHG-0001", "operation": "layout_or_encoding",
                        "review_reasons": ["layout_or_format_review"], "before": [], "after": [],
                        "protected_changes": []})
    return {"changes": changes, "byte_identical": old.raw == new.raw, "same_format": old.format == new.format,
            "semantic_verdict": "not assessed", "old": old.identity(), "new": new.identity()}


def configuration(profile, terms):
    return {"profile": profile, "ruleset": RULESET, "terms": sorted(set(terms)),
            "terms_sha256": sha256("\n".join(sorted(set(terms))).encode("utf-8")).hexdigest()}

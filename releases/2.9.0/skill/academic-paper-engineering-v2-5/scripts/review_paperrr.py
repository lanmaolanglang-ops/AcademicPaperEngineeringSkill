"""Offline cross-check of paperRR Chinese text reports and the submitted DOCX."""

import argparse
from bisect import bisect_right
from decimal import Decimal, InvalidOperation
from hashlib import sha256
import re
import sys
import unicodedata
import xml.etree.ElementTree as ET
from zipfile import BadZipFile

from locate_evidence import checked_zip, w
from writing_quality.__main__ import TaskFiles


def require(condition, message):
    if not condition:
        raise ValueError(message)


def compact(text):
    return "".join(unicodedata.normalize("NFKC", text).split())


def capture(text, pattern, label):
    match = re.search(pattern, text)
    require(match, "未找到" + label + "，请人工复核版式")
    return match[1]


def check_displays(cover, header, high, scored):
    """Preserve text-layer figures and flag missing or inconsistent extraction."""
    displays = {}
    for name, match in (
        ("cover", re.search(r"([0-9]+(?:[.][0-9]+)?)%AI特征正文占比", compact(cover))),
        ("overview", re.search(r"AI特征正文占比([0-9]+(?:[.][0-9]+)?)%", header)),
    ):
        value = match[1] if match else None
        agrees = None
        if value is not None:
            shown = Decimal(value)
            half = Decimal(5).scaleb(shown.as_tuple().exponent - 1)
            agrees = abs(shown * scored - 100 * high) <= half * scored
        displays[name] = dict(percent_text=value, agrees_at_precision=agrees)
    return displays


def parse_summary(pages):
    pages = [unicodedata.normalize("NFKC", p) for p in pages]
    top = next((p for p in pages if "计入评分正文" in p and "模型版本" in p), "")
    rules = next((p for p in pages if "判定界线校准" in p and "疑似起点" in p), "")
    if top and "paperRR" not in top and "paperrr.com/" in top and "页码:" in compact(top):
        raise ValueError(
            "旧版打印报告的版式或导入计数可能不同，须核对原页、目录制表位和数学对象，不自动强行匹配"
        )
    require("paperRR" in top and "文本特征检测报告" in top, "需要带可读文本层的完整 paperRR 报告")
    header = compact(top).replace(",", "")
    rules = compact(rules).replace(",", "")
    totals = re.findall(r"([0-9.]+)%([0-9]+)字", header)
    require(len(totals) == 3, "请核查三档统计和报告范围")
    lengths = [int(v) for _, v in totals]
    n = int(capture(header, r"计入评分正文(\d+)字", "计分分母"))
    excluded = int(capture(header, r"排除字数(\d+)字", "排除字数"))
    total = int(capture(header, r"原文字数(\d+)字", "原文字数"))
    require(n > 0 and n == sum(lengths) and total == n + excluded, "字数统计不闭合")
    require(re.search(rf"(?<![0-9]){lengths[2]}/{n}字", header), "概览分子或分母和分布不符")
    for (rate, _), count in zip(totals, lengths):
        require(abs(float(rate) - 100 * count / n) <= 0.00501, "分档占比与字数不符")
    kind = capture(header, r"文稿类型(.+?)模型版本", "文稿类型")
    require("语言中文" in header, "当前仅支持中文计分口径")
    model = capture(top, r"模型版本\s*([^\s]+)", "模型版本")
    threshold = float(capture(rules, r"段落判定界线([0-9.]+)", "显著线"))
    low = float(capture(rules, r"疑似起点([0-9.]+)", "疑似起点"))
    require(0 <= low < threshold <= 100, "阈值无效")
    samples = int(capture(rules, r"人工文本(\d+)篇", "校准样本数"))
    mean = float(capture(header, r"全文AI特征平均分([0-9.]+)分", "全文平均分"))
    size = int(capture(header, r"判定段数(\d+)段", "判定段数"))
    return dict(
        model=model,
        category=kind,
        calibration=samples,
        high_above=threshold,
        suspect_above=low,
        scored=n,
        excluded=excluded,
        blocks=size,
        low=lengths[0],
        suspect=lengths[1],
        high=lengths[2],
        high_percent=float(totals[2][0]),
        text_layer_displays=check_displays(pages[0], header, lengths[2], n),
        mean=mean,
    )


def extract_cards(pdf, pages, size):
    """Read cards in visual order. A paragraph may continue on the next page."""
    marks = re.findall(
        r"第(\d+)段·文本特征(人类特征显著|AI特征疑似|AI特征显著)段落AI特征评分([0-9.]+)分/100",
        compact("\n".join(pages)),
    )
    require([int(n) for n, _, _ in marks] == list(range(1, size + 1)), "评分卡缺失、重复或次序异常")
    cards = []
    reading = False
    for page_number, (page, raw) in enumerate(zip(pdf, pages), 1):
        if "全文句子节奏" in raw:
            break
        for block in sorted(page.get_text("blocks"), key=lambda b: (b[1], b[0])):
            line = compact(block[4])
            if (
                not line
                or line.startswith("paperRR文本特征检测报告")
                or re.match(r"\d+/\d+paperRR/", line)
            ):
                continue
            title = re.fullmatch(r"第(\d+)段·文本特征", line)
            if title:
                idx = len(cards)
                require(idx < size and int(title[1]) == idx + 1, "评分卡编号与版面位置不符")
                _, label, score = marks[idx]
                cards.append(
                    dict(number=idx + 1, page=page_number, score=float(score), label=label, parts=[])
                )
                reading = False
            elif line.startswith("原文证据推高评分线索") or line == "原文与逐词证据":
                require(cards and not cards[-1]["parts"], "原文证据与评分卡无法一一对应")
                reading = True
            elif line.startswith("综合底色合并") or "段落AI特征评分" in line:
                reading = False
            elif reading:
                cards[-1]["parts"].append(line)
                cards[-1]["last_page"] = page_number
    require(size and len(cards) == size and all(c["parts"] for c in cards), "原文证据不完整")
    return cards


def read_docx(payload):
    with checked_zip(payload) as doc:
        data = doc.read("word/document.xml")
    require(b"<!DOCTYPE" not in data and b"<!ENTITY" not in data, "不支持含外部声明的文档")
    body = ET.fromstring(data).find(w("body"))
    require(body is not None, "文档缺少正文")
    lines, locations = [], []
    offset = 0
    paragraph = 0
    for node in body:
        kind = "body"
        if node.tag == w("p"):
            paragraph += 1
        elif node.tag == w("tbl"):
            kind = "table"
        elif node.tag == w("sdt"):
            kind = "content_control"
        else:
            continue
        for p in node.iter(w("p")):
            require(not any(el is not p for el in p.iter(w("p"))), "文本框嵌套段落须人工核查")
            pieces = []
            # Paragraph tab stops are formatting, only a run contributes a tab.
            for run in p.iter(w("r")):
                for item in run:
                    if item.tag == w("t"):
                        pieces.append(item.text or "")
                    elif item.tag in (w("br"), w("tab")):
                        pieces.append("\n" if item.tag == w("br") else "\t")
            text = "".join(pieces)
            lines.append(text)
            locations.append(
                (
                    offset,
                    offset + len(text) + 1,
                    kind,
                    paragraph,
                    p.find(".//{http://schemas.openxmlformats.org/officeDocument/2006/math}oMath")
                    is not None,
                )
            )
            offset += len(text) + 1
    return "\n".join(lines), locations


def bind(cards, info, payload):
    full, locations = read_docx(payload)
    total = info["scored"]
    require(len(full) == total + info["excluded"], "原文字数不同，请核对送检稿和报告版本")
    raw = full[:total]
    if info["excluded"]:
        require(
            raw.endswith("\n") and full[total:].lstrip().startswith("参考文献"),
            "排除范围并非连续的文末参考文献，须人工核验",
        )
    visible, positions = [], []
    for index, ch in enumerate(raw):
        for symbol in compact(ch):
            visible.append(symbol)
            positions.append(index)
    text = "".join(visible)
    boundaries = [0]
    cursor = 0
    for c in cards:
        evidence = "".join(c.pop("parts"))
        require(
            evidence and text.startswith(evidence, cursor),
            f"第 {c['number']} 块与送检稿不符，请核对原页、公式及版式",
        )
        if cursor:
            boundaries.append(positions[cursor])
        cursor += len(evidence)
    require(cursor == len(text), "计分正文尾部缺失或被截断")
    boundaries.append(total)
    counts = dict(low=0, suspect=0, high=0)
    labels = {"low": "人类特征显著", "suspect": "AI特征疑似", "high": "AI特征显著"}
    weighted = 0
    loc = 0
    for c, start, stop in zip(cards, boundaries, boundaries[1:]):
        score = c["score"]
        require(0 <= score <= 100, "评分越界")
        grade = "low"
        if score > info["high_above"]:
            grade = "high"
        elif score > info["suspect_above"]:
            grade = "suspect"
        require(c.pop("label") == labels[grade], "显示分与平台分档有歧义，请按原页复核")
        while loc < len(locations) and locations[loc][1] <= start:
            loc += 1
        ids, structures = [], set()
        for i in range(loc, len(locations)):
            lo, hi, kind, number, math = locations[i]
            if lo >= stop:
                break
            if kind == "body":
                ids.append(number)
            else:
                structures.add(kind)
            if math:
                structures.add("math_in_paragraph")
        c.update(
            grade=grade,
            start=start,
            end=stop,
            length=stop - start,
            body_paragraphs=ids,
            structures=sorted(structures),
            text_sha256=sha256(raw[start:stop].encode()).hexdigest(),
        )
        counts[grade] += stop - start
        weighted += (stop - start) * score
    require(all(info[k] == counts[k] for k in counts), "按块复加与三档字数不符，请人工核定边界")
    require(abs(weighted / total - info["mean"]) <= 0.01001, "加权均分与报告不符")
    return raw


def inspect(files, report, docx, target):
    import fitz

    _, pdf_bytes = files.read(report, limit=100_000_000)
    _, doc_bytes = files.read(docx, limit=100_000_000)
    with fitz.open(stream=pdf_bytes, filetype="pdf") as pdf:
        pages = [page.get_text() for page in pdf]
        summary = parse_summary(pages)
        cards = extract_cards(pdf, pages, summary["blocks"])
    raw = bind(cards, summary, doc_bytes)
    if target is not None:
        cap = int(target * summary["scored"] / 100)
        summary.update(
            target_percent=str(target),
            high_cap=cap,
            excess_at_fixed_length=max(0, summary["high"] - cap),
        )
    return dict(
        report_sha256=sha256(pdf_bytes).hexdigest(),
        docx_sha256=sha256(doc_bytes).hexdigest(),
        summary=summary,
        cards=cards,
    ), raw


def movement(old, new, retained, same_settings):
    """Disjoint accounting. A resegmented passage is never assigned its parent's score."""
    a, b = old["summary"], new["summary"]
    previous = {c["number"]: c for c in old["cards"]}
    current = {c["number"]: c for c in new["cards"]}
    old_ids, new_ids = set(), set()
    unchanged, moved, flips = 0, 0, []
    changed_scores = 0
    for item in retained:
        source = previous[item["old_number"]]
        if not item["same_boundaries"]:
            moved += source["length"]
            continue
        dest = current[item["spans"][0]["number"]]
        require(source["number"] not in old_ids and dest["number"] not in new_ids, "重复匹配")
        require(source["length"] == dest["length"], "整块长度冲突")
        old_ids.add(source["number"])
        new_ids.add(dest["number"])
        unchanged += source["length"]
        changed_scores += int(source["score"] != dest["score"])
        delta = source["length"] * (int(dest["grade"] == "high") - int(source["grade"] == "high"))
        if delta:
            flips.append(dict(previous=source["number"], current=dest["number"], high_delta=delta))

    def remainder(cards, ids):
        return sum(c["length"] for n, c in cards.items() if n not in ids and c["grade"] == "high")

    exact_delta = sum(row["high_delta"] for row in flips)
    other_delta = remainder(current, new_ids) - remainder(previous, old_ids)
    require(exact_delta + other_delta == b["high"] - a["high"], "超线字数变化未闭合")

    def rate(row):
        return Decimal(row["high"]) * 100 / Decimal(row["scored"])

    return dict(
        settings_changed=not same_settings,
        exact_blocks=len(old_ids),
        exact_characters=unchanged,
        exact_score_changes=changed_scores,
        exact_crossings=flips,
        exact_high_delta=exact_delta,
        remaining_high_delta=other_delta,
        retained_resegmented_characters=moved,
        within_line_delta=(b["scored"] - b["high"]) - (a["scored"] - a["high"]),
        raw_delta_pp=round(float(rate(b) - rate(a)), 6),
        displayed_delta_pp=float(Decimal(str(b["high_percent"])) - Decimal(str(a["high_percent"]))),
    )


def compare(old, new, old_text, new_text):
    """Do not assign a score to a partial overlap or count it as a second change."""
    ends = [c["end"] for c in new["cards"]]
    retained, unresolved = [], []
    for before in old["cards"]:
        part = old_text[before["start"] : before["end"]]
        pos = new_text.find(part)
        if pos < 0 or new_text.rfind(part) != pos or old_text.find(part) != old_text.rfind(part):
            unresolved.append(before["number"])
            continue
        stop = pos + len(part)
        first = bisect_right(ends, pos)
        last = bisect_right(ends, stop - 1)
        matches = new["cards"][first : last + 1]
        parts = [
            dict(
                number=c["number"],
                length=min(stop, c["end"]) - max(pos, c["start"]),
                parent_grade=c["grade"],
            )
            for c in matches
        ]
        exact = first == last and matches[0]["length"] == len(part)
        retained.append(dict(old_number=before["number"], same_boundaries=exact, spans=parts))
    a, b = old["summary"], new["summary"]
    keys = ("model", "category", "calibration", "high_above", "suspect_above")
    same_settings = all(a[k] == b[k] for k in keys)
    return dict(
        same_displayed_settings=same_settings,
        movement=movement(old, new, retained, same_settings),
        same_scored_text=old_text == new_text,
        high_delta=b["high"] - a["high"],
        scored_delta=b["scored"] - a["scored"],
        uniquely_retained=retained,
        needs_manual_alignment=unresolved,
    )


def main():
    parser = argparse.ArgumentParser(
        description="离线核对 paperRR 中文报告与送检 Word，按计分块对比两版。"
    )
    parser.add_argument("--allowed-root", required=True, help="任务目录，输入与输出按此目录解析")
    parser.add_argument("--report", required=True, help="本版的 PDF 检测报告")
    parser.add_argument("--docx", required=True, help="本版送检原稿")
    parser.add_argument("--output", required=True, help="新的 JSON 路径，父目录须存在")
    parser.add_argument("--previous-report", help="上一版的 PDF，与上一版 DOCX 配套")
    parser.add_argument("--previous-docx", help="上一版实际送检的 DOCX")
    parser.add_argument("--target-percent", help="0 到 100 的目标占比，只按现有计分字数计算差额")
    args = parser.parse_args()
    if bool(args.previous_docx) != bool(args.previous_report):
        parser.error("上一版必须同时提供 DOCX 和 PDF")
    try:
        target = Decimal(args.target_percent) if args.target_percent is not None else None
        if target is not None:
            require(target.is_finite() and 0 <= target <= 100, "目标百分数应在 0 至 100 之间")
        files = TaskFiles(args.allowed_root)
        current, text = inspect(files, args.report, args.docx, target)
        result = dict(
            schema=1,
            current=current,
            method="DOCX text reconstruction; NFKC non-space PDF match; lengths checked against report totals",
        )
        if args.previous_report:
            old, old_text = inspect(files, args.previous_report, args.previous_docx, target)
            result["previous"] = old
            result["comparison"] = compare(old, current, old_text, text)
            if not result["comparison"]["same_displayed_settings"]:
                print("两次检测的显示设置不同。分别列示，变化量仅供核账。", file=sys.stderr)
        for key, label in (("current", "本版"), ("previous", "前版")):
            if key not in result:
                continue
            figures = result[key]["summary"]["text_layer_displays"]
            if any(f["agrees_at_precision"] is not True for f in figures.values()):
                print(
                    label
                    + "封面或概览的文本层占比缺失或与复算不符，请查看原页及 JSON 中的 text_layer_displays。",
                    file=sys.stderr,
                )
        files.publish(args.output, result)
    except (
        ValueError,
        InvalidOperation,
        KeyError,
        ImportError,
        OSError,
        RuntimeError,
        BadZipFile,
        ET.ParseError,
    ) as exc:
        print(f"核对未完成，请按原报告和送检稿检查。{exc}", file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())

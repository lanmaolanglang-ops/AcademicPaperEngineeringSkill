"""Bounded Markdown/TXT parsing with anchors into the original UTF-8 bytes."""

import re
from array import array
from bisect import bisect_right
from dataclasses import dataclass
from hashlib import sha256


MAX_BYTES = 512 * 1024
MAX_BLOCKS = 800
LINES = re.compile(r"[^\r\n]*(?:\r\n|\r|\n)|[^\r\n]+$")
ATX = re.compile(r"^ {0,3}(#{1,6})(?:[ \t]+(.*)|$)")
SETEXT = re.compile(r"^ {0,3}(=+|-+)[ \t]*$")
FENCE = re.compile(r"^ {0,3}(`{3,}|~{3,})(.*)$")
LIST_OR_QUOTE = re.compile(r"^ {0,3}(?:>|[-+*][ \t]|\d{1,9}[.)][ \t])")
TABLE_CELL = re.compile(r":?-+:?")
REFERENCE = re.compile(r"^ {0,3}\[[^\]\n]+\]:")
RULE = re.compile(r"^ {0,3}(?:(?:\*\s*){3,}|(?:-\s*){3,}|(?:_\s*){3,})$")
HTML_CONTAINER = re.compile(
    r"^ {0,3}<(?P<tag>div|section|article|table|details|pre|script|style)(?=[\s>/])", re.I
)
REFERENCE_HEADING = re.compile(r"(?:参考文献|引用文献|references|bibliography)", re.I)
CITATION = (
    r"\[(?:\^[\w-]+|-?@[^\[\]\r\n]+|\d+(?:\s*[,，;；、–—-]\s*\d+)*)\]"
    r"|［\d+(?:\s*[,，;；、–—-]\s*\d+)*］"
    r"|\\(?:cite|citep|citet)\{[^{}\r\n]+\}"
)
ENVIRONMENT = re.compile(r"^\\begin\{((?:align|equation|gather|multline)\*?)\}$")
INLINE = re.compile(
    r"(?P<escape>\\[\x21-\x2f\x3a-\x40\x5b-\x60\x7b-\x7e](?<!\\\(|\\\[))"
    r"|(?P<code>(?<!`)(?P<ticks>`{1,8})(?!`)[^\r\n]*?(?<!`)(?P=ticks)(?!`))"
    r"|(?P<formula>(?<!\$)(?P<dollars>[$]{1,2})(?!\$)[^$\r\n]+?(?P=dollars)(?!\$)|\\\([^\r\n]+?\\\)|\\\[[^\r\n]+?\\\])"
    r"|(?P<link>!?\[[^\[\]\r\n]*\]\([^()\r\n]*\)|!?\[[^\[\]\r\n]+\]\[[^\[\]\r\n]*\]|<https?://[^<>\s]+>)"
    rf"|(?P<citation>{CITATION})"
    r"|(?P<opaque_inline>https?://[^\s<>()，。；！？、]+|<[^<>\r\n]+>|[\[\]`$]|\\(?:[A-Za-z]+|[()\[\]]))"
)
# Protect layout punctuation around known events without changing their offsets.
SENTENCE_END = re.compile(r"[。！？!?]+|\.(?=\s|$)")
CLAUSE_END = re.compile(r"[，；、。！？!?]+|(?<!\d),|,(?!\d)|;")


@dataclass(frozen=True)
class Block:
    ordinal: int
    kind: str
    section: tuple[str, ...]
    start: int
    end: int
    text: str

    @property
    def key(self):
        return self.kind, self.section, self.text


@dataclass(frozen=True)
class InlineSpan:
    kind: str
    start: int
    end: int
    text: str


def inline_spans(text):
    spans = []
    for match in INLINE.finditer(text):
        kind = match.lastgroup
        # A mixed-width dollar delimiter cannot establish a math span.
        if kind == "formula" and match[0].startswith("$"):
            if match[0].startswith("$$") != match[0].endswith("$$"):
                kind = "opaque_inline"
        spans.append(InlineSpan(kind, *match.span(), match[0]))
    return spans


def masked(text, spans):
    parts = []
    at = 0
    for span in spans:
        parts.extend((text[at:span.start], " " * (span.end - span.start)))
        at = span.end
    parts.append(text[at:])
    return "".join(parts)


def split_ranges(text, separator):
    start = 0
    for match in separator.finditer(text):
        yield start, match.end()
        start = match.end()
    if start < len(text):
        yield start, len(text)


class Document:
    def __init__(self, raw, path, revision):
        if len(raw) > MAX_BYTES:
            raise ValueError(f"稿件超过 {MAX_BYTES} 字节")
        self.raw = raw
        self.text = raw.decode("utf-8")
        if "\0" in self.text:
            raise ValueError("文稿含 NUL 字符")
        self.path = path
        self.revision = revision
        self.digest = sha256(raw).hexdigest()
        self.format = "markdown" if path.lower().endswith(".md") else "txt"
        self.byte_offsets = array("I", [0])
        for char in self.text:
            self.byte_offsets.append(self.byte_offsets[-1] + len(char.encode("utf-8")))
        self.lines = list(LINES.finditer(self.text))
        self.line_starts = [match.start() for match in self.lines]
        self.blocks = self.parse()

    def identity(self):
        return {"REV-ID": self.revision, "path": self.path, "sha256": self.digest,
                "bytes": len(self.raw), "format": self.format}

    def anchor(self, start, end, block=None):
        line = max(0, bisect_right(self.line_starts, start) - 1)
        line_start = self.line_starts[line] if self.line_starts else 0
        return {"REV-ID": self.revision, "sha256": self.digest, "section": list(block.section) if block else [],
                "block": block.ordinal if block else None, "start_byte": self.byte_offsets[start],
                "end_byte": self.byte_offsets[end], "line": line + 1, "column": start - line_start + 1}

    def coverage(self):
        excluded = [block.ordinal for block in self.blocks if block.kind == "prose"
                    and any(span.kind == "opaque_inline" for span in inline_spans(block.text))]
        return {
            "candidate_prose_blocks": sum(block.kind == "prose" for block in self.blocks),
            "structural_blocks": [dict(kind=block.kind, anchor=self.anchor(block.start, block.end, block))
                                  for block in self.blocks if block.kind != "prose"],
            "unparsed_inline_blocks": excluded,
        }

    def parse(self):
        lines = [match[0].rstrip("\r\n") for match in self.lines]
        if lines:
            lines[0] = lines[0].removeprefix("\ufeff")
        blocks, headings = [], []
        markdown = self.format == "markdown"
        reference_section = None
        index = 0
        while index < len(lines):
            line = lines[index]
            end = index + 1
            kind = "prose"
            heading = None
            if not line.strip():
                index = end
                continue
            if markdown:
                kind, end, heading = markdown_block(lines, index)
            if kind == "prose":
                while end < len(lines) and lines[end].strip():
                    next_kind, _, _ = markdown_block(lines, end) if markdown else ("prose", end + 1, None)
                    if next_kind != "prose":
                        break
                    end += 1
            if heading:
                level, title = heading
                headings = [(depth, name) for depth, name in headings if depth < level]
                headings.append((level, title))
                if reference_section is not None and level <= reference_section:
                    reference_section = None
                if REFERENCE_HEADING.fullmatch(title):
                    reference_section = level
            elif reference_section is not None and kind == "prose":
                kind = "bibliography"
            start = self.lines[index].start()
            stop = self.lines[end - 1].end()
            if index == 0 and self.text.startswith("\ufeff"):
                start += 1
            blocks.append(Block(len(blocks) + 1, kind, tuple(name for _, name in headings),
                                start, stop, self.text[start:stop]))
            if len(blocks) > MAX_BLOCKS:
                raise ValueError(f"稿件超过 {MAX_BLOCKS} 个内容块，请按章检查")
            index = end
        return blocks


def markdown_block(lines, index):
    line, end = lines[index], index + 1
    next_line = lines[end] if end < len(lines) else ""
    if index == 0 and line == "---":
        for cursor in range(end, len(lines)):
            if lines[cursor] in {"---", "..."}:
                return "frontmatter", cursor + 1, None
        # A standalone rule at byte zero remains ambiguous.
        return "unclosed_frontmatter", len(lines), None
    fence = FENCE.match(line)
    if fence:
        marker, info = fence.groups()
        closing = re.compile(rf"^ {{0,3}}{marker[0]}{{{len(marker)},}}[ \t]*$")
        for cursor in range(end, len(lines)):
            if closing.fullmatch(lines[cursor]):
                kind = "formula_block" if info.strip().casefold() in {"math", "latex", "tex"} else "code"
                return kind, cursor + 1, None
        return "unclosed_fence", len(lines), None
    stripped = line.strip()
    if stripped.startswith(("$$", r"\[")):
        closing = "$$" if stripped.startswith("$$") else r"\]"
        if len(stripped) > 2 and stripped.endswith(closing):
            return "formula_block", end, None
        for cursor in range(end, len(lines)):
            if lines[cursor].rstrip().endswith(closing):
                return "formula_block", cursor + 1, None
        return "unclosed_formula", len(lines), None
    environment = ENVIRONMENT.fullmatch(stripped)
    if environment:
        ending = r"\end{" + environment[1] + "}"
        for cursor in range(end, len(lines)):
            if lines[cursor].strip() == ending:
                return "formula_block", cursor + 1, None
        return "unclosed_formula", len(lines), None
    heading = ATX.match(line)
    if heading:
        title = re.sub(r"[ \t]+#+[ \t]*$", "", heading[2] or "").strip()
        return "heading", end, (len(heading[1]), title)
    if "|" in line and "|" in next_line:
        cells = next_line.strip().removeprefix("|").removesuffix("|").split("|")
    else:
        cells = []
    if cells and all(TABLE_CELL.fullmatch(cell.strip()) for cell in cells):
        end += 1
        while end < len(lines) and "|" in lines[end] and lines[end].strip():
            end += 1
        return "table", end, None
    if stripped.startswith("<!--"):
        while "-->" not in lines[end - 1] and end < len(lines):
            end += 1
        return "html", end, None
    html = HTML_CONTAINER.match(line)
    if html and not line.rstrip().endswith("/>"):
        # Preserve opaque containers across blank lines. Nested/unclosed
        # containers conservatively extend coverage to their closing line/EOF.
        tag = re.escape(html["tag"])
        markers = re.compile(rf"<(/?){tag}(?=[\s>/])[^>]*>", re.I)
        depth = 0
        for cursor in range(index, len(lines)):
            for marker in markers.finditer(lines[cursor]):
                if not marker[0].endswith("/>"):
                    depth += -1 if marker[1] else 1
            if depth <= 0 and (cursor > index or ">" in line):
                return "html", cursor + 1, None
        return "unclosed_html", len(lines), None
    if RULE.fullmatch(line):
        return "rule", end, None
    if (LIST_OR_QUOTE.match(line) or line.startswith(("    ", "\t")) or stripped.startswith("<")
            or REFERENCE.match(line) or stripped.startswith((":::", "{%"))):
        # Keep lazy continuations in the same opaque block.
        while end < len(lines) and lines[end].strip():
            end += 1
        return "container", end, None
    underline = SETEXT.fullmatch(next_line)
    if underline:
        return "heading", end + 1, (1 if underline[1][0] == "=" else 2, stripped)
    return "prose", end, None

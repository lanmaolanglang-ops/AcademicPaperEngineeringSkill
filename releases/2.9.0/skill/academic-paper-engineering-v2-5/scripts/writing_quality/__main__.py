"""Command-line entry point for the isolated prototype."""

import argparse
import json
import os
import stat
import sys
import tempfile
from pathlib import Path

from .analysis import DOC_NOTICE, PROFILES, compare, configuration, diagnostics
from .document import MAX_BYTES, Document
from .handoff import decision_records, require_text, snapshot_handoff


MAX_REPORT_BYTES = 32 * 1024 * 1024

def inside(root, path):
    if not path.is_relative_to(root):
        raise ValueError("路径超出允许根目录")
    return path


class TaskFiles:
    def __init__(self, root):
        self.root = Path(root).resolve(strict=True)
        if not self.root.is_dir():
            raise ValueError("允许根目录必须是目录")
        self.inputs = {}
        self.limits = {}

    def read(self, name, limit=MAX_BYTES):
        path = Path(name)
        resolved = inside(self.root, (self.root / path).resolve(strict=True))
        if not resolved.is_file():
            raise ValueError("输入必须为普通文件")
        with resolved.open("rb") as handle:
            if not stat.S_ISREG(os.fstat(handle.fileno()).st_mode):
                raise ValueError("输入必须为普通文件")
            data = handle.read(limit + 1)
        if len(data) > limit:
            raise ValueError(f"输入超过 {limit} 字节")
        if path in self.inputs and self.inputs[path] != (resolved, data):
            raise ValueError("检查期间输入发生变化")
        self.inputs[path] = resolved, data
        self.limits[path] = limit
        return resolved.relative_to(self.root).as_posix(), data

    def document(self, name, revision):
        path, data = self.read(name)
        if Path(path).suffix.lower() not in {".md", ".txt"}:
            raise ValueError("稿件格式仅支持 .md 和 .txt")
        return Document(data, path, require_text(revision, "REV-ID"))

    def json_input(self, name, limit=MAX_BYTES):
        if name is None:
            return None
        _, data = self.read(name, limit)
        parsed = json.loads(data.decode("utf-8-sig"), object_pairs_hook=unique_fields,
                            parse_constant=reject_nonfinite)
        if parsed is None:
            raise ValueError("JSON 输入不得为 null")
        return parsed

    def publish(self, name, report):
        path = self.root / name
        parent = inside(self.root, path.parent.resolve(strict=True))
        target = parent / path.name
        if not path.name or target.suffix.lower() != ".json":
            raise ValueError("输出必须使用新的 .json 文件名")
        if target.exists() or target.is_symlink():
            raise ValueError("输出已存在，请另选新文件名")
        # Stage a complete report, then create a second name atomically.
        # A filesystem without hard links fails before a destination is visible.
        temporary = None
        try:
            with tempfile.NamedTemporaryFile(mode="w", encoding="utf-8", newline="\n",
                                             dir=parent, prefix=".wq-", delete=False) as handle:
                temporary = Path(handle.name)
                json.dump(report, handle, ensure_ascii=False, indent=2, allow_nan=False)
                handle.write("\n")
                handle.flush()
                if os.fstat(handle.fileno()).st_size > MAX_REPORT_BYTES:
                    raise ValueError("报告过大，请按章检查")
                os.fsync(handle.fileno())
            for source in tuple(self.inputs):
                self.read(source, self.limits[source])
            os.link(temporary, target)
        finally:
            if temporary is not None:
                temporary.unlink(missing_ok=True)


def unique_fields(pairs):
    fields = {}
    for key, value in pairs:
        if key in fields:
            raise ValueError(f"JSON 字段重复: {key}")
        fields[key] = value
    return fields


def reject_nonfinite(value):
    raise ValueError(f"JSON 非有限值: {value}")


def registered_terms(raw):
    if raw is None:
        return []
    if (not isinstance(raw, list) or len(raw) > 200
            or not all(isinstance(term, str) and term == term.strip() and 0 < len(term) <= 80
                       and term.isprintable() for term in raw)):
        raise ValueError("术语表须为最多 200 个非空、无首尾空白的单行字符串")
    return raw


def build_parser():
    parser = argparse.ArgumentParser(description="离线学术文本质量原型")
    modes = parser.add_subparsers(dest="mode", required=True)
    for name in ("diagnose", "compare"):
        mode = modes.add_parser(name)
        mode.add_argument("--allowed-root", required=True)
        mode.add_argument("--output", required=True)
        mode.add_argument("--profile", choices=PROFILES, default="general")
        mode.add_argument("--terms", help="相对于允许根的 JSON 术语数组")
    modes.choices["diagnose"].add_argument("--input", required=True)
    modes.choices["diagnose"].add_argument("--rev", required=True)
    revision = modes.choices["compare"]
    revision.add_argument("--before", required=True)
    revision.add_argument("--after", required=True)
    revision.add_argument("--old-rev", required=True)
    revision.add_argument("--new-rev", required=True)
    revision.add_argument("--snapshots", help="旧、新台账快照片段")
    revision.add_argument("--decisions", help="与两个稿件及差异标识绑定的作者决定")
    return parser


def execute(args, files):
    terms = registered_terms(files.json_input(args.terms))
    report = {"schema_version": 1, "mode": args.mode, "configuration": configuration(args.profile, terms),
              "scope_notice": DOC_NOTICE}
    if args.mode == "diagnose":
        doc = files.document(args.input, args.rev)
        report.update(document=doc.identity(), coverage=doc.coverage(),
                      findings=diagnostics(doc, args.profile))
    else:
        old = files.document(args.before, args.old_rev)
        new = files.document(args.after, args.new_rev)
        if old.revision == new.revision and (old.raw != new.raw or old.path != new.path):
            raise ValueError("不同稿件身份须绑定各自 REV-ID")
        review = compare(old, new, terms)
        report.update(revision=review, coverage={"old": old.coverage(), "new": new.coverage()},
                      findings={"old": diagnostics(old, args.profile), "new": diagnostics(new, args.profile)},
                      author_review=decision_records(review, files.json_input(args.decisions)),
                      ledger_handoff=snapshot_handoff(old, new, files.json_input(args.snapshots)))
    return report


def main():
    args = build_parser().parse_args()
    try:
        files = TaskFiles(args.allowed_root)
        report = execute(args, files)
        files.publish(args.output, report)
        return 0
    except (ValueError, OSError, RuntimeError) as error:
        print(f"失败: {error}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())

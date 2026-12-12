"""Run the opt-in writing review workflow and emit a revision-bound advisory handoff."""

import argparse
import sys
from hashlib import sha256

from writing_quality.__main__ import MAX_REPORT_BYTES, TaskFiles, execute
from writing_quality.handoff import require_text


def handoff(report):
    if report["mode"] == "diagnose":
        return {"review_roles": [], "basis": "diagnostic observations only",
                "retained_relations_require_scope_review": False}
    review = report["revision"]
    kinds = {entry["kind"] for group in review["changes"] for entry in group["protected_changes"]}
    reasons = {reason for group in review["changes"] for reason in group["review_reasons"]}
    relations = report["ledger_handoff"]["relation_review"]
    changed = not review["byte_identical"] or not review["same_format"]
    roles = []
    if changed or relations:
        # An opaque difference or lexical miss can still affect any evidence role.
        roles = ["04 data_auditor", "05 academic_reviewer", "06 citation_checker"]
    return {"review_roles": roles, "protected_kinds": sorted(kinds), "review_reasons": sorted(reasons),
            "relation_review_ids": [row["id"] for row in relations],
            "retained_relations_require_scope_review": changed,
            "basis": "local comparison and supplied snapshots only"}


def parser():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("stage", choices=("draft", "diagnose", "revision", "verify"))
    p.add_argument("--enabled", action="store_true")
    for option in ("allowed-root", "output", "current", "rev", "before", "old-rev",
                   "terms", "snapshots", "decisions", "req", "report", "report-sha256"):
        p.add_argument("--" + option)
    p.add_argument("--profile", choices=("general", "review", "experimental"), default="general")
    return p


def verify(args, files):
    require_text(args.report, "--report")
    require_text(args.report_sha256, "--report-sha256")
    if any((args.before, args.old_rev, args.terms, args.snapshots, args.decisions)):
        raise ValueError("verify 只核登记报告和当前稿")
    path, raw = files.read(args.report, limit=MAX_REPORT_BYTES)
    if sha256(raw).hexdigest() != args.report_sha256:
        raise ValueError("报告与登记的 SHA-256 不符")
    report = files.json_input(args.report, limit=MAX_REPORT_BYTES)
    metadata = report.get("pilot") if isinstance(report, dict) else None
    current = files.document(args.current, args.rev).identity()
    embedded = None
    if isinstance(report, dict):
        if report.get("mode") == "diagnose":
            embedded = report.get("document")
        elif report.get("mode") == "compare" and isinstance(report.get("revision"), dict):
            embedded = report["revision"].get("new")
    if (not isinstance(metadata, dict) or metadata.get("schema") != 1
            or metadata.get("stage") not in {"draft", "diagnose", "revision"}
            or metadata.get("REQ-ID") != args.req or metadata.get("current") != current or embedded != current
            or metadata.get("semantic_review_performed") is not False
            or metadata.get("paper_gate_assessed") is not False):
        raise ValueError("试点报告与当前请求、稿件身份或报告契约不符")
    files.publish(args.output, {"schema_version": 1, "report": path, "sha256": args.report_sha256,
                                "REQ-ID": args.req, "current": current, "identity_verified": True,
                                "semantic_review_performed": False, "paper_gate_assessed": False})


def main(argv=None):
    args = parser().parse_args(argv)
    if not args.enabled:
        print("Writing quality pilot disabled")
        return 0
    try:
        for field in ("allowed_root", "output", "current", "rev", "req"):
            require_text(getattr(args, field), "--" + field.replace("_", "-"))
        files = TaskFiles(args.allowed_root)
        if args.stage == "verify":
            verify(args, files)
            return 0
        if args.report or args.report_sha256:
            raise ValueError("报告核验参数只用于 verify")
        args.mode = "compare" if args.stage == "revision" else "diagnose"
        if args.mode == "compare":
            require_text(args.before, "--before")
            require_text(args.old_rev, "--old-rev")
            args.after, args.new_rev = args.current, args.rev
        else:
            if any((args.before, args.old_rev, args.snapshots, args.decisions)):
                raise ValueError("前稿、台账快照与决定只用于 revision")
            args.input = args.current
        report = execute(args, files)
        report["pilot"] = {"schema": 1, "stage": args.stage, "REQ-ID": args.req,
                           "current": report["revision"]["new"] if args.mode == "compare" else report["document"],
                           "upstream": handoff(report), "semantic_review_performed": False,
                           "paper_gate_assessed": False}
        files.publish(args.output, report)
        return 0
    except (ValueError, OSError, RuntimeError) as error:
        print(f"失败: {error}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())

"""Command-line entry point for audio annotation QA."""

from __future__ import annotations

from pathlib import Path
import argparse

from .annotation_checker import load_annotations, validate_annotations
from .audio_checker import scan_audio_directory
from .report_generator import generate_reports


def run_qc(audio_dir: Path, annotations_path: Path, output_dir: Path) -> tuple[int, dict[str, Path]]:
    audio_records, audio_issues = scan_audio_directory(audio_dir)
    annotations = load_annotations(annotations_path)
    annotation_issues = validate_annotations(annotations, audio_records)
    issues = audio_issues + annotation_issues
    report_paths = generate_reports(audio_records, annotations, issues, output_dir)
    high_issue_count = sum(1 for issue in issues if issue.issue_level == "high")
    return high_issue_count, report_paths


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Run QA checks for a Chinese/multilingual audio annotation batch."
    )
    parser.add_argument("--audio-dir", type=Path, required=True, help="Directory containing audio files.")
    parser.add_argument(
        "--annotations",
        type=Path,
        required=True,
        help="Path to annotations.jsonl or annotations.json.",
    )
    parser.add_argument(
        "--out-dir",
        type=Path,
        default=Path("data/reports"),
        help="Directory where QA reports will be written.",
    )
    parser.add_argument(
        "--fail-on-high",
        action="store_true",
        help="Return a non-zero exit code if high-severity issues are found.",
    )
    return parser


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    high_issue_count, report_paths = run_qc(args.audio_dir, args.annotations, args.out_dir)

    print("QA completed.")
    print(f"High-severity issues: {high_issue_count}")
    for label, path in report_paths.items():
        print(f"{label}: {path}")

    if args.fail_on_high and high_issue_count:
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())


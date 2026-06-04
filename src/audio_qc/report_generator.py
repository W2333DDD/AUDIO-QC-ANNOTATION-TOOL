"""Report writers for audio annotation QA."""

from __future__ import annotations

from collections import Counter
from pathlib import Path
import csv

from .label_stats import build_summary, calculate_quality_scores
from .models import Issue


ISSUE_FIELDS = [
    "audio_id",
    "file_name",
    "segment_index",
    "issue_code",
    "issue_level",
    "source",
    "issue_message",
    "suggested_action",
]

QUALITY_FIELDS = ["audio_id", "file_name", "quality_score", "band", "issue_count", "issue_codes"]


def write_issue_csv(issues: list[Issue], output_path: Path) -> None:
    output_path.parent.mkdir(parents=True, exist_ok=True)
    with output_path.open("w", newline="", encoding="utf-8-sig") as handle:
        writer = csv.DictWriter(handle, fieldnames=ISSUE_FIELDS)
        writer.writeheader()
        for issue in issues:
            writer.writerow(issue.to_row())


def write_quality_csv(scores: list[dict[str, object]], output_path: Path) -> None:
    output_path.parent.mkdir(parents=True, exist_ok=True)
    with output_path.open("w", newline="", encoding="utf-8-sig") as handle:
        writer = csv.DictWriter(handle, fieldnames=QUALITY_FIELDS)
        writer.writeheader()
        for score in scores:
            writer.writerow({field: score.get(field, "") for field in QUALITY_FIELDS})


def _counter_table(counter: Counter[str], empty_message: str = "No records.") -> str:
    if not counter:
        return empty_message
    lines = ["| Value | Count |", "| --- | ---: |"]
    for key, value in counter.most_common():
        lines.append(f"| {key} | {value} |")
    return "\n".join(lines)


def _quality_table(scores: list[dict[str, object]], limit: int = 10) -> str:
    if not scores:
        return "No samples."
    lines = [
        "| Audio | Score | Band | Issues |",
        "| --- | ---: | --- | --- |",
    ]
    for sample in scores[:limit]:
        lines.append(
            "| {file_name} | {quality_score} | {band} | {issue_codes} |".format(
                file_name=sample.get("file_name", ""),
                quality_score=sample.get("quality_score", ""),
                band=sample.get("band", ""),
                issue_codes=sample.get("issue_codes", ""),
            )
        )
    return "\n".join(lines)


def _recommendations(summary: dict[str, object]) -> list[str]:
    issue_summary = summary["issue_summary"]
    by_code = issue_summary["by_code"]
    recommendations: list[str] = []
    if by_code.get("T001", 0):
        recommendations.append("Prioritize empty transcripts before model-training handoff.")
    if by_code.get("T003", 0) or by_code.get("T002", 0):
        recommendations.append("Re-check timestamp boundaries and segment splitting rules.")
    if by_code.get("L001", 0) or by_code.get("L002", 0):
        recommendations.append("Tighten label guidelines for accent, noise, speech rate, emotion, pause, and intonation.")
    if by_code.get("A002", 0) or by_code.get("A005", 0):
        recommendations.append("Normalize audio export settings and file naming before annotation starts.")
    if by_code.get("M001", 0) or by_code.get("M002", 0):
        recommendations.append("Sync the audio manifest and annotation manifest before review.")
    if not recommendations:
        recommendations.append("No blocking QA issues were found in this batch.")
    return recommendations


def write_summary_markdown(
    summary: dict[str, object],
    quality_scores: list[dict[str, object]],
    output_path: Path,
) -> None:
    issue_summary = summary["issue_summary"]
    label_counts = summary["label_counts"]
    review_statuses = summary["review_statuses"]

    lines = [
        "# Audio Annotation QA Summary",
        "",
        "## Batch Overview",
        "",
        f"- Audio files: {summary['total_audio_files']}",
        f"- Annotation records: {summary['total_annotation_records']}",
        f"- Segments: {summary['total_segments']}",
        f"- Total issues: {sum(issue_summary['by_level'].values())}",
        "",
        "## Issues By Severity",
        "",
        _counter_table(issue_summary["by_level"]),
        "",
        "## Issues By Code",
        "",
        _counter_table(issue_summary["by_code"]),
        "",
        "## Review Status",
        "",
        _counter_table(review_statuses),
        "",
        "## Lowest Quality Samples",
        "",
        _quality_table(quality_scores),
        "",
        "## Label Distribution",
        "",
    ]

    for label_name, counter in label_counts.items():
        lines.extend([f"### {label_name}", "", _counter_table(counter), ""])

    lines.extend(["## Recommendations", ""])
    for recommendation in _recommendations(summary):
        lines.append(f"- {recommendation}")

    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text("\n".join(lines) + "\n", encoding="utf-8")


def generate_reports(
    audio_records: list[dict[str, object]],
    annotations: list[dict[str, object]],
    issues: list[Issue],
    output_dir: Path,
) -> dict[str, Path]:
    output_dir.mkdir(parents=True, exist_ok=True)
    issue_csv = output_dir / "qc_report.csv"
    quality_csv = output_dir / "quality_scores.csv"
    summary_md = output_dir / "qc_summary.md"

    summary = build_summary(audio_records, annotations, issues)
    quality_scores = calculate_quality_scores(audio_records, annotations, issues)

    write_issue_csv(issues, issue_csv)
    write_quality_csv(quality_scores, quality_csv)
    write_summary_markdown(summary, quality_scores, summary_md)

    return {
        "issue_csv": issue_csv,
        "quality_csv": quality_csv,
        "summary_md": summary_md,
    }


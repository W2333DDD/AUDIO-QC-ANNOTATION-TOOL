"""Batch-level statistics for reports."""

from __future__ import annotations

from collections import Counter, defaultdict

from .constants import PENALTY_BY_CODE, REQUIRED_SEGMENT_LABELS
from .models import Issue


def _text(value: object) -> str:
    return "" if value is None else str(value)


def iter_segments(annotations: list[dict[str, object]]):
    for record in annotations:
        segments = record.get("segments")
        if not isinstance(segments, list):
            continue
        for segment in segments:
            if isinstance(segment, dict):
                yield record, segment


def count_label_values(annotations: list[dict[str, object]]) -> dict[str, Counter[str]]:
    counts: dict[str, Counter[str]] = {label: Counter() for label in REQUIRED_SEGMENT_LABELS}
    for _, segment in iter_segments(annotations):
        for label in REQUIRED_SEGMENT_LABELS:
            value = _text(segment.get(label)).strip() or "(missing)"
            counts[label][value] += 1
    return counts


def summarize_issues(issues: list[Issue]) -> dict[str, Counter[str]]:
    return {
        "by_level": Counter(issue.issue_level for issue in issues),
        "by_code": Counter(issue.issue_code for issue in issues),
        "by_source": Counter(issue.source for issue in issues),
    }


def count_review_statuses(annotations: list[dict[str, object]]) -> Counter[str]:
    return Counter(_text(record.get("review_status") or "pending") for record in annotations)


def calculate_quality_scores(
    audio_records: list[dict[str, object]],
    annotations: list[dict[str, object]],
    issues: list[Issue],
) -> list[dict[str, object]]:
    samples: dict[str, dict[str, object]] = {}

    for record in audio_records:
        file_name = _text(record.get("file_name"))
        if file_name:
            samples[file_name] = {
                "audio_id": _text(record.get("audio_id")),
                "file_name": file_name,
                "quality_score": 100,
                "issue_count": 0,
                "issue_codes": [],
                "band": "pass",
            }

    for record in annotations:
        file_name = _text(record.get("file_name"))
        if file_name and file_name not in samples:
            samples[file_name] = {
                "audio_id": _text(record.get("audio_id")),
                "file_name": file_name,
                "quality_score": 100,
                "issue_count": 0,
                "issue_codes": [],
                "band": "pass",
            }

    for issue in issues:
        key = issue.file_name or issue.audio_id or "(batch)"
        if key not in samples:
            samples[key] = {
                "audio_id": issue.audio_id,
                "file_name": issue.file_name,
                "quality_score": 100,
                "issue_count": 0,
                "issue_codes": [],
                "band": "pass",
            }
        sample = samples[key]
        sample["quality_score"] = max(
            0,
            int(sample["quality_score"]) - PENALTY_BY_CODE.get(issue.issue_code, 5),
        )
        sample["issue_count"] = int(sample["issue_count"]) + 1
        issue_codes = sample["issue_codes"]
        if isinstance(issue_codes, list):
            issue_codes.append(issue.issue_code)

    for sample in samples.values():
        score = int(sample["quality_score"])
        if score >= 90:
            sample["band"] = "pass"
        elif score >= 70:
            sample["band"] = "light_review"
        elif score >= 40:
            sample["band"] = "needs_review"
        else:
            sample["band"] = "high_risk"
        codes = sample["issue_codes"]
        if isinstance(codes, list):
            sample["issue_codes"] = ",".join(sorted(set(codes)))

    return sorted(
        samples.values(),
        key=lambda item: (int(item["quality_score"]), _text(item.get("file_name"))),
    )


def build_summary(
    audio_records: list[dict[str, object]],
    annotations: list[dict[str, object]],
    issues: list[Issue],
) -> dict[str, object]:
    issue_summary = summarize_issues(issues)
    total_segments = sum(1 for _ in iter_segments(annotations))
    return {
        "total_audio_files": len(audio_records),
        "total_annotation_records": len(annotations),
        "total_segments": total_segments,
        "issue_summary": issue_summary,
        "label_counts": count_label_values(annotations),
        "review_statuses": count_review_statuses(annotations),
    }


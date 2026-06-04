"""Annotation file loading and validation."""

from __future__ import annotations

from pathlib import Path
import json

from .constants import (
    ALLOWED_LABELS,
    MAX_SEGMENT_DURATION_SECONDS,
    MIN_SEGMENT_DURATION_SECONDS,
    REQUIRED_SEGMENT_LABELS,
    REVIEW_STATUSES,
)
from .models import Issue


def load_annotations(path: Path) -> list[dict[str, object]]:
    if not path.exists():
        raise FileNotFoundError(f"Annotation file does not exist: {path}")

    suffix = path.suffix.lower()
    if suffix == ".jsonl":
        records: list[dict[str, object]] = []
        with path.open("r", encoding="utf-8") as handle:
            for line_number, line in enumerate(handle, start=1):
                stripped = line.strip()
                if not stripped:
                    continue
                try:
                    value = json.loads(stripped)
                except json.JSONDecodeError as exc:
                    raise ValueError(f"Invalid JSON on line {line_number}: {exc}") from exc
                if not isinstance(value, dict):
                    raise ValueError(f"Line {line_number} must be a JSON object.")
                records.append(value)
        return records

    if suffix == ".json":
        with path.open("r", encoding="utf-8") as handle:
            value = json.load(handle)
        if isinstance(value, list):
            return value
        if isinstance(value, dict) and isinstance(value.get("items"), list):
            return value["items"]
        raise ValueError("JSON annotations must be a list or an object with an items list.")

    raise ValueError("Only .jsonl and .json annotation files are supported.")


def _text(value: object) -> str:
    return "" if value is None else str(value)


def _to_float(value: object) -> float | None:
    try:
        return float(value)
    except (TypeError, ValueError):
        return None


def _issue(
    record: dict[str, object],
    issue_code: str,
    issue_level: str,
    issue_message: str,
    suggested_action: str,
    segment_index: int | str = "",
) -> Issue:
    return Issue(
        audio_id=_text(record.get("audio_id")),
        file_name=_text(record.get("file_name")),
        issue_code=issue_code,
        issue_level=issue_level,
        issue_message=issue_message,
        suggested_action=suggested_action,
        source="annotation",
        segment_index=str(segment_index),
    )


def validate_annotations(
    annotations: list[dict[str, object]],
    audio_records: list[dict[str, object]],
) -> list[Issue]:
    issues: list[Issue] = []
    audio_by_file = {_text(record.get("file_name")): record for record in audio_records}
    annotated_files: set[str] = set()
    seen_audio_ids: set[str] = set()

    for record_index, record in enumerate(annotations, start=1):
        audio_id = _text(record.get("audio_id"))
        file_name = _text(record.get("file_name"))
        if audio_id in seen_audio_ids:
            issues.append(
                _issue(
                    record,
                    "Q002",
                    "medium",
                    f"Duplicate audio_id found: {audio_id}.",
                    "Merge duplicate annotations or assign unique audio IDs.",
                )
            )
        if audio_id:
            seen_audio_ids.add(audio_id)

        if not file_name:
            issues.append(
                _issue(
                    record,
                    "M001",
                    "high",
                    "Annotation record has no file_name.",
                    "Add the referenced audio file name.",
                )
            )
        elif file_name not in audio_by_file:
            issues.append(
                _issue(
                    record,
                    "M001",
                    "high",
                    f"Referenced audio file is missing: {file_name}.",
                    "Restore the audio file or remove this annotation from the batch.",
                )
            )
        else:
            annotated_files.add(file_name)

        status = _text(record.get("review_status") or "pending")
        if status not in REVIEW_STATUSES:
            issues.append(
                _issue(
                    record,
                    "Q001",
                    "low",
                    f"Unknown review_status: {status}.",
                    "Use pending, approved, needs_review, or rejected.",
                )
            )

        segments = record.get("segments")
        if not isinstance(segments, list) or not segments:
            issues.append(
                _issue(
                    record,
                    "T006",
                    "high",
                    f"Annotation record {record_index} has no segments.",
                    "Add at least one segment with timestamps and transcript.",
                )
            )
            continue

        valid_ranges: list[tuple[float, float, int]] = []
        duration = _to_float(audio_by_file.get(file_name, {}).get("duration_seconds"))

        for segment_index, segment in enumerate(segments):
            if not isinstance(segment, dict):
                issues.append(
                    _issue(
                        record,
                        "T006",
                        "high",
                        "Segment must be a JSON object.",
                        "Replace malformed segment data with a structured segment object.",
                        segment_index,
                    )
                )
                continue

            start = _to_float(segment.get("start"))
            end = _to_float(segment.get("end"))
            transcript = _text(segment.get("transcript")).strip()

            if not transcript:
                issues.append(
                    _issue(
                        record,
                        "T001",
                        "high",
                        "Transcript is empty.",
                        "Send this item back for transcription or mark it explicitly as unintelligible.",
                        segment_index,
                    )
                )

            if start is None or end is None or start >= end:
                issues.append(
                    _issue(
                        record,
                        "T002",
                        "high",
                        f"Invalid timestamp range: start={segment.get('start')}, end={segment.get('end')}.",
                        "Fix timestamps so start and end are numeric and start is before end.",
                        segment_index,
                    )
                )
            else:
                segment_duration = end - start
                valid_ranges.append((start, end, segment_index))

                if duration is not None and end > duration + 0.01:
                    issues.append(
                        _issue(
                            record,
                            "T003",
                            "high",
                            f"Segment end {end:.3f}s exceeds audio duration {duration:.3f}s.",
                            "Review audio segmentation and timestamp boundaries.",
                            segment_index,
                        )
                    )

                if (
                    segment_duration < MIN_SEGMENT_DURATION_SECONDS
                    or segment_duration > MAX_SEGMENT_DURATION_SECONDS
                ):
                    issues.append(
                        _issue(
                            record,
                            "T005",
                            "low",
                            f"Unusual segment duration: {segment_duration:.3f}s.",
                            "Confirm the segment boundary is intentional.",
                            segment_index,
                        )
                    )

            for label_name in REQUIRED_SEGMENT_LABELS:
                raw_value = segment.get(label_name)
                label_value = _text(raw_value).strip()
                if not label_value:
                    issues.append(
                        _issue(
                            record,
                            "L001",
                            "medium",
                            f"Missing required label: {label_name}.",
                            "Fill every required prosodic and audio-quality label.",
                            segment_index,
                        )
                    )
                elif label_value not in ALLOWED_LABELS[label_name]:
                    allowed = ", ".join(sorted(ALLOWED_LABELS[label_name]))
                    issues.append(
                        _issue(
                            record,
                            "L002",
                            "medium",
                            f"Invalid {label_name} label: {label_value}.",
                            f"Use one of: {allowed}.",
                            segment_index,
                        )
                    )

        for previous, current in zip(sorted(valid_ranges), sorted(valid_ranges)[1:]):
            previous_start, previous_end, previous_index = previous
            current_start, current_end, current_index = current
            if current_start < previous_end - 0.01:
                issues.append(
                    _issue(
                        record,
                        "T004",
                        "medium",
                        (
                            f"Overlapping segments: #{previous_index} "
                            f"({previous_start:.3f}-{previous_end:.3f}) and "
                            f"#{current_index} ({current_start:.3f}-{current_end:.3f})."
                        ),
                        "Check whether this is true overlap or a segmentation mistake.",
                        current_index,
                    )
                )

    for audio_record in audio_records:
        file_name = _text(audio_record.get("file_name"))
        if file_name and file_name not in annotated_files:
            issues.append(
                Issue(
                    audio_id=_text(audio_record.get("audio_id")),
                    file_name=file_name,
                    issue_code="M002",
                    issue_level="medium",
                    issue_message="Audio file has no annotation record.",
                    suggested_action="Create an annotation record or remove the unused audio from this batch.",
                    source="annotation",
                )
            )

    return issues


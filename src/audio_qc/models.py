"""Small data models used across the QA pipeline."""

from __future__ import annotations

from dataclasses import asdict, dataclass


@dataclass(frozen=True)
class Issue:
    audio_id: str
    file_name: str
    issue_code: str
    issue_level: str
    issue_message: str
    suggested_action: str
    source: str
    segment_index: str = ""

    def to_row(self) -> dict[str, str]:
        return asdict(self)


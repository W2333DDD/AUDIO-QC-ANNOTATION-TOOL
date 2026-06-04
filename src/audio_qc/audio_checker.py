"""Audio file metadata checks."""

from __future__ import annotations

from pathlib import Path
import wave

from .constants import (
    ALLOWED_CHANNELS,
    FILENAME_PATTERN,
    FULLY_INSPECTED_EXTENSIONS,
    MAX_AUDIO_DURATION_SECONDS,
    SUPPORTED_EXTENSIONS,
    SUPPORTED_SAMPLE_RATES,
)
from .models import Issue


def _new_issue(
    path: Path,
    issue_code: str,
    issue_level: str,
    issue_message: str,
    suggested_action: str,
) -> Issue:
    return Issue(
        audio_id=path.stem,
        file_name=path.name,
        issue_code=issue_code,
        issue_level=issue_level,
        issue_message=issue_message,
        suggested_action=suggested_action,
        source="audio",
    )


def read_wav_metadata(path: Path) -> dict[str, float | int | str]:
    with wave.open(str(path), "rb") as wav_file:
        frame_count = wav_file.getnframes()
        sample_rate = wav_file.getframerate()
        duration_seconds = frame_count / sample_rate if sample_rate else 0
        return {
            "sample_rate": sample_rate,
            "channels": wav_file.getnchannels(),
            "sample_width_bytes": wav_file.getsampwidth(),
            "frame_count": frame_count,
            "duration_seconds": round(duration_seconds, 3),
        }


def inspect_audio_file(path: Path) -> tuple[dict[str, object], list[Issue]]:
    issues: list[Issue] = []
    extension = path.suffix.lower()
    metadata: dict[str, object] = {
        "audio_id": path.stem,
        "file_name": path.name,
        "path": str(path),
        "extension": extension,
        "file_size_bytes": path.stat().st_size,
        "sample_rate": "",
        "channels": "",
        "duration_seconds": "",
    }

    if extension not in SUPPORTED_EXTENSIONS:
        issues.append(
            _new_issue(
                path,
                "A001",
                "high",
                f"Unsupported audio extension: {extension or '(none)'}",
                "Convert the file to wav, mp3, or m4a before annotation.",
            )
        )
        return metadata, issues

    if not FILENAME_PATTERN.match(path.name):
        issues.append(
            _new_issue(
                path,
                "A005",
                "low",
                "File name does not match language_region_id.ext.",
                "Rename the file, for example zh_bj_001.wav.",
            )
        )

    if extension not in FULLY_INSPECTED_EXTENSIONS:
        issues.append(
            _new_issue(
                path,
                "A006",
                "low",
                f"{extension} metadata is extension-checked only in the stdlib build.",
                "Use the WAV workflow for full local metadata QA, or add an audio metadata dependency.",
            )
        )
        return metadata, issues

    try:
        wav_metadata = read_wav_metadata(path)
    except (wave.Error, EOFError, OSError) as exc:
        issues.append(
            _new_issue(
                path,
                "A000",
                "high",
                f"Audio file cannot be read as WAV: {exc}",
                "Check whether the file is corrupted or incorrectly encoded.",
            )
        )
        return metadata, issues

    metadata.update(wav_metadata)
    sample_rate = int(wav_metadata["sample_rate"])
    channels = int(wav_metadata["channels"])
    duration = float(wav_metadata["duration_seconds"])

    if sample_rate not in SUPPORTED_SAMPLE_RATES:
        issues.append(
            _new_issue(
                path,
                "A002",
                "medium",
                f"Unexpected sample rate: {sample_rate} Hz.",
                "Resample or confirm this sample rate is accepted by the task guideline.",
            )
        )

    if duration <= 0 or duration > MAX_AUDIO_DURATION_SECONDS:
        issues.append(
            _new_issue(
                path,
                "A003",
                "high",
                f"Abnormal audio duration: {duration:.3f} seconds.",
                "Check file integrity or re-segment the audio.",
            )
        )

    if channels not in ALLOWED_CHANNELS:
        issues.append(
            _new_issue(
                path,
                "A004",
                "medium",
                f"Unexpected channel count: {channels}.",
                "Convert to mono or stereo unless the task specifically requires this format.",
            )
        )

    return metadata, issues


def scan_audio_directory(audio_dir: Path) -> tuple[list[dict[str, object]], list[Issue]]:
    audio_records: list[dict[str, object]] = []
    issues: list[Issue] = []

    if not audio_dir.exists():
        raise FileNotFoundError(f"Audio directory does not exist: {audio_dir}")

    for path in sorted(audio_dir.rglob("*")):
        if not path.is_file():
            continue
        metadata, file_issues = inspect_audio_file(path)
        audio_records.append(metadata)
        issues.extend(file_issues)

    return audio_records, issues


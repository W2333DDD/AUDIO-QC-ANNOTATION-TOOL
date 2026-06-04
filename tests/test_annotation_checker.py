from __future__ import annotations

from pathlib import Path
import sys
import unittest


ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from audio_qc.annotation_checker import validate_annotations


class AnnotationCheckerTests(unittest.TestCase):
    def test_flags_empty_transcript_invalid_timestamp_and_missing_label(self) -> None:
        audio_records = [
            {
                "audio_id": "zh_bj_001",
                "file_name": "zh_bj_001.wav",
                "duration_seconds": 2.0,
            }
        ]
        annotations = [
            {
                "audio_id": "zh_bj_001",
                "file_name": "zh_bj_001.wav",
                "review_status": "pending",
                "segments": [
                    {
                        "start": 1.0,
                        "end": 0.5,
                        "transcript": "",
                        "accent": "northern_mandarin",
                        "noise": "low",
                        "speech_rate": "normal",
                        "emotion": "neutral",
                        "pause": "none",
                        "intonation": "",
                    }
                ],
            }
        ]

        codes = {issue.issue_code for issue in validate_annotations(annotations, audio_records)}

        self.assertIn("T001", codes)
        self.assertIn("T002", codes)
        self.assertIn("L001", codes)

    def test_flags_audio_without_annotation(self) -> None:
        audio_records = [
            {
                "audio_id": "zh_bj_001",
                "file_name": "zh_bj_001.wav",
                "duration_seconds": 2.0,
            }
        ]
        annotations: list[dict[str, object]] = []

        codes = {issue.issue_code for issue in validate_annotations(annotations, audio_records)}

        self.assertIn("M002", codes)


if __name__ == "__main__":
    unittest.main()


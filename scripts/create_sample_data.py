from __future__ import annotations

from pathlib import Path
import json
import math
import struct
import wave


ROOT = Path(__file__).resolve().parents[1]
AUDIO_DIR = ROOT / "data" / "audio"
ANNOTATION_DIR = ROOT / "data" / "annotations"


def write_tone(path: Path, duration_seconds: float, sample_rate: int, frequency: float) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    frame_count = int(duration_seconds * sample_rate)
    amplitude = 0.18

    with wave.open(str(path), "wb") as wav_file:
        wav_file.setnchannels(1)
        wav_file.setsampwidth(2)
        wav_file.setframerate(sample_rate)
        for frame_index in range(frame_count):
            t = frame_index / sample_rate
            value = int(32767 * amplitude * math.sin(2 * math.pi * frequency * t))
            wav_file.writeframesraw(struct.pack("<h", value))


def build_annotations() -> list[dict[str, object]]:
    return [
        {
            "audio_id": "zh_bj_001",
            "file_name": "zh_bj_001.wav",
            "language": "zh",
            "region_or_dialect": "Beijing Mandarin",
            "segments": [
                {
                    "start": 0.0,
                    "end": 2.4,
                    "transcript": "今天的天气挺好的，我们下午去公园吧。",
                    "accent": "northern_mandarin",
                    "noise": "low",
                    "speech_rate": "normal",
                    "emotion": "neutral",
                    "pause": "none",
                    "intonation": "falling",
                    "disfluency": [],
                }
            ],
            "annotator_id": "ann_001",
            "review_status": "approved",
            "notes": "Clean sample.",
        },
        {
            "audio_id": "zh_sc_002",
            "file_name": "zh_sc_002.wav",
            "language": "zh",
            "region_or_dialect": "Sichuan Mandarin",
            "segments": [
                {
                    "start": 0.0,
                    "end": 2.0,
                    "transcript": "",
                    "accent": "sichuanese_accent",
                    "noise": "medium",
                    "speech_rate": "fast",
                    "emotion": "happy",
                    "pause": "short_pause",
                    "intonation": "rising",
                    "disfluency": ["filled_pause"],
                }
            ],
            "annotator_id": "ann_002",
            "review_status": "pending",
            "notes": "Transcript intentionally left empty for QA demo.",
        },
        {
            "audio_id": "zh_yue_003",
            "file_name": "zh_yue_003.wav",
            "language": "zh",
            "region_or_dialect": "Cantonese-accented Mandarin",
            "segments": [
                {
                    "start": 0.3,
                    "end": 9.8,
                    "transcript": "这个价格我觉得还可以再商量一下。",
                    "accent": "cantonese_accent",
                    "noise": "traffic_noise",
                    "speech_rate": "normal",
                    "emotion": "uncertain",
                    "pause": "long_pause",
                    "intonation": "",
                    "disfluency": [],
                }
            ],
            "annotator_id": "ann_003",
            "review_status": "needs_review",
            "notes": "Timestamp and label problems are intentional.",
        },
        {
            "audio_id": "badname004",
            "file_name": "badname004.wav",
            "language": "zh",
            "region_or_dialect": "Unknown",
            "segments": [
                {
                    "start": 0.0,
                    "end": 1.5,
                    "transcript": "请把这份文件发给我。",
                    "accent": "standard_mandarin",
                    "noise": "super_loud",
                    "speech_rate": "normal",
                    "emotion": "neutral",
                    "pause": "none",
                    "intonation": "flat",
                    "disfluency": [],
                }
            ],
            "annotator_id": "ann_004",
            "review_status": "pending",
            "notes": "Bad file name, unsupported sample rate, and invalid noise label.",
        },
        {
            "audio_id": "zh_tw_005",
            "file_name": "zh_tw_005.wav",
            "language": "zh",
            "region_or_dialect": "Taiwan Mandarin",
            "segments": [
                {
                    "start": 0.0,
                    "end": 1.6,
                    "transcript": "我等一下再回你电话。",
                    "accent": "taiwan_mandarin",
                    "noise": "none",
                    "speech_rate": "normal",
                    "emotion": "neutral",
                    "pause": "none",
                    "intonation": "falling",
                    "disfluency": [],
                },
                {
                    "start": 1.2,
                    "end": 2.6,
                    "transcript": "现在有一点不方便。",
                    "accent": "taiwan_mandarin",
                    "noise": "none",
                    "speech_rate": "normal",
                    "emotion": "neutral",
                    "pause": "short_pause",
                    "intonation": "falling",
                    "disfluency": [],
                },
            ],
            "annotator_id": "ann_005",
            "review_status": "pending",
            "notes": "Segments overlap intentionally.",
        },
        {
            "audio_id": "zh_missing_999",
            "file_name": "zh_missing_999.wav",
            "language": "zh",
            "region_or_dialect": "Unknown",
            "segments": [
                {
                    "start": 0.0,
                    "end": 1.0,
                    "transcript": "这条标注没有对应音频。",
                    "accent": "uncertain",
                    "noise": "uncertain",
                    "speech_rate": "normal",
                    "emotion": "uncertain",
                    "pause": "none",
                    "intonation": "uncertain",
                    "disfluency": [],
                }
            ],
            "annotator_id": "ann_006",
            "review_status": "pending",
            "notes": "Missing audio file demo.",
        },
    ]


def main() -> int:
    AUDIO_DIR.mkdir(parents=True, exist_ok=True)
    ANNOTATION_DIR.mkdir(parents=True, exist_ok=True)

    write_tone(AUDIO_DIR / "zh_bj_001.wav", duration_seconds=3.0, sample_rate=16000, frequency=440)
    write_tone(AUDIO_DIR / "zh_sc_002.wav", duration_seconds=2.5, sample_rate=16000, frequency=494)
    write_tone(AUDIO_DIR / "zh_yue_003.wav", duration_seconds=2.8, sample_rate=16000, frequency=523)
    write_tone(AUDIO_DIR / "badname004.wav", duration_seconds=2.0, sample_rate=8000, frequency=587)
    write_tone(AUDIO_DIR / "zh_tw_005.wav", duration_seconds=3.2, sample_rate=44100, frequency=659)
    write_tone(AUDIO_DIR / "zh_sh_006.wav", duration_seconds=2.4, sample_rate=48000, frequency=698)

    annotation_path = ANNOTATION_DIR / "annotations.jsonl"
    with annotation_path.open("w", encoding="utf-8") as handle:
        for record in build_annotations():
            handle.write(json.dumps(record, ensure_ascii=False) + "\n")

    print(f"Sample audio written to: {AUDIO_DIR}")
    print(f"Sample annotations written to: {annotation_path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())


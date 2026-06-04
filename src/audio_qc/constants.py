"""Shared constants for audio annotation QA."""

from __future__ import annotations

import re

SUPPORTED_EXTENSIONS = {".wav", ".mp3", ".m4a"}
FULLY_INSPECTED_EXTENSIONS = {".wav"}
SUPPORTED_SAMPLE_RATES = {16000, 44100, 48000}
ALLOWED_CHANNELS = {1, 2}

MAX_AUDIO_DURATION_SECONDS = 30 * 60
MIN_SEGMENT_DURATION_SECONDS = 0.2
MAX_SEGMENT_DURATION_SECONDS = 30.0

FILENAME_PATTERN = re.compile(
    r"^(?P<language>[a-z]{2})_(?P<region>[a-z0-9]+)_(?P<id>\d{3,})\.(wav|mp3|m4a)$",
    re.IGNORECASE,
)

ALLOWED_LABELS = {
    "accent": {
        "standard_mandarin",
        "northern_mandarin",
        "southern_mandarin",
        "sichuanese_accent",
        "cantonese_accent",
        "taiwan_mandarin",
        "other",
        "uncertain",
    },
    "noise": {
        "none",
        "low",
        "medium",
        "high",
        "music_background",
        "crowd_noise",
        "traffic_noise",
        "uncertain",
    },
    "speech_rate": {"slow", "normal", "fast", "very_fast", "variable"},
    "emotion": {
        "neutral",
        "happy",
        "angry",
        "sad",
        "surprised",
        "tired",
        "uncertain",
    },
    "pause": {"none", "short_pause", "long_pause", "filled_pause", "repeated_pause"},
    "intonation": {
        "flat",
        "rising",
        "falling",
        "rising_falling",
        "emphatic",
        "uncertain",
    },
}

REQUIRED_SEGMENT_LABELS = tuple(ALLOWED_LABELS.keys())
REVIEW_STATUSES = {"pending", "approved", "needs_review", "rejected"}

PENALTY_BY_CODE = {
    "A000": 50,
    "A001": 20,
    "A002": 10,
    "A003": 25,
    "A004": 5,
    "A005": 5,
    "A006": 5,
    "M001": 40,
    "M002": 20,
    "Q001": 5,
    "Q002": 10,
    "T001": 30,
    "T002": 25,
    "T003": 25,
    "T004": 15,
    "T005": 5,
    "T006": 25,
    "L001": 10,
    "L002": 10,
}


# Audio Annotation QA Summary

## Batch Overview

- Audio files: 6
- Annotation records: 6
- Segments: 7
- Total issues: 9

## Issues By Severity

| Value | Count |
| --- | ---: |
| medium | 5 |
| high | 3 |
| low | 1 |

## Issues By Code

| Value | Count |
| --- | ---: |
| A005 | 1 |
| A002 | 1 |
| T001 | 1 |
| T003 | 1 |
| L001 | 1 |
| L002 | 1 |
| T004 | 1 |
| M001 | 1 |
| M002 | 1 |

## Review Status

| Value | Count |
| --- | ---: |
| pending | 4 |
| approved | 1 |
| needs_review | 1 |

## Lowest Quality Samples

| Audio | Score | Band | Issues |
| --- | ---: | --- | --- |
| zh_missing_999.wav | 60 | needs_review | M001 |
| zh_yue_003.wav | 65 | needs_review | L001,T003 |
| zh_sc_002.wav | 70 | light_review | T001 |
| badname004.wav | 75 | light_review | A002,A005,L002 |
| zh_sh_006.wav | 80 | light_review | M002 |
| zh_tw_005.wav | 85 | light_review | T004 |
| zh_bj_001.wav | 100 | pass |  |

## Label Distribution

### accent

| Value | Count |
| --- | ---: |
| taiwan_mandarin | 2 |
| northern_mandarin | 1 |
| sichuanese_accent | 1 |
| cantonese_accent | 1 |
| standard_mandarin | 1 |
| uncertain | 1 |

### noise

| Value | Count |
| --- | ---: |
| none | 2 |
| low | 1 |
| medium | 1 |
| traffic_noise | 1 |
| super_loud | 1 |
| uncertain | 1 |

### speech_rate

| Value | Count |
| --- | ---: |
| normal | 6 |
| fast | 1 |

### emotion

| Value | Count |
| --- | ---: |
| neutral | 4 |
| uncertain | 2 |
| happy | 1 |

### pause

| Value | Count |
| --- | ---: |
| none | 4 |
| short_pause | 2 |
| long_pause | 1 |

### intonation

| Value | Count |
| --- | ---: |
| falling | 3 |
| rising | 1 |
| (missing) | 1 |
| flat | 1 |
| uncertain | 1 |

## Recommendations

- Prioritize empty transcripts before model-training handoff.
- Re-check timestamp boundaries and segment splitting rules.
- Tighten label guidelines for accent, noise, speech rate, emotion, pause, and intonation.
- Normalize audio export settings and file naming before annotation starts.
- Sync the audio manifest and annotation manifest before review.

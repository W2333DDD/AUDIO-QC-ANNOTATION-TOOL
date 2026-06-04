# Audio Annotation QA Tool for Chinese Speech

面向中文/多语音频标注任务的轻量级质检流程与辅助工具。项目重点不是训练语音模型，而是展示如何在音频数据进入模型训练前，提高标注质量、流程效率和复核可追溯性。

## 功能

- 批量检查音频文件格式、采样率、声道、时长、命名规范。
- 检查 annotation JSON/JSONL 中的 transcript、时间戳、必填标签、标签枚举。
- 检查音频文件和标注文件是否一一对应。
- 统计口音、噪声、语速、情绪、停顿、语调标签分布。
- 生成 `qc_report.csv`、`quality_scores.csv` 和 `qc_summary.md`。
- 提供一个可直接打开的静态标注界面原型，支持音频播放、标注编辑、质检提示、JSON/CSV 导出。

## 项目结构

```text
audio-qc-annotation-tool/
  README.md
  requirements.txt
  run_qc.py
  scripts/
    create_sample_data.py
  src/
    audio_qc/
      audio_checker.py
      annotation_checker.py
      constants.py
      label_stats.py
      models.py
      qc_tool.py
      report_generator.py
  tests/
    test_annotation_checker.py
  web/
    annotation_prototype.html
```

运行示例数据生成脚本后，还会出现：

```text
data/
  audio/
  annotations/
    annotations.jsonl
  reports/
    qc_report.csv
    quality_scores.csv
    qc_summary.md
```

## 快速开始

本 MVP 只依赖 Python 标准库。

```powershell
python scripts/create_sample_data.py
python run_qc.py --audio-dir data/audio --annotations data/annotations/annotations.jsonl --out-dir data/reports
```


## 输出报告

`data/reports/qc_report.csv`：逐条异常明细。

字段包括：

```text
audio_id,file_name,segment_index,issue_code,issue_level,source,issue_message,suggested_action
```

`data/reports/quality_scores.csv`：每条音频的质量分。

评分逻辑：

```text
quality_score = 100 - issue_penalties
```

分级：

- `pass`：90-100
- `light_review`：70-89
- `needs_review`：40-69
- `high_risk`：0-39

`data/reports/qc_summary.md`：批次总览、异常分布、标签分布和下一轮标注建议。

## 标注文件格式

工具支持 `.jsonl` 和 `.json`。

示例：

```json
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
      "disfluency": []
    }
  ],
  "annotator_id": "ann_001",
  "review_status": "approved",
  "notes": ""
}
```

## 主要质检规则

| Code | 检查项 | 说明 |
| --- | --- | --- |
| A001 | 音频格式 | 文件必须是 wav/mp3/m4a |
| A002 | 采样率 | 建议 16000/44100/48000 Hz |
| A003 | 音频时长 | 不能为 0，也不能超过任务阈值 |
| A004 | 声道 | 建议 mono 或 stereo |
| A005 | 文件命名 | 推荐 `zh_bj_001.wav` 这类格式 |
| M001 | 标注引用缺失 | 标注文件引用了不存在的音频 |
| M002 | 音频缺少标注 | 音频目录中有文件未被标注 |
| T001 | transcript | transcript 不能为空 |
| T002 | 时间戳顺序 | start 必须小于 end |
| T003 | 时间戳范围 | segment end 不能超过音频总时长 |
| T004 | 片段重叠 | 同一音频片段不应异常重叠 |
| T005 | 片段长度 | 单段过短或过长会提示 |
| L001 | 标签完整性 | 口音、噪声、语速、情绪、停顿、语调不能为空 |
| L002 | 标签枚举 | 标签必须来自预定义集合 |

## 标注界面原型

直接打开：

```text
web/annotation_prototype.html
```

界面支持：

- 加载本地音频文件。
- 加载 JSON/JSONL 标注文件。
- 编辑 transcript、start/end、口音、噪声、语速、情绪、停顿、语调。
- 显示轻量质检提示。
- 标记 `approved` 或 `needs_review`。
- 导出修订后的 JSON/CSV。

## 运行测试

```powershell
python -m unittest discover -s tests
```



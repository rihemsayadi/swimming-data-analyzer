# Swimming Data Analyzer

A Python application that transforms swimming-session data into training summaries, performance visualizations and a text report.

I developed this project to connect my competitive swimming background with my interest in biomedical engineering, physiological data and software development.

## Example results

The included example dataset contains six swimming sessions across three calendar weeks.

| Metric | Result |
| --- | ---: |
| Sessions | 6 |
| Total distance | 12,500 m |
| Mean session heart rate | 150.3 bpm |
| Mean session pace | 2:03 / 100 m |
| Fastest session pace | 1:54 / 100 m |

### Pace over time

![Swimming pace over time](output/pace_over_time.png)

### Heart rate and pace

![Heart rate versus swimming pace](output/heart_rate_vs_pace.png)

### Weekly training volume

![Weekly swimming distance](output/weekly_distance.png)

[View the complete example report](output/swimming_summary.txt).

## Getting started

Use Python 3.12 or newer. From a terminal:

```bash
git clone https://github.com/rihemsayadi/swimming-data-analyzer.git
cd swimming-data-analyzer
python -m venv .venv
```

Activate the virtual environment:

- Windows PowerShell: `.venv\Scripts\Activate.ps1`
- macOS/Linux: `source .venv/bin/activate`

```bash
python -m pip install -r requirements.txt
python src/analyzer.py
python -m pytest -q
```

To analyze another dataset and save results separately:

```bash
python src/analyzer.py --input path/to/sessions.csv --output results
```

## Input format

Each CSV row represents one swimming session.

| Column | Description |
| --- | --- |
| date | Session date (YYYY-MM-DD) |
| distance_m | Total distance in metres |
| duration_min | Session duration in minutes |
| avg_hr | Average heart rate in bpm |
| max_hr | Maximum heart rate in bpm |
| session_type | Training category, e.g. Aerobic |
| rpe | Rating of perceived exertion, 1–10 |

Example:

```csv
date,distance_m,duration_min,avg_hr,max_hr,session_type,rpe
2026-07-01,2000,42.5,148,172,Aerobic,6
```

## Analysis pipeline

1. Load and validate CSV data, rejecting missing or malformed required values.
2. Sort sessions by date and calculate pace as duration / distance × 100.
3. Summarize overall performance, training categories and Monday-start calendar weeks.
4. Export three PNG visualizations and a text report.

## Software design and testing

- Python, pandas and Matplotlib for analysis and visualization.
- Separate functions for validation, calculations, aggregation and reporting.
- pytest tests for pace calculations, invalid input, weekly grouping and end-to-end file generation.
- Command-line options allow custom inputs and output directories.

## Limitations

The reported mean pace and heart rate are unweighted means of session-level values, not distance- or time-weighted estimates. Session duration may include rest intervals. The data contain session-level heart-rate summaries, not raw physiological waveforms; the plots describe associations and do not establish causation. This is a training-analysis project, not a medical or diagnostic tool.

## Project structure

```text
data/          Example CSV dataset
output/        Example plots and text report
src/           Analysis application
tests/         Automated tests
requirements.txt
```

"""
GeoPulse Hyper-Local Retail Mobility Analytics
Module: Shared Report Loading, Normalization, Classification, and Export Helpers
Author: Amit Prajapati (Member 3 - Spatial Mobility & Retail Catchment Analyst)
Role: Member 3 - Infotact Batch 22.1
"""

import json
import os
import pandas as pd

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
REPORTS_DIR = os.path.join(BASE_DIR, "reports")


def clamp_score(value, low=0.0, high=100.0):
    """Bound a numeric score within [low, high] and round to 2 decimals."""
    return round(max(low, min(high, float(value))), 2)


def safe_ratio(numerator, denominator, default=0.0):
    """Compute numerator / denominator safely when denominator <= 0."""
    denom = float(denominator)
    if denom <= 0.0:
        return default
    return float(numerator) / denom


def normalize_min_max(series, low=0.0, high=100.0):
    """Linearly scale a pandas Series to [low, high], defaulting to midpoint if constant."""
    s = pd.to_numeric(series, errors="coerce").fillna(0.0)
    s_min, s_max = float(s.min()), float(s.max())
    if s_max <= s_min:
        midpoint = (low + high) / 2.0
        return pd.Series([round(midpoint, 2)] * len(s), index=s.index)
    scaled = low + ((s - s_min) / (s_max - s_min)) * (high - low)
    return scaled.round(2)


def classify_tier(score, thresholds, default_label):
    """Return first label whose minimum threshold score meets or exceeds."""
    val = float(score)
    for min_threshold, label in thresholds:
        if val >= min_threshold:
            return label
    return default_label


def load_merged_sensor_frame(report_specs, key="sensor_id"):
    """Load and inner-merge selected columns across existing 58-sensor GeoPulse reports."""
    if not report_specs:
        raise ValueError("report_specs must contain at least one (filename, columns) tuple.")

    merged = None
    for filename, columns in report_specs:
        path = os.path.join(REPORTS_DIR, filename)
        if not os.path.exists(path):
            raise FileNotFoundError(f"Missing prerequisite report: {path}")
        cols_to_read = [key] + [c for c in columns if c != key]
        df_part = pd.read_csv(path)[cols_to_read]
        if merged is None:
            merged = df_part
        else:
            drop_dups = [c for c in df_part.columns if c != key and c in merged.columns]
            if drop_dups:
                df_part = df_part.drop(columns=drop_dups)
            merged = merged.merge(df_part, on=key, how="inner")
    return merged


def export_report_and_summary(df, csv_filename, summary, json_filename, title):
    """Export sorted DataFrame CSV and summary JSON into REPORTS_DIR."""
    os.makedirs(REPORTS_DIR, exist_ok=True)
    csv_path = os.path.join(REPORTS_DIR, csv_filename)
    json_path = os.path.join(REPORTS_DIR, json_filename)

    df.to_csv(csv_path, index=False)
    with open(json_path, "w", encoding="utf-8") as f:
        json.dump(summary, f, indent=4)

    print("=" * 70)
    print(f"GeoPulse: {title}")
    print(f"[OK] Exported {len(df)} records -> {csv_path}")
    print(f"[OK] Exported summary -> {json_path}")
    print("=" * 70)
    return df, summary

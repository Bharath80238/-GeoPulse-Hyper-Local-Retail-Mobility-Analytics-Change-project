"""
GeoPulse Hyper-Local Retail Mobility Analytics
Module: Digital Out-of-Home (DOOH) Signage & Storefront Media CPM Valuation Engine
Author: Amit Prajapati (Member 3 - Spatial Mobility & Retail Catchment Analyst)
Role: Member 3 - Infotact Batch 22.1
"""

import os
import json
import pandas as pd

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
REPORTS_DIR = os.path.join(BASE_DIR, "reports")
VISIBILITY_CSV = os.path.join(REPORTS_DIR, "storefront_visibility_ratings.csv")
CORRIDOR_CSV = os.path.join(REPORTS_DIR, "corridor_pedestrian_velocity.csv")
DAY_NIGHT_CSV = os.path.join(REPORTS_DIR, "day_night_mobility_profiles.csv")
OUTPUT_DOOH_CSV = os.path.join(REPORTS_DIR, "dooh_signage_valuation.csv")
OUTPUT_DOOH_JSON = os.path.join(REPORTS_DIR, "dooh_advertising_summary.json")

BASE_STREET_CPM_AUD = 14.50


def classify_signage_format(daily_impressions, dwell_idx, night_pct):
    """Recommend optimal DOOH display format based on audience volume, dwell, and illuminated hours."""
    if daily_impressions >= 25000 and night_pct >= 28.0:
        return "Full-Motion Illuminated Iconic LED Billboard"
    if dwell_idx >= 60.0 and daily_impressions >= 12000:
        return "Interactive Eye-Level Storefront Window Totem"
    if daily_impressions >= 15000:
        return "High-Contrast Commuter Transit Ticker"
    return "Static Architectural Banner / Compact Display"


def generate_dooh_signage_valuation():
    print("=" * 70)
    print("GeoPulse: Modeling Digital Out-of-Home (DOOH) Signage & Ad CPM Valuation")
    print("=" * 70)

    for path in (VISIBILITY_CSV, CORRIDOR_CSV, DAY_NIGHT_CSV):
        if not os.path.exists(path):
            raise FileNotFoundError(f"Missing prerequisite report: {path}")

    df_vis = pd.read_csv(VISIBILITY_CSV)[[
        "sensor_id", "sensor_name", "effective_visual_impressions",
        "storefront_visibility_index", "visibility_grade",
    ]]
    df_corr = pd.read_csv(CORRIDOR_CSV)[[
        "sensor_id", "dwell_potential_index", "corridor_velocity_classification"
    ]]
    df_dn = pd.read_csv(DAY_NIGHT_CSV)[[
        "sensor_id", "precinct_name", "total_24h_daily_equivalent", "night_volume_share_pct"
    ]]

    df = df_vis.merge(df_corr, on="sensor_id", how="inner").merge(df_dn, on="sensor_id", how="inner")

    rows = []
    for _, row in df.iterrows():
        daily_flow = float(row["total_24h_daily_equivalent"])
        vis_idx = float(row["storefront_visibility_index"])
        dwell_idx = float(row["dwell_potential_index"])
        night_pct = float(row["night_volume_share_pct"])

        # Effective viewable daily ad impressions adjusted by storefront visual capture ratio
        attention_factor = round(0.45 + (vis_idx / 200.0) + (dwell_idx / 250.0), 3)
        daily_viewable_impressions = int(round(daily_flow * attention_factor))
        monthly_impressions = daily_viewable_impressions * 30

        # Effective CPM rises with higher pedestrian dwell and evening illumination share
        effective_cpm = round(
            BASE_STREET_CPM_AUD * (0.85 + (dwell_idx / 120.0) + (night_pct / 150.0)), 2
        )
        monthly_media_value_aud = round((monthly_impressions / 1000.0) * effective_cpm, 2)
        annual_media_value_aud = round(monthly_media_value_aud * 12.0, 2)

        rows.append({
            "sensor_id": int(row["sensor_id"]),
            "sensor_name": row["sensor_name"],
            "precinct_name": row["precinct_name"],
            "visibility_grade": row["visibility_grade"],
            "dwell_potential_index": round(dwell_idx, 2),
            "attention_multiplier": attention_factor,
            "daily_viewable_impressions": daily_viewable_impressions,
            "monthly_viewable_impressions": monthly_impressions,
            "effective_cpm_aud": effective_cpm,
            "estimated_monthly_media_value_aud": monthly_media_value_aud,
            "estimated_annual_media_value_aud": annual_media_value_aud,
            "recommended_dooh_format": classify_signage_format(
                daily_viewable_impressions, dwell_idx, night_pct
            ),
        })

    df_out = pd.DataFrame(rows).sort_values(
        by="estimated_annual_media_value_aud", ascending=False
    )
    df_out.to_csv(OUTPUT_DOOH_CSV, index=False)
    print(f"[OK] Exported DOOH signage media valuation ({len(df_out)} sites) -> {OUTPUT_DOOH_CSV}")

    summary = {
        "module": "digital_signage_ooh_pricing",
        "author": "Amit Prajapati (Member 3)",
        "total_media_locations": int(len(df_out)),
        "total_cbd_daily_impressions": int(df_out["daily_viewable_impressions"].sum()),
        "total_network_annual_media_value_aud": round(float(df_out["estimated_annual_media_value_aud"].sum()), 2),
        "mean_effective_cpm_aud": round(float(df_out["effective_cpm_aud"].mean()), 2),
        "signage_format_counts": df_out["recommended_dooh_format"].value_counts().to_dict(),
        "top_5_media_billboard_sites": df_out.head(5)[[
            "sensor_name", "precinct_name", "daily_viewable_impressions",
            "effective_cpm_aud", "estimated_annual_media_value_aud", "recommended_dooh_format"
        ]].to_dict(orient="records"),
    }

    with open(OUTPUT_DOOH_JSON, "w", encoding="utf-8") as f:
        json.dump(summary, f, indent=2)
    print(f"[OK] Exported DOOH media summary -> {OUTPUT_DOOH_JSON}")
    print("=" * 70)


if __name__ == "__main__":
    generate_dooh_signage_valuation()

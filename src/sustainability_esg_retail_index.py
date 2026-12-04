"""
GeoPulse Hyper-Local Retail Mobility Analytics
Module: Corporate Sustainability, Transit-Oriented Walkability & ESG Retail Scorecard
Author: Amit Prajapati (Member 3 - Spatial Mobility & Retail Catchment Analyst)
Role: Member 3 - Infotact Batch 22.1
"""

import os
import json
import pandas as pd

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
REPORTS_DIR = os.path.join(BASE_DIR, "reports")
TRANSIT_CSV = os.path.join(REPORTS_DIR, "transit_catchment_modal_split.csv")
DAY_NIGHT_CSV = os.path.join(REPORTS_DIR, "day_night_mobility_profiles.csv")
WEATHER_CSV = os.path.join(REPORTS_DIR, "weather_precipitation_elasticity.csv")
OUTPUT_ESG_CSV = os.path.join(REPORTS_DIR, "esg_sustainable_location_scores.csv")
OUTPUT_ESG_JSON = os.path.join(REPORTS_DIR, "sustainability_esg_summary.json")


def classify_esg_tier(score):
    """Assign corporate real estate ESG green mobility certification tier."""
    if score >= 70.0:
        return "Platinum Transit-Green Core"
    if score >= 55.0:
        return "Gold Low-Carbon Commercial Spine"
    if score >= 40.0:
        return "Silver Balanced Access Corridor"
    return "Standard Street-Access Location"


def generate_esg_retail_scores():
    print("=" * 70)
    print("GeoPulse: Scoring Transit-Oriented Walkability & Retail ESG Sustainability")
    print("=" * 70)

    for path in (TRANSIT_CSV, DAY_NIGHT_CSV, WEATHER_CSV):
        if not os.path.exists(path):
            raise FileNotFoundError(f"Missing prerequisite report: {path}")

    df_tr = pd.read_csv(TRANSIT_CSV)[[
        "sensor_id", "sensor_name", "transit_role",
        "modal_share_heavy_rail_pct", "modal_share_tram_light_rail_pct", "modal_share_pure_pedestrian_pct",
    ]]
    df_dn = pd.read_csv(DAY_NIGHT_CSV)[[
        "sensor_id", "precinct_name", "late_night_vitality_index", "activation_archetype"
    ]]
    df_wt = pd.read_csv(WEATHER_CSV)[[
        "sensor_id", "exposure_classification", "weather_protection_index"
    ]]

    df = df_tr.merge(df_dn, on="sensor_id", how="inner").merge(df_wt, on="sensor_id", how="inner")

    rows = []
    for _, row in df.iterrows():
        public_transit_pct = float(row["modal_share_heavy_rail_pct"]) + float(row["modal_share_tram_light_rail_pct"])
        weather_idx = min(100.0, max(0.0, float(row["weather_protection_index"])))
        vitality_idx = min(100.0, max(0.0, float(row["late_night_vitality_index"])))

        esg_score = round(
            0.40 * public_transit_pct + 0.35 * weather_idx + 0.25 * vitality_idx,
            2,
        )

        rows.append({
            "sensor_id": int(row["sensor_id"]),
            "sensor_name": row["sensor_name"],
            "precinct_name": row["precinct_name"],
            "transit_role": row["transit_role"],
            "exposure_classification": row["exposure_classification"],
            "public_transit_feeder_pct": round(public_transit_pct, 1),
            "pure_pedestrian_pct": round(float(row["modal_share_pure_pedestrian_pct"]), 1),
            "weather_protection_score": round(weather_idx, 1),
            "walkable_evening_vitality_score": round(vitality_idx, 1),
            "esg_retail_location_score": esg_score,
            "esg_certification_tier": classify_esg_tier(esg_score),
        })

    df_out = pd.DataFrame(rows).sort_values(by="esg_retail_location_score", ascending=False)
    df_out.to_csv(OUTPUT_ESG_CSV, index=False)
    print(f"[OK] Exported ESG sustainable location scores ({len(df_out)} sites) -> {OUTPUT_ESG_CSV}")

    precinct_esg = (
        df_out.groupby("precinct_name")["esg_retail_location_score"]
        .mean()
        .round(2)
        .sort_values(ascending=False)
        .to_dict()
    )

    summary = {
        "module": "sustainability_esg_retail_index",
        "author": "Amit Prajapati (Member 3)",
        "total_locations_scored": int(len(df_out)),
        "mean_esg_location_score": round(float(df_out["esg_retail_location_score"].mean()), 2),
        "esg_tier_breakdown": df_out["esg_certification_tier"].value_counts().to_dict(),
        "top_5_esg_sustainable_hubs": df_out.head(5)[[
            "sensor_name", "precinct_name", "public_transit_feeder_pct",
            "weather_protection_score", "esg_retail_location_score", "esg_certification_tier"
        ]].to_dict(orient="records"),
        "precinct_mean_esg_scores": precinct_esg,
    }

    with open(OUTPUT_ESG_JSON, "w", encoding="utf-8") as f:
        json.dump(summary, f, indent=2)
    print(f"[OK] Exported ESG retail summary -> {OUTPUT_ESG_JSON}")
    print("=" * 70)


if __name__ == "__main__":
    generate_esg_retail_scores()

"""
GeoPulse Hyper-Local Retail Mobility Analytics
Module: Omnichannel Fulfillment, BOPIS Locker & Micro-Fulfillment Hub Router
Author: Amit Prajapati (Member 3 - Spatial Mobility & Retail Catchment Analyst)
Role: Member 3 - Infotact Batch 22.1
"""

import os
import json
import pandas as pd
import numpy as np

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
REPORTS_DIR = os.path.join(BASE_DIR, "reports")
CATCHMENT_CSV = os.path.join(REPORTS_DIR, "pedestrian_catchment_radii.csv")
RENT_CSV = os.path.join(REPORTS_DIR, "rent_sensitivity_simulation.csv")
TRANSIT_CSV = os.path.join(REPORTS_DIR, "transit_catchment_modal_split.csv")
SATURATION_CSV = os.path.join(REPORTS_DIR, "catchment_saturation_index.csv")
OUTPUT_OMNI_CSV = os.path.join(REPORTS_DIR, "omnichannel_fulfillment_nodes.csv")
OUTPUT_OMNI_JSON = os.path.join(REPORTS_DIR, "omnichannel_network_summary.json")


def normalize_series(series):
    """Min-max normalize numeric series cleanly to [0.0, 1.0]."""
    lo, hi = float(series.min()), float(series.max())
    if hi <= lo:
        return pd.Series(0.5, index=series.index)
    return (series - lo) / (hi - lo)


def assign_fulfillment_role(svi, commute_ratio, rent_sqm, bopis_score, dark_score):
    """Classify optimal omnichannel node role based on spatial reach, rent, and transit flow."""
    if svi >= 74.0 and rent_sqm >= 12000.0:
        return "Experiential Flagship & Same-Day Concierge"
    if commute_ratio >= 1.35 and bopis_score >= 55.0:
        return "Commuter BOPIS / Smart Click-and-Collect Hub"
    if rent_sqm < 3800.0 and dark_score >= 52.0:
        return "Urban Dark-Store / 1000m Micro-Fulfillment Hub"
    return "Neighborhood Satellite Pick-Up & Return Node"


def generate_omnichannel_routing():
    print("=" * 70)
    print("GeoPulse: Designing Omnichannel BOPIS & Dark-Store Micro-Fulfillment Network")
    print("=" * 70)

    for path in (CATCHMENT_CSV, RENT_CSV, TRANSIT_CSV, SATURATION_CSV):
        if not os.path.exists(path):
            raise FileNotFoundError(f"Missing prerequisite report: {path}")

    df_catch = pd.read_csv(CATCHMENT_CSV)[[
        "sensor_id", "sensor_name", "precinct_name", "store_viability_index",
        "primary_footfall_pool", "tertiary_footfall_pool", "effective_capture_potential",
    ]]
    df_rent = pd.read_csv(RENT_CSV)[["sensor_id", "rent_per_sqm_aud"]]
    df_tran = pd.read_csv(TRANSIT_CSV)[["sensor_id", "transit_role", "commute_intensity_ratio"]]
    df_sat = pd.read_csv(SATURATION_CSV)[["sensor_id", "white_space_opportunity_index", "max_overlap_cri"]]

    df = (
        df_catch
        .merge(df_rent, on="sensor_id", how="inner")
        .merge(df_tran, on="sensor_id", how="inner")
        .merge(df_sat, on="sensor_id", how="inner")
    )

    norm_capture = normalize_series(df["effective_capture_potential"])
    norm_tertiary = normalize_series(df["tertiary_footfall_pool"])
    norm_commute = normalize_series(df["commute_intensity_ratio"])
    rent_affordability = (1.0 - normalize_series(df["rent_per_sqm_aud"])).clip(0.0, 1.0)
    overlap_headroom = (1.0 - (df["max_overlap_cri"] / 100.0)).clip(0.0, 1.0)

    # Commuter click-and-collect suitability (values commuter rush + capture volume + convenience)
    df["bopis_suitability_score"] = (
        100.0 * (0.45 * norm_commute + 0.35 * norm_capture + 0.20 * rent_affordability)
    ).round(2)

    # Dark-store hub score (values 1000m population reach + low lease cost + low overlap)
    df["dark_store_suitability_score"] = (
        100.0 * (0.40 * rent_affordability + 0.35 * norm_tertiary + 0.25 * overlap_headroom)
    ).round(2)

    df["omnichannel_fulfillment_role"] = [
        assign_fulfillment_role(svi, cr, rent, bs, ds)
        for svi, cr, rent, bs, ds in zip(
            df["store_viability_index"],
            df["commute_intensity_ratio"],
            df["rent_per_sqm_aud"],
            df["bopis_suitability_score"],
            df["dark_store_suitability_score"],
        )
    ]

    output_cols = [
        "sensor_id", "sensor_name", "precinct_name", "transit_role",
        "store_viability_index", "rent_per_sqm_aud", "tertiary_footfall_pool",
        "commute_intensity_ratio", "bopis_suitability_score",
        "dark_store_suitability_score", "omnichannel_fulfillment_role",
    ]
    df_out = df[output_cols].sort_values(
        by=["dark_store_suitability_score", "bopis_suitability_score"], ascending=[False, False]
    )
    df_out.to_csv(OUTPUT_OMNI_CSV, index=False)
    print(f"[OK] Exported omnichannel fulfillment node routing ({len(df_out)} sites) -> {OUTPUT_OMNI_CSV}")

    summary = {
        "module": "omnichannel_fulfillment_router",
        "author": "Amit Prajapati (Member 3)",
        "total_nodes_classified": int(len(df_out)),
        "fulfillment_role_distribution": df_out["omnichannel_fulfillment_role"].value_counts().to_dict(),
        "top_5_bopis_commuter_hubs": df_out.sort_values(
            by="bopis_suitability_score", ascending=False
        ).head(5)[[
            "sensor_name", "precinct_name", "commute_intensity_ratio", "bopis_suitability_score"
        ]].to_dict(orient="records"),
        "top_5_dark_store_microhubs": df_out.head(5)[[
            "sensor_name", "precinct_name", "rent_per_sqm_aud",
            "tertiary_footfall_pool", "dark_store_suitability_score"
        ]].to_dict(orient="records"),
    }

    with open(OUTPUT_OMNI_JSON, "w", encoding="utf-8") as f:
        json.dump(summary, f, indent=2)
    print(f"[OK] Exported omnichannel network summary -> {OUTPUT_OMNI_JSON}")
    print("=" * 70)


if __name__ == "__main__":
    generate_omnichannel_routing()

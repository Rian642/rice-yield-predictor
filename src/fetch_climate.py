"""Fetch 2018-2023 monthly agroclimatology data from NASA POWER and engineer seasonal features."""

from __future__ import annotations

import calendar
import json
import time
from pathlib import Path

import pandas as pd
import requests

PROJECT_ROOT = Path(__file__).resolve().parent.parent
CLEANED_CSV = PROJECT_ROOT / "data" / "processed" / "rice_yield_2018_2023_cleaned.csv"
RAW_NASA_JSON = PROJECT_ROOT / "data" / "raw" / "nasa_power_monthly.json"
OUT_SEASONAL_CSV = (
    PROJECT_ROOT / "data" / "processed" / "rice_yield_2018_2023_seasonal.csv"
)

NASA_POWER_URL = "https://power.larc.nasa.gov/api/temporal/monthly/point"
WET_MONTHS = [1, 2, 3, 4, 11, 12]
DRY_MONTHS = [5, 6, 7, 8, 9, 10]
YEARS = [2018, 2019, 2020, 2021, 2022, 2023]

PROVINCE_COORDS: dict[str, tuple[float, float]] = {
    "Aceh": (5.5483, 95.3238),
    "Sumatera Utara": (3.5952, 98.6722),
    "Sumatera Barat": (-0.9471, 100.4172),
    "Riau": (0.5071, 101.4478),
    "Jambi": (-1.6101, 103.6131),
    "Sumatera Selatan": (-2.9761, 104.7754),
    "Bengkulu": (-3.7928, 102.2608),
    "Lampung": (-5.4292, 105.2610),
    "Kepulauan Bangka Belitung": (-2.1316, 106.1169),
    "Kepulauan Riau": (0.9186, 104.4465),
    "DKI Jakarta": (-6.2088, 106.8456),
    "Jawa Barat": (-6.9175, 107.6191),
    "Jawa Tengah": (-6.9667, 110.4167),
    "DI Yogyakarta": (-7.7956, 110.3695),
    "Jawa Timur": (-7.2575, 112.7521),
    "Banten": (-6.1200, 106.1503),
    "Bali": (-8.6500, 115.2167),
    "Nusa Tenggara Barat": (-8.5833, 116.1167),
    "Nusa Tenggara Timur": (-10.1772, 123.6070),
    "Kalimantan Barat": (-0.0263, 109.3425),
    "Kalimantan Tengah": (-2.2136, 113.9108),
    "Kalimantan Selatan": (-3.3194, 114.5908),
    "Kalimantan Timur": (-0.5022, 117.1536),
    "Kalimantan Utara": (2.8375, 117.3653),
    "Sulawesi Utara": (1.4748, 124.8421),
    "Sulawesi Tengah": (-0.8917, 119.8707),
    "Sulawesi Selatan": (-5.1477, 119.4327),
    "Sulawesi Tenggara": (-3.9778, 122.5151),
    "Gorontalo": (0.5435, 123.0568),
    "Sulawesi Barat": (-2.6770, 118.8880),
    "Maluku": (-3.6954, 128.1814),
    "Maluku Utara": (0.7893, 127.3752),
    "Papua Barat": (-0.8615, 134.0620),
    "Papua": (-2.5916, 140.6690),
}


def fetch_province_monthly(
    session: requests.Session, province: str, lat: float, lon: float
) -> dict:
    """Query NASA POWER monthly agroclimatology API with retries."""
    params = {
        "parameters": "PRECTOTCORR,T2M,T2M_MAX,RH2M",
        "community": "AG",
        "longitude": lon,
        "latitude": lat,
        "start": 2018,
        "end": 2023,
        "format": "JSON",
    }
    for attempt in range(1, 4):
        resp = session.get(NASA_POWER_URL, params=params, timeout=30)
        if resp.status_code == 200:
            payload = resp.json()
            if "properties" in payload and "parameter" in payload["properties"]:
                return payload
        time.sleep(1.5 * attempt)
    raise RuntimeError(f"Failed to fetch NASA POWER data for {province} ({lat}, {lon})")


def _valid_val(val: float, name: str, province: str, ym: str) -> float:
    if val is None or val <= -900.0:
        raise ValueError(f"Missing sentinel {val} for {province} {name} {ym}")
    return float(val)


def engineer_seasonal_rows(raw_by_province: dict[str, dict]) -> pd.DataFrame:
    """Convert NASA POWER monthly mm/day & temps into seasonal annual features."""
    records = []
    for province, payload in raw_by_province.items():
        params = payload["properties"]["parameter"]
        precip_dict = params["PRECTOTCORR"]
        t2m_dict = params["T2M"]
        t2m_max_dict = params["T2M_MAX"]
        rh2m_dict = params["RH2M"]

        for year in YEARS:
            monthly_rain: dict[int, float] = {}
            monthly_t2m: dict[int, float] = {}
            monthly_t2m_max: dict[int, float] = {}
            monthly_rh2m: dict[int, float] = {}

            for month in range(1, 13):
                ym = f"{year}{month:02d}"
                days_in_month = calendar.monthrange(year, month)[1]
                p_mm_day = _valid_val(precip_dict[ym], "PRECTOTCORR", province, ym)
                monthly_rain[month] = p_mm_day * days_in_month
                monthly_t2m[month] = _valid_val(t2m_dict[ym], "T2M", province, ym)
                monthly_t2m_max[month] = _valid_val(
                    t2m_max_dict[ym], "T2M_MAX", province, ym
                )
                monthly_rh2m[month] = _valid_val(rh2m_dict[ym], "RH2M", province, ym)

            wet_rain = sum(monthly_rain[m] for m in WET_MONTHS)
            dry_rain = sum(monthly_rain[m] for m in DRY_MONTHS)
            dry_months = sum(1 for m in range(1, 13) if monthly_rain[m] < 100.0)
            avg_temp = sum(monthly_t2m.values()) / 12.0
            max_dry_temp = max(monthly_t2m_max[m] for m in DRY_MONTHS)
            avg_humidity = sum(monthly_rh2m.values()) / 12.0

            records.append(
                {
                    "Province": province,
                    "Year": year,
                    "Wet_Season_Rainfall": round(wet_rain, 2),
                    "Dry_Season_Rainfall": round(dry_rain, 2),
                    "Annual_Rainfall": round(wet_rain + dry_rain, 2),
                    "Dry_Months_Count": int(dry_months),
                    "Avg_Temperature": round(avg_temp, 2),
                    "Max_Dry_Temp": round(max_dry_temp, 2),
                    "Avg_Humidity": round(avg_humidity, 2),
                }
            )
    return pd.DataFrame(records)


def main() -> None:
    cleaned_df = pd.read_csv(CLEANED_CSV)
    provinces = sorted(cleaned_df["Province"].unique().tolist())
    assert set(provinces) == set(PROVINCE_COORDS.keys()), "Province list mismatch"

    raw_by_province: dict[str, dict] = {}
    with requests.Session() as session:
        for idx, prov in enumerate(provinces, start=1):
            lat, lon = PROVINCE_COORDS[prov]
            print(f"[{idx:02d}/{len(provinces)}] Fetching NASA POWER: {prov}...")
            raw_by_province[prov] = fetch_province_monthly(session, prov, lat, lon)

    RAW_NASA_JSON.parent.mkdir(parents=True, exist_ok=True)
    RAW_NASA_JSON.write_text(json.dumps(raw_by_province, indent=2), encoding="utf-8")

    climate_df = engineer_seasonal_rows(raw_by_province)
    base_cols = [
        "Province",
        "Island_Region",
        "Year",
        "Harvested_Area",
        "Production",
        "Yield",
    ]
    merged = cleaned_df[base_cols].merge(
        climate_df, on=["Province", "Year"], how="inner"
    )
    assert len(merged) == 204, f"Expected 204 rows, got {len(merged)}"
    assert merged.isna().sum().sum() == 0, "Unexpected NaNs after merge"

    merged.to_csv(OUT_SEASONAL_CSV, index=False)
    print(f"Saved {len(merged)} rows -> {OUT_SEASONAL_CSV}")
    print(
        "Mean Dry_Season_Rainfall by year:\n",
        merged.groupby("Year")[
            ["Wet_Season_Rainfall", "Dry_Season_Rainfall", "Dry_Months_Count", "Max_Dry_Temp"]
        ]
        .mean()
        .round(2),
    )


if __name__ == "__main__":
    main()

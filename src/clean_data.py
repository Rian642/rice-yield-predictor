"""Clean and audit the Indonesian rice yield dataset (2018-2023).

Fixes year-major Production transpositions in Kalimantan and Sulawesi,
derives Yield and Island_Region, flags 2023 placeholder climate rows,
and outputs cleaned CSVs plus a structured audit report.
"""

from __future__ import annotations

import csv
import json
import statistics
from collections import defaultdict
from pathlib import Path

EXPECTED_YEARS = [2018, 2019, 2020, 2021, 2022, 2023]
PLACEHOLDER_CLIMATE_2023 = (2555.0, 80.0, 28.0)

ISLAND_REGION_MAP: dict[str, str] = {
    # Sumatra
    "Aceh": "Sumatra",
    "Sumatera Utara": "Sumatra",
    "Sumatera Barat": "Sumatra",
    "Riau": "Sumatra",
    "Jambi": "Sumatra",
    "Sumatera Selatan": "Sumatra",
    "Bengkulu": "Sumatra",
    "Lampung": "Sumatra",
    "Kepulauan Bangka Belitung": "Sumatra",
    "Kepulauan Riau": "Sumatra",
    # Java
    "DKI Jakarta": "Java",
    "Jawa Barat": "Java",
    "Jawa Tengah": "Java",
    "DI Yogyakarta": "Java",
    "Jawa Timur": "Java",
    "Banten": "Java",
    # Kalimantan
    "Kalimantan Barat": "Kalimantan",
    "Kalimantan Tengah": "Kalimantan",
    "Kalimantan Selatan": "Kalimantan",
    "Kalimantan Timur": "Kalimantan",
    "Kalimantan Utara": "Kalimantan",
    # Sulawesi
    "Sulawesi Utara": "Sulawesi",
    "Sulawesi Tengah": "Sulawesi",
    "Sulawesi Selatan": "Sulawesi",
    "Sulawesi Tenggara": "Sulawesi",
    "Gorontalo": "Sulawesi",
    "Sulawesi Barat": "Sulawesi",
    # Other (Bali, Nusa Tenggara, Maluku, Papua)
    "Bali": "Other",
    "Nusa Tenggara Barat": "Other",
    "Nusa Tenggara Timur": "Other",
    "Maluku": "Other",
    "Maluku Utara": "Other",
    "Papua Barat": "Other",
    "Papua": "Other",
}

KALIMANTAN_PROVINCES = [
    "Kalimantan Barat",
    "Kalimantan Tengah",
    "Kalimantan Selatan",
    "Kalimantan Timur",
    "Kalimantan Utara",
]

SULAWESI_PROVINCES = [
    "Sulawesi Utara",
    "Sulawesi Tengah",
    "Sulawesi Selatan",
    "Sulawesi Tenggara",
    "Gorontalo",
    "Sulawesi Barat",
]

OUTPUT_COLUMNS = [
    "Province",
    "Island_Region",
    "Year",
    "Harvested_Area",
    "Production",
    "Yield",
    "Rainfall",
    "Humidity",
    "Temperature",
    "Climate_Is_Placeholder",
    "Yield_Outlier_3SD",
]


def _parse_number(value: str, field: str, row_idx: int) -> float:
    cleaned = value.strip()
    if cleaned == "" or cleaned.lower() == "nan":
        raise ValueError(f"Missing value in field '{field}' at row {row_idx}")
    return float(cleaned)


def _load_raw_rows(raw_path: Path) -> list[dict]:
    with raw_path.open("r", encoding="utf-8", newline="") as f:
        reader = csv.DictReader(f)
        rows = []
        for idx, raw in enumerate(reader, start=1):
            province = raw["Province"].strip()
            if province not in ISLAND_REGION_MAP:
                raise ValueError(f"Unknown province '{province}' at row {idx}")
            year = int(_parse_number(raw["Year"], "Year", idx))
            area = _parse_number(raw["Harvested Area"], "Harvested Area", idx)
            prod = _parse_number(raw["Production"], "Production", idx)
            rain = _parse_number(raw["Rainfall"], "Rainfall", idx)
            hum = _parse_number(raw["Humidity"], "Humidity", idx)
            temp = _parse_number(raw["Temperature"], "Temperature", idx)
            if area <= 0 or prod <= 0:
                raise ValueError(
                    f"Non-positive area/production at row {idx} ({province} {year})"
                )
            rows.append(
                {
                    "Province": province,
                    "Island_Region": ISLAND_REGION_MAP[province],
                    "Year": year,
                    "Harvested_Area": area,
                    "Production": prod,
                    "Rainfall": rain,
                    "Humidity": hum,
                    "Temperature": temp,
                }
            )
    if len(rows) != 204:
        raise ValueError(f"Expected 204 rows, found {len(rows)}")
    return rows


def _verify_province_year_order(rows: list[dict]) -> None:
    by_prov: dict[str, list[int]] = defaultdict(list)
    for r in rows:
        by_prov[r["Province"]].append(r["Year"])
    if len(by_prov) != 34:
        raise ValueError(f"Expected 34 provinces, found {len(by_prov)}")
    for prov, yrs in by_prov.items():
        if yrs != EXPECTED_YEARS:
            raise ValueError(f"Unexpected year order for {prov}: {yrs}")


def _untranspose_production_block(
    rows: list[dict], expected_provinces: list[str]
) -> int:
    """Fix year-major Production values for a contiguous regional block."""
    n_provs = len(expected_provinces)
    n_years = len(EXPECTED_YEARS)
    block_indices = [
        i for i, r in enumerate(rows) if r["Province"] in expected_provinces
    ]
    if len(block_indices) != n_provs * n_years:
        raise ValueError(
            f"Expected {n_provs * n_years} rows for {expected_provinces}, "
            f"got {len(block_indices)}"
        )

    # Verify contiguous province-major ordering before reshaping
    start = block_indices[0]
    if block_indices != list(range(start, start + n_provs * n_years)):
        raise ValueError(f"Regional block {expected_provinces} is not contiguous")

    for p_idx, prov in enumerate(expected_provinces):
        for y_idx, yr in enumerate(EXPECTED_YEARS):
            row = rows[start + p_idx * n_years + y_idx]
            if row["Province"] != prov or row["Year"] != yr:
                raise AssertionError(
                    f"Row alignment mismatch: expected ({prov}, {yr}), "
                    f"got ({row['Province']}, {row['Year']})"
                )

    raw_productions = [rows[i]["Production"] for i in block_indices]
    modified = 0
    for p_idx in range(n_provs):
        for y_idx in range(n_years):
            target_row = rows[start + p_idx * n_years + y_idx]
            corrected_prod = raw_productions[y_idx * n_provs + p_idx]
            if target_row["Production"] != corrected_prod:
                modified += 1
            target_row["Production"] = corrected_prod

    # Re-verify year ordering after modification
    _verify_province_year_order(rows)
    return modified


def _yield_stats(rows: list[dict], region: str | None = None) -> dict:
    subset = [
        r for r in rows if region is None or r["Island_Region"] == region
    ]
    yields = [r["Production"] / r["Harvested_Area"] for r in subset]
    return {
        "count": len(yields),
        "min": round(min(yields), 4),
        "max": round(max(yields), 4),
        "mean": round(statistics.mean(yields), 4),
        "stdev": round(statistics.stdev(yields), 4),
    }


def _format_num(val: float) -> str:
    return str(int(val)) if val.is_integer() else str(val)


def _write_csv(path: Path, rows: list[dict]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=OUTPUT_COLUMNS)
        writer.writeheader()
        for r in rows:
            writer.writerow(
                {
                    "Province": r["Province"],
                    "Island_Region": r["Island_Region"],
                    "Year": r["Year"],
                    "Harvested_Area": _format_num(r["Harvested_Area"]),
                    "Production": _format_num(r["Production"]),
                    "Yield": f"{r['Yield']:.6f}",
                    "Rainfall": _format_num(r["Rainfall"]),
                    "Humidity": _format_num(r["Humidity"]),
                    "Temperature": _format_num(r["Temperature"]),
                    "Climate_Is_Placeholder": r["Climate_Is_Placeholder"],
                    "Yield_Outlier_3SD": r["Yield_Outlier_3SD"],
                }
            )


def main() -> None:
    project_root = Path(__file__).resolve().parent.parent
    raw_path = (
        project_root
        / "data"
        / "raw"
        / "Data_Tanaman_Padi_Indonesia_2018-2023_Erlin_New.csv"
    )
    processed_dir = project_root / "data" / "processed"

    rows = _load_raw_rows(raw_path)
    _verify_province_year_order(rows)

    before_stats = {
        "overall": _yield_stats(rows),
        "Kalimantan": _yield_stats(rows, "Kalimantan"),
        "Sulawesi": _yield_stats(rows, "Sulawesi"),
    }

    kalimantan_modified = _untranspose_production_block(
        rows, KALIMANTAN_PROVINCES
    )
    sulawesi_modified = _untranspose_production_block(rows, SULAWESI_PROVINCES)

    # Derive Yield and Climate_Is_Placeholder
    placeholder_count = 0
    for r in rows:
        y_val = r["Production"] / r["Harvested_Area"]
        if not (2.0 <= y_val <= 8.0):
            raise ValueError(
                f"Implausible cleaned yield {y_val:.4f} t/ha for "
                f"{r['Province']} {r['Year']}"
            )
        r["Yield"] = y_val
        is_placeholder = (
            r["Year"] == 2023
            and (r["Rainfall"], r["Humidity"], r["Temperature"])
            == PLACEHOLDER_CLIMATE_2023
        )
        r["Climate_Is_Placeholder"] = is_placeholder
        if is_placeholder:
            placeholder_count += 1

    # Per-province outlier audit (3 SD flag + 2 SD notable extremes)
    prov_yields: dict[str, list[float]] = defaultdict(list)
    for r in rows:
        prov_yields[r["Province"]].append(r["Yield"])

    outliers_3sd = []
    extremes_2sd = []
    for r in rows:
        vals = prov_yields[r["Province"]]
        mu = statistics.mean(vals)
        sd = statistics.stdev(vals)
        z = abs(r["Yield"] - mu) / sd if sd > 0 else 0.0
        r["Yield_Outlier_3SD"] = z > 3.0
        if z > 3.0:
            outliers_3sd.append(
                {
                    "Province": r["Province"],
                    "Year": r["Year"],
                    "Yield": round(r["Yield"], 4),
                    "Province_Mean": round(mu, 4),
                    "Z_Score": round(z, 2),
                }
            )
        elif z > 2.0:
            extremes_2sd.append(
                {
                    "Province": r["Province"],
                    "Year": r["Year"],
                    "Yield": round(r["Yield"], 4),
                    "Province_Mean": round(mu, 4),
                    "Z_Score": round(z, 2),
                }
            )

    after_stats = {
        "overall": _yield_stats(rows),
        "Kalimantan": _yield_stats(rows, "Kalimantan"),
        "Sulawesi": _yield_stats(rows, "Sulawesi"),
    }

    sorted_by_yield = sorted(rows, key=lambda r: r["Yield"])
    bottom_5 = [
        {
            "Province": r["Province"],
            "Year": r["Year"],
            "Yield": round(r["Yield"], 4),
        }
        for r in sorted_by_yield[:5]
    ]
    top_5 = [
        {
            "Province": r["Province"],
            "Year": r["Year"],
            "Yield": round(r["Yield"], 4),
        }
        for r in sorted_by_yield[-5:][::-1]
    ]

    modeling_rows = [r for r in rows if not r["Climate_Is_Placeholder"]]

    cleaned_csv = processed_dir / "rice_yield_2018_2023_cleaned.csv"
    modeling_csv = processed_dir / "rice_yield_2018_2022_modeling.csv"
    report_path = processed_dir / "cleaning_report.json"

    _write_csv(cleaned_csv, rows)
    _write_csv(modeling_csv, modeling_rows)

    report = {
        "raw_file": str(raw_path),
        "total_rows": len(rows),
        "modeling_rows": len(modeling_rows),
        "missing_values": 0,
        "transposed_blocks_fixed": {
            "kalimantan_rows_total": 30,
            "kalimantan_rows_modified": kalimantan_modified,
            "sulawesi_rows_total": 36,
            "sulawesi_rows_modified": sulawesi_modified,
            "total_block_rows": 66,
            "total_rows_modified": kalimantan_modified + sulawesi_modified,
        },
        "placeholder_2023_climate_rows": placeholder_count,
        "yield_stats_before": before_stats,
        "yield_stats_after": after_stats,
        "outliers_3sd": outliers_3sd,
        "notable_extremes_2sd": extremes_2sd,
        "top_5_yields": top_5,
        "bottom_5_yields": bottom_5,
    }
    report_path.write_text(json.dumps(report, indent=2), encoding="utf-8")
    print(f"Cleaned {len(rows)} rows -> {cleaned_csv}")
    print(f"Modeling {len(modeling_rows)} rows -> {modeling_csv}")
    print(f"Audit report -> {report_path}")


if __name__ == "__main__":
    main()

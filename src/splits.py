"""Validation splitters for Random, Temporal (expanding window), and Spatial CV."""

from __future__ import annotations

from dataclasses import dataclass
import pandas as pd
from sklearn.model_selection import train_test_split

from config import RANDOM_SEED, SPATIAL_SEEDS


@dataclass
class SplitData:
    name: str
    train_df: pd.DataFrame
    test_df: pd.DataFrame
    metadata: dict


def get_random_split(
    df: pd.DataFrame, seed: int = RANDOM_SEED
) -> SplitData:
    """Stratified split holding out 1 year per province (34 test / 170 train)."""
    train_df, test_df = train_test_split(
        df,
        test_size=34,
        stratify=df["Province"],
        random_state=seed,
    )
    return SplitData(
        name="random_stratified",
        train_df=train_df.reset_index(drop=True),
        test_df=test_df.reset_index(drop=True),
        metadata={"seed": seed, "n_train": len(train_df), "n_test": len(test_df)},
    )


def get_temporal_splits(df: pd.DataFrame) -> list[SplitData]:
    """4 expanding-window temporal splits on 2018-2023 seasonal data."""
    windows = [
        ("2018-2019 -> 2020", [2018, 2019], 2020),
        ("2018-2020 -> 2021", [2018, 2019, 2020], 2021),
        ("2018-2021 -> 2022", [2018, 2019, 2020, 2021], 2022),
        ("2018-2022 -> 2023", [2018, 2019, 2020, 2021, 2022], 2023),
    ]
    splits = []
    for label, train_years, test_year in windows:
        tr = df[df["Year"].isin(train_years)].reset_index(drop=True)
        te = df[df["Year"] == test_year].reset_index(drop=True)
        splits.append(
            SplitData(
                name=label,
                train_df=tr,
                test_df=te,
                metadata={
                    "train_years": train_years,
                    "test_year": test_year,
                    "n_train": len(tr),
                    "n_test": len(te),
                },
            )
        )
    return splits


def get_spatial_splits(
    df: pd.DataFrame, seeds: list[int] = SPATIAL_SEEDS
) -> list[SplitData]:
    """80/20 province-level splits stratified by Island_Region across multiple seeds."""
    prov_table = (
        df[["Province", "Island_Region"]]
        .drop_duplicates()
        .sort_values("Province")
        .reset_index(drop=True)
    )
    splits = []
    for seed in seeds:
        train_provs, test_provs = train_test_split(
            prov_table["Province"],
            test_size=0.2,
            stratify=prov_table["Island_Region"],
            random_state=seed,
        )
        train_set = set(train_provs)
        test_set = set(test_provs)
        tr = df[df["Province"].isin(train_set)].reset_index(drop=True)
        te = df[df["Province"].isin(test_set)].reset_index(drop=True)
        splits.append(
            SplitData(
                name=f"spatial_seed_{seed}",
                train_df=tr,
                test_df=te,
                metadata={
                    "seed": seed,
                    "n_train_provinces": len(train_set),
                    "n_test_provinces": len(test_set),
                    "held_out_provinces": sorted(test_set),
                    "n_train": len(tr),
                    "n_test": len(te),
                },
            )
        )
    return splits

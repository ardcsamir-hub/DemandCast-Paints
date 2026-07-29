from pathlib import Path

import numpy as np
import pandas as pd


INPUT_PATH = Path("data/raw/synthetic_sales.csv")
OUTPUT_PATH = Path("data/processed/model_dataset.csv")

GROUP_COLUMNS = [
    "ProductId",
    "Region",
    "Channel",
]


def validate_data(df: pd.DataFrame) -> None:
    required_columns = {
        "Date",
        "ProductId",
        "ProductFamily",
        "Region",
        "Channel",
        "UnitPrice",
        "DiscountPct",
        "PromotionFlag",
        "DistributionPoints",
        "CustomerCount",
        "CurrentStockQty",
        "InboundQty",
        "DemandQty",
    }

    missing_columns = required_columns.difference(df.columns)

    if missing_columns:
        raise ValueError(
            f"Faltan columnas obligatorias: {sorted(missing_columns)}"
        )

    if df["DemandQty"].lt(0).any():
        raise ValueError("DemandQty contiene valores negativos")

    if df["UnitPrice"].le(0).any():
        raise ValueError("UnitPrice contiene valores no válidos")

    duplicate_count = df.duplicated(
        subset=["Date", "ProductId", "Region", "Channel"]
    ).sum()

    if duplicate_count > 0:
        raise ValueError(
            f"Se encontraron {duplicate_count} registros duplicados"
        )


def create_features(df: pd.DataFrame) -> pd.DataFrame:
    df = df.copy()

    df["Date"] = pd.to_datetime(df["Date"])

    df.sort_values(
        GROUP_COLUMNS + ["Date"],
        inplace=True,
    )

    grouped_demand = df.groupby(
        GROUP_COLUMNS,
        observed=True,
    )["DemandQty"]

    df["DemandLag1"] = grouped_demand.shift(1)
    df["DemandLag2"] = grouped_demand.shift(2)
    df["DemandLag4"] = grouped_demand.shift(4)

    shifted_demand = grouped_demand.shift(1)

    df["RollingMean4"] = (
        shifted_demand.groupby(
            [
                df["ProductId"],
                df["Region"],
                df["Channel"],
            ],
            observed=True,
        )
        .rolling(window=4, min_periods=4)
        .mean()
        .reset_index(level=[0, 1, 2], drop=True)
    )

    df["RollingMean8"] = (
        shifted_demand.groupby(
            [
                df["ProductId"],
                df["Region"],
                df["Channel"],
            ],
            observed=True,
        )
        .rolling(window=8, min_periods=8)
        .mean()
        .reset_index(level=[0, 1, 2], drop=True)
    )

    df["RollingStd4"] = (
        shifted_demand.groupby(
            [
                df["ProductId"],
                df["Region"],
                df["Channel"],
            ],
            observed=True,
        )
        .rolling(window=4, min_periods=4)
        .std()
        .reset_index(level=[0, 1, 2], drop=True)
    )

    df["GrowthVsLag4"] = np.where(
        df["DemandLag4"].eq(0),
        np.nan,
        (df["DemandLag1"] - df["DemandLag4"])
        / df["DemandLag4"],
    )

    df["WeekOfYear"] = (
        df["Date"]
        .dt.isocalendar()
        .week
        .astype(int)
    )

    df["Month"] = df["Date"].dt.month
    df["Quarter"] = df["Date"].dt.quarter

    df["HighSeasonFlag"] = (
        df["Month"]
        .isin([10, 11, 12])
        .astype(int)
    )

    required_model_columns = [
        "DemandLag1",
        "DemandLag2",
        "DemandLag4",
        "RollingMean4",
        "RollingMean8",
        "RollingStd4",
    ]

    df.dropna(
        subset=required_model_columns,
        inplace=True,
    )

    return df


def main() -> None:
    if not INPUT_PATH.exists():
        raise FileNotFoundError(
            f"No existe el archivo {INPUT_PATH}. "
            "Ejecuta primero generate_data.py"
        )

    df = pd.read_csv(INPUT_PATH)

    validate_data(df)

    prepared_df = create_features(df)

    OUTPUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    prepared_df.to_csv(OUTPUT_PATH, index=False)

    print(f"Archivo generado: {OUTPUT_PATH}")
    print(f"Filas procesadas: {len(prepared_df):,}")
    print(prepared_df.head())


if __name__ == "__main__":
    main()

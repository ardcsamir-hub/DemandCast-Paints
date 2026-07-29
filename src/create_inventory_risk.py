from pathlib import Path

import numpy as np
import pandas as pd


INPUT_PATH = Path("data/output/forecasts.csv")
OUTPUT_PATH = Path("data/output/inventory_risk.csv")


def assign_risk_level(row: pd.Series) -> str:
    if row["ProjectedStockQty"] < 0:
        return "Critico"

    if row["CoverageWeeks"] < 1:
        return "Alto"

    if row["CoverageWeeks"] < 2:
        return "Medio"

    return "Bajo"


def main() -> None:
    if not INPUT_PATH.exists():
        raise FileNotFoundError(
            f"No existe {INPUT_PATH}. "
            "Ejecuta primero train_model.py"
        )

    df = pd.read_csv(
        INPUT_PATH,
        parse_dates=["Date"],
    )

    latest_date = df["Date"].max()

    risk_df = df[
        df["Date"].eq(latest_date)
    ].copy()

    risk_df["AvailableQty"] = (
        risk_df["CurrentStockQty"]
        + risk_df["InboundQty"]
    )

    risk_df["ProjectedStockQty"] = (
        risk_df["AvailableQty"]
        - risk_df["ForecastDemandQty"]
    )

    risk_df["CoverageWeeks"] = np.where(
        risk_df["ForecastDemandQty"].gt(0),
        risk_df["AvailableQty"]
        / risk_df["ForecastDemandQty"],
        np.nan,
    )

    risk_df["PotentialShortageQty"] = np.where(
        risk_df["ProjectedStockQty"].lt(0),
        risk_df["ProjectedStockQty"].abs(),
        0,
    )

    risk_df["StockoutRisk"] = risk_df.apply(
        assign_risk_level,
        axis=1,
    )

    risk_order = {
        "Critico": 1,
        "Alto": 2,
        "Medio": 3,
        "Bajo": 4,
    }

    risk_df["StockoutRiskOrder"] = (
        risk_df["StockoutRisk"]
        .map(risk_order)
    )

    risk_df.sort_values(
        [
            "StockoutRiskOrder",
            "PotentialShortageQty",
        ],
        ascending=[True, False],
        inplace=True,
    )

    OUTPUT_PATH.parent.mkdir(
        parents=True,
        exist_ok=True,
    )

    risk_df.to_csv(
        OUTPUT_PATH,
        index=False,
    )

    print(f"Fecha evaluada: {latest_date.date()}")
    print(f"Archivo generado: {OUTPUT_PATH}")

    print("\nResumen por riesgo")
    print(
        risk_df["StockoutRisk"]
        .value_counts()
        .to_string()
    )

    print("\nProductos con mayor déficit")
    print(
        risk_df[
            [
                "ProductId",
                "Region",
                "Channel",
                "ForecastDemandQty",
                "AvailableQty",
                "ProjectedStockQty",
                "StockoutRisk",
            ]
        ]
        .head(10)
        .to_string(index=False)
    )


if __name__ == "__main__":
    main()

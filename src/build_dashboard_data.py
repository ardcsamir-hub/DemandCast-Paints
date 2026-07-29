from pathlib import Path
import json

import pandas as pd


FORECAST_PATH = Path("data/output/forecasts.csv")
RISK_PATH = Path("data/output/inventory_risk.csv")
METRICS_PATH = Path("data/output/model_metrics.csv")
OUTPUT_PATH = Path("dashboard/data/dashboard_data.js")


def format_millions(value: float) -> str:
    return f"{value / 1_000_000:.2f}M"


def load_forecast_data() -> pd.DataFrame:
    if not FORECAST_PATH.exists():
        raise FileNotFoundError(
            f"No existe {FORECAST_PATH}. Ejecuta primero train_model.py"
        )

    return pd.read_csv(
        FORECAST_PATH,
        parse_dates=["Date"],
    )


def load_risk_data() -> pd.DataFrame:
    if not RISK_PATH.exists():
        raise FileNotFoundError(
            f"No existe {RISK_PATH}. Ejecuta primero create_inventory_risk.py"
        )

    return pd.read_csv(
        RISK_PATH,
        parse_dates=["Date"],
    )


def load_model_metrics() -> pd.DataFrame:
    if not METRICS_PATH.exists():
        raise FileNotFoundError(
            f"No existe {METRICS_PATH}. Ejecuta primero train_model.py"
        )

    return pd.read_csv(METRICS_PATH)


def build_dashboard_data() -> dict:
    forecast_df = load_forecast_data()
    risk_df = load_risk_data()
    metrics_df = load_model_metrics()

    weekly_forecast = (
        forecast_df
        .groupby("Date", as_index=False)
        .agg(
            DemandQty=("DemandQty", "sum"),
            ForecastDemandQty=("ForecastDemandQty", "sum"),
        )
        .sort_values("Date")
    )

    ml_metrics = metrics_df.loc[
        metrics_df["Model"].eq("HistGradientBoosting")
    ].iloc[0]

    risk_summary = (
        risk_df["StockoutRisk"]
        .value_counts()
        .to_dict()
    )

    critical_count = int(
        risk_summary.get("Critico", 0)
    )

    high_count = int(
        risk_summary.get("Alto", 0)
    )

    medium_count = int(
        risk_summary.get("Medio", 0)
    )

    low_count = int(
        risk_summary.get("Bajo", 0)
    )

    top_risk = (
        risk_df
        .sort_values(
            [
                "StockoutRiskOrder",
                "PotentialShortageQty",
            ],
            ascending=[True, False],
        )
        .head(10)
    )

    risk_rows = []

    for _, row in top_risk.iterrows():
        risk_rows.append(
            {
                "p": row["ProductId"],
                "f": row["ProductFamily"],
                "r": row["Region"],
                "c": row["Channel"],
                "s": round(float(row["CurrentStockQty"]), 2),
                "i": round(float(row["InboundQty"]), 2),
                "fc": round(float(row["ForecastDemandQty"]), 2),
                "cov": round(float(row["CoverageWeeks"]), 2),
                "d": round(float(row["PotentialShortageQty"]), 2),
                "level": (
                    "Crítico"
                    if row["StockoutRisk"] == "Critico"
                    else row["StockoutRisk"]
                ),
            }
        )

    family_summary = (
        risk_df
        .groupby(
            "ProductFamily",
            as_index=False,
        )
        .agg(
            PotentialShortageQty=(
                "PotentialShortageQty",
                "sum",
            )
        )
        .sort_values(
            "PotentialShortageQty",
            ascending=False,
        )
    )

    family_rows = [
        {
            "name": row["ProductFamily"],
            "value": round(
                float(row["PotentialShortageQty"]),
                2,
            ),
        }
        for _, row in family_summary.iterrows()
    ]

    total_actual = float(
        forecast_df["DemandQty"].sum()
    )

    total_forecast = float(
        forecast_df["ForecastDemandQty"].sum()
    )

    dashboard_data = {
        "kpis": {
            "demand": format_millions(total_actual),
            "forecast": format_millions(total_forecast),
            "critical": critical_count,
            "wape": f"{float(ml_metrics['WAPE']) * 100:.1f}%",
        },
        "dates": (
            weekly_forecast["Date"]
            .dt.strftime("%d %b")
            .tolist()
        ),
        "actual": (
            weekly_forecast["DemandQty"]
            .round(2)
            .tolist()
        ),
        "forecast": (
            weekly_forecast["ForecastDemandQty"]
            .round(2)
            .tolist()
        ),
        "riskDistribution": {
            "critical": critical_count,
            "high": high_count,
            "medium": medium_count,
            "low": low_count,
        },
        "risks": risk_rows,
        "families": family_rows,
    }

    return dashboard_data


def main() -> None:
    dashboard_data = build_dashboard_data()

    OUTPUT_PATH.parent.mkdir(
        parents=True,
        exist_ok=True,
    )

    json_text = json.dumps(
        dashboard_data,
        ensure_ascii=False,
        indent=2,
    )

    js_content = (
        f"window.dashboardData = {json_text};\n"
    )

    OUTPUT_PATH.write_text(
        js_content,
        encoding="utf-8",
    )

    print(
        f"Archivo generado: {OUTPUT_PATH}"
    )


if __name__ == "__main__":
    main()
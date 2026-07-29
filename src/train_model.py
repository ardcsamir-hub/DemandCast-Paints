from pathlib import Path

import joblib
import numpy as np
import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.ensemble import HistGradientBoostingRegressor
from sklearn.inspection import permutation_importance
from sklearn.metrics import (
    mean_absolute_error,
    mean_squared_error,
    r2_score,
)
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder


INPUT_PATH = Path("data/processed/model_dataset.csv")
MODEL_PATH = Path("models/demand_forecast_model.joblib")
FORECAST_PATH = Path("data/output/forecasts.csv")
METRICS_PATH = Path("data/output/model_metrics.csv")
IMPORTANCE_PATH = Path("data/output/feature_importance.csv")


NUMERIC_FEATURES = [
    "UnitPrice",
    "DiscountPct",
    "PromotionFlag",
    "DistributionPoints",
    "CustomerCount",
    "DemandLag1",
    "DemandLag2",
    "DemandLag4",
    "RollingMean4",
    "RollingMean8",
    "RollingStd4",
    "GrowthVsLag4",
    "WeekOfYear",
    "Month",
    "Quarter",
    "HighSeasonFlag",
    "HolidayFlag",
]

CATEGORICAL_FEATURES = [
    "ProductId",
    "ProductFamily",
    "Region",
    "Channel",
]

TARGET = "DemandQty"


def calculate_wape(
    y_true: pd.Series,
    y_pred: np.ndarray,
) -> float:
    denominator = np.abs(y_true).sum()

    if denominator == 0:
        return np.nan

    return np.abs(y_true - y_pred).sum() / denominator


def calculate_bias(
    y_true: pd.Series,
    y_pred: np.ndarray,
) -> float:
    denominator = y_true.sum()

    if denominator == 0:
        return np.nan

    return (y_pred.sum() - y_true.sum()) / denominator


def evaluate_model(
    model_name: str,
    y_true: pd.Series,
    y_pred: np.ndarray,
) -> dict:
    return {
        "Model": model_name,
        "MAE": mean_absolute_error(
            y_true,
            y_pred,
        ),
        "RMSE": mean_squared_error(
            y_true,
            y_pred,
        )
        ** 0.5,
        "WAPE": calculate_wape(
            y_true,
            y_pred,
        ),
        "Bias": calculate_bias(
            y_true,
            y_pred,
        ),
        "R2": r2_score(
            y_true,
            y_pred,
        ),
    }


def temporal_split(
    df: pd.DataFrame,
) -> tuple[pd.DataFrame, pd.DataFrame]:
    unique_dates = sorted(df["Date"].unique())

    test_weeks = 12

    if len(unique_dates) <= test_weeks:
        raise ValueError(
            "No existen suficientes fechas para realizar "
            f"una división temporal con {test_weeks} semanas de prueba."
        )

    cutoff_date = unique_dates[-test_weeks]

    train_df = df[
        df["Date"] < cutoff_date
    ].copy()

    test_df = df[
        df["Date"] >= cutoff_date
    ].copy()

    return train_df, test_df


def build_pipeline() -> Pipeline:
    preprocessor = ColumnTransformer(
        transformers=[
            (
                "numeric",
                "passthrough",
                NUMERIC_FEATURES,
            ),
            (
                "categorical",
                OneHotEncoder(
                    handle_unknown="ignore",
                    sparse_output=False,
                ),
                CATEGORICAL_FEATURES,
            ),
        ],
        remainder="drop",
    )

    model = HistGradientBoostingRegressor(
        learning_rate=0.07,
        max_iter=250,
        max_leaf_nodes=31,
        min_samples_leaf=25,
        l2_regularization=1.0,
        random_state=42,
    )

    return Pipeline(
        steps=[
            (
                "preprocessor",
                preprocessor,
            ),
            (
                "model",
                model,
            ),
        ]
    )


def validate_columns(
    df: pd.DataFrame,
    required_columns: list[str],
) -> None:
    missing_columns = [
        column
        for column in required_columns
        if column not in df.columns
    ]

    if missing_columns:
        raise ValueError(
            "Faltan columnas requeridas en el dataset: "
            + ", ".join(missing_columns)
        )


def main() -> None:
    if not INPUT_PATH.exists():
        raise FileNotFoundError(
            f"No existe {INPUT_PATH}. "
            "Ejecuta primero prepare_data.py"
        )

    df = pd.read_csv(
        INPUT_PATH,
        parse_dates=["Date"],
    )

    features = (
        NUMERIC_FEATURES
        + CATEGORICAL_FEATURES
    )

    required_columns = features + [
        "Date",
        "YearWeek",
        "CurrentStockQty",
        "InboundQty",
        TARGET,
    ]

    validate_columns(
        df,
        required_columns,
    )

    df = df.sort_values(
        "Date"
    ).reset_index(
        drop=True
    )

    train_df, test_df = temporal_split(df)

    if train_df.empty:
        raise ValueError(
            "La muestra de entrenamiento está vacía."
        )

    if test_df.empty:
        raise ValueError(
            "La muestra de prueba está vacía."
        )

    X_train = train_df[
        features
    ].copy()

    y_train = train_df[
        TARGET
    ].copy()

    X_test = test_df[
        features
    ].copy()

    y_test = test_df[
        TARGET
    ].copy()

    baseline_predictions = (
        test_df["RollingMean4"]
        .fillna(0)
        .clip(lower=0)
        .to_numpy()
    )

    pipeline = build_pipeline()

    pipeline.fit(
        X_train,
        y_train,
    )

    ml_predictions = pipeline.predict(
        X_test
    )

    ml_predictions = np.clip(
        ml_predictions,
        0,
        None,
    )

    baseline_metrics = evaluate_model(
        "RollingMean4Baseline",
        y_test,
        baseline_predictions,
    )

    ml_metrics = evaluate_model(
        "HistGradientBoosting",
        y_test,
        ml_predictions,
    )

    metrics_df = pd.DataFrame(
        [
            baseline_metrics,
            ml_metrics,
        ]
    )

    forecast_df = test_df[
        [
            "Date",
            "YearWeek",
            "ProductId",
            "ProductFamily",
            "Region",
            "Channel",
            "CurrentStockQty",
            "InboundQty",
            "DemandQty",
        ]
    ].copy()

    forecast_df[
        "BaselineForecastQty"
    ] = baseline_predictions.round(2)

    forecast_df[
        "ForecastDemandQty"
    ] = ml_predictions.round(2)

    forecast_df[
        "AbsoluteErrorQty"
    ] = (
        forecast_df["DemandQty"]
        - forecast_df["ForecastDemandQty"]
    ).abs()

    forecast_df[
        "ForecastErrorQty"
    ] = (
        forecast_df["ForecastDemandQty"]
        - forecast_df["DemandQty"]
    )

    MODEL_PATH.parent.mkdir(
        parents=True,
        exist_ok=True,
    )

    FORECAST_PATH.parent.mkdir(
        parents=True,
        exist_ok=True,
    )

    METRICS_PATH.parent.mkdir(
        parents=True,
        exist_ok=True,
    )

    IMPORTANCE_PATH.parent.mkdir(
        parents=True,
        exist_ok=True,
    )

    joblib.dump(
        pipeline,
        MODEL_PATH,
    )

    forecast_df.to_csv(
        FORECAST_PATH,
        index=False,
    )

    metrics_df.to_csv(
        METRICS_PATH,
        index=False,
    )

    # Se genera una sola muestra para mantener alineados
    # X_importance e y_importance.
    sample_size = min(
        3000,
        len(X_test),
    )

    sample_index = X_test.sample(
        n=sample_size,
        random_state=42,
    ).index

    X_importance = X_test.loc[
        sample_index
    ].copy()

    y_importance = y_test.loc[
        sample_index
    ].copy()

    importance_result = permutation_importance(
        pipeline,
        X_importance,
        y_importance,
        n_repeats=3,
        random_state=42,
        scoring="neg_mean_absolute_error",
        n_jobs=-1,
    )

    importance_df = pd.DataFrame(
        {
            "Feature": features,
            "Importance": (
                importance_result.importances_mean
            ),
            "ImportanceStd": (
                importance_result.importances_std
            ),
        }
    ).sort_values(
        "Importance",
        ascending=False,
    )

    importance_df[
        "Importance"
    ] = importance_df[
        "Importance"
    ].round(6)

    importance_df[
        "ImportanceStd"
    ] = importance_df[
        "ImportanceStd"
    ].round(6)

    importance_df.to_csv(
        IMPORTANCE_PATH,
        index=False,
    )

    print("\nDivisión temporal")
    print(
        "Train: "
        f"{train_df['Date'].min().date()} "
        "a "
        f"{train_df['Date'].max().date()}"
    )
    print(
        "Test:  "
        f"{test_df['Date'].min().date()} "
        "a "
        f"{test_df['Date'].max().date()}"
    )

    print("\nTamaño de las muestras")
    print(
        f"Train: {len(train_df):,} registros"
    )
    print(
        f"Test:  {len(test_df):,} registros"
    )
    print(
        "Importancia por permutación: "
        f"{sample_size:,} registros"
    )

    print("\nMétricas")
    print(
        metrics_df.to_string(
            index=False
        )
    )

    print("\nVariables más importantes")
    print(
        importance_df.head(10).to_string(
            index=False
        )
    )

    print(f"\nModelo guardado: {MODEL_PATH}")
    print(f"Predicciones: {FORECAST_PATH}")
    print(f"Métricas: {METRICS_PATH}")
    print(f"Importancia: {IMPORTANCE_PATH}")


if __name__ == "__main__":
    main()

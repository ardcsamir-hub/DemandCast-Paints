from pathlib import Path

import numpy as np
import pandas as pd


RANDOM_SEED = 42
OUTPUT_PATH = Path("data/raw/synthetic_sales.csv")


def generate_synthetic_data() -> pd.DataFrame:
    rng = np.random.default_rng(RANDOM_SEED)

    dates = pd.date_range(
        start="2024-01-01",
        periods=104,
        freq="W-MON",
    )

    products = [f"PROD_{i:02d}" for i in range(1, 21)]
    regions = ["Lima", "Norte", "Centro", "Sur"]
    channels = ["Retail", "Distribuidor", "Industrial"]

    product_families = {
        product: rng.choice(
            [
                "Pintura Latex",
                "Esmaltes",
                "Recubrimientos Industriales",
                "Complementos",
            ]
        )
        for product in products
    }

    product_base_demand = {
        product: rng.integers(70, 260)
        for product in products
    }

    product_base_price = {
        product: rng.uniform(35, 180)
        for product in products
    }

    region_factor = {
        "Lima": 1.25,
        "Norte": 1.00,
        "Centro": 0.85,
        "Sur": 0.90,
    }

    channel_factor = {
        "Retail": 1.00,
        "Distribuidor": 1.20,
        "Industrial": 0.80,
    }

    rows = []

    for date in dates:
        week_of_year = int(date.isocalendar().week)
        month = date.month

        seasonal_factor = (
            1.15
            if month in [10, 11, 12]
            else 0.90
            if month in [2, 3]
            else 1.00
        )

        trend_factor = 1 + (date - dates.min()).days / 365 * 0.025

        holiday_flag = int(month in [7, 12])

        for product in products:
            product_family = product_families[product]
            base_demand = product_base_demand[product]
            base_price = product_base_price[product]

            for region in regions:
                for channel in channels:
                    promotion_flag = int(rng.random() < 0.12)

                    discount_pct = (
                        rng.uniform(0.05, 0.20)
                        if promotion_flag
                        else rng.uniform(0.00, 0.04)
                    )

                    price_noise = rng.normal(1.00, 0.025)
                    unit_price = base_price * price_noise * (1 - discount_pct)

                    promotion_factor = (
                        rng.uniform(1.10, 1.35)
                        if promotion_flag
                        else 1.00
                    )

                    price_factor = max(
                        0.70,
                        1.10 - (unit_price / base_price - 1) * 1.8,
                    )

                    distribution_points = int(
                        max(
                            5,
                            rng.normal(
                                30 * region_factor[region],
                                5,
                            ),
                        )
                    )

                    customer_count = int(
                        max(
                            3,
                            rng.normal(
                                20 * channel_factor[channel],
                                4,
                            ),
                        )
                    )

                    noise = rng.normal(1.00, 0.12)

                    demand_qty = (
                        base_demand
                        * region_factor[region]
                        * channel_factor[channel]
                        * seasonal_factor
                        * trend_factor
                        * promotion_factor
                        * price_factor
                        * noise
                    )

                    demand_qty = max(0, int(round(demand_qty)))

                    current_stock_qty = int(
                        max(
                            0,
                            demand_qty * rng.uniform(0.7, 2.8),
                        )
                    )

                    inbound_qty = (
                        int(demand_qty * rng.uniform(0.4, 1.3))
                        if rng.random() < 0.35
                        else 0
                    )

                    rows.append(
                        {
                            "Date": date,
                            "YearWeek": f"{date.isocalendar().year}-{week_of_year:02d}",
                            "ProductId": product,
                            "ProductFamily": product_family,
                            "Region": region,
                            "Channel": channel,
                            "UnitPrice": round(unit_price, 2),
                            "DiscountPct": round(discount_pct, 4),
                            "PromotionFlag": promotion_flag,
                            "DistributionPoints": distribution_points,
                            "CustomerCount": customer_count,
                            "HolidayFlag": holiday_flag,
                            "CurrentStockQty": current_stock_qty,
                            "InboundQty": inbound_qty,
                            "DemandQty": demand_qty,
                        }
                    )

    df = pd.DataFrame(rows)

    df.sort_values(
        ["ProductId", "Region", "Channel", "Date"],
        inplace=True,
    )

    return df


def main() -> None:
    OUTPUT_PATH.parent.mkdir(parents=True, exist_ok=True)

    df = generate_synthetic_data()
    df.to_csv(OUTPUT_PATH, index=False)

    print(f"Archivo generado: {OUTPUT_PATH}")
    print(f"Filas: {len(df):,}")
    print(f"Columnas: {len(df.columns)}")
    print(df.head())


if __name__ == "__main__":
    main()

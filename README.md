# DemandCast Paints | Demand Forecasting & Inventory Risk Analytics

## Demo

**Live Dashboard**

https://ardcsamir-hub.github.io/DemandCast-Paints/

**GitHub Repository**

https://github.com/ardcsamir-hub/DemandCast-Paints

---

## Project Overview

DemandCast Paints is an end-to-end Machine Learning project focused on **weekly demand forecasting** and **inventory risk analytics** for a hypothetical company in the paints and coatings industry.

The project demonstrates a complete analytics workflow, from synthetic data generation to predictive modeling and business-oriented visualization.

The solution includes:

- Synthetic data generation
- Data preparation and feature engineering
- Demand forecasting using Machine Learning
- Baseline model comparison
- Model evaluation
- Inventory risk calculation
- Interactive dashboard
- Automated pipeline
- SQL data model proposal

> **Note**
>
> This project uses **synthetic data exclusively** for educational and portfolio purposes. It does not contain confidential information or data from any real company.

---

# Business Problem

Companies with hundreds or thousands of SKUs must continuously answer questions such as:

- Which products are likely to experience stock shortages?
- How much inventory should be replenished?
- Which regions require immediate attention?
- Which product families represent the highest inventory risk?
- How accurate are our demand forecasts?

Traditional forecasting methods based solely on historical averages often fail to capture:

- Seasonality
- Promotions
- Price changes
- Regional behavior
- Channel differences
- Recent demand trends

---

# Business Objective

Predict weekly product demand and transform forecasts into actionable inventory indicators such as:

- Forecast Accuracy
- Inventory Coverage
- Potential Shortage
- Stockout Risk
- Suggested Purchase Quantity

---

# Business Value

This project demonstrates how predictive analytics can support operational and tactical decision-making.

Instead of delivering only demand forecasts, the solution converts predictions into business indicators that help prioritize inventory decisions.

Expected business benefits include:

- Improved demand visibility
- Early identification of stockout risks
- Better inventory allocation
- More informed replenishment decisions
- Reduced forecasting error
- Executive monitoring through interactive dashboards

---

# Solution Architecture

```text
Synthetic Data
        │
        ▼
Data Preparation
        │
        ▼
Feature Engineering
        │
        ▼
Machine Learning
        │
        ▼
Forecast
        │
        ▼
Inventory Risk
        │
        ▼
Interactive Dashboard
```

The repository also includes an SQL layer representing how the solution could be persisted in a relational database.

---

# Dataset

The dataset was generated synthetically using Python.

## Simulated Scope

- 104 weeks
- 20 products
- 4 product families
- 4 regions
- 3 sales channels

## Main Variables

| Variable | Description |
|------------|-------------|
| Date | Week |
| ProductId | Product code |
| ProductFamily | Product family |
| Region | Sales region |
| Channel | Sales channel |
| UnitPrice | Selling price |
| DiscountPct | Discount percentage |
| PromotionFlag | Promotion indicator |
| CustomerCount | Number of customers |
| DistributionPoints | Distribution coverage |
| CurrentStockQty | Current inventory |
| InboundQty | Incoming inventory |
| DemandQty | Historical demand |

---

# Feature Engineering

Historical variables

- DemandLag1
- DemandLag2
- DemandLag4
- RollingMean4
- RollingMean8
- RollingStd4
- GrowthVsLag4

Calendar variables

- WeekOfYear
- Month
- Quarter
- HighSeasonFlag
- HolidayFlag

To prevent data leakage, all historical variables are calculated using only information available before the prediction period.

---

# Models

## Baseline

RollingMean4Baseline

Average demand over the previous four weeks.

## Machine Learning

HistGradientBoostingRegressor

Reasons for selection:

- Fast training
- Strong performance on tabular datasets
- Handles nonlinear relationships
- Minimal preprocessing
- Good generalization

---

# Model Evaluation

| Metric | Description |
|---------|-------------|
| MAE | Mean Absolute Error |
| RMSE | Root Mean Squared Error |
| WAPE | Weighted Absolute Percentage Error |
| Bias | Forecast bias |
| R² | Coefficient of determination |

---

# Results

| Model | MAE | RMSE | WAPE | Bias | R² |
|------|------:|------:|------:|------:|------:|
| RollingMean4Baseline | 37.39 | 53.87 | 15.41% | -2.92% | 0.722 |
| HistGradientBoosting | 26.73 | 36.80 | 11.02% | -1.74% | 0.870 |

## Executive Summary

Compared to the baseline model, HistGradientBoostingRegressor achieved:

- 28.5% lower MAE
- 31.7% lower RMSE
- 28.5% lower WAPE
- Forecast Accuracy increased from **84.6%** to **89.0%**
- R² improved from **0.722** to **0.870**

The model consistently outperformed the historical moving-average baseline across all evaluation metrics.

---

# Inventory Risk Logic

Forecasts are transformed into operational indicators.

Available Inventory

```text
Current Stock + Inbound
```

Coverage

```text
Available Inventory / Forecast Demand
```

Potential Shortage

```text
MAX(0, Forecast Demand - Available Inventory)
```

Risk Categories

| Condition | Risk |
|-----------|------|
| Negative projected stock | Critical |
| Coverage < 1 week | High |
| Coverage between 1–2 weeks | Medium |
| Coverage > 2 weeks | Low |

---

# Dashboard

![Dashboard](reports/figures/dashboard.png)

The dashboard provides executive and operational visibility through:

## Executive KPIs

- Actual Demand
- Forecast Demand
- Forecast Accuracy
- Bias
- Critical Risks
- Potential Shortage

## Model Performance

- WAPE
- MAE
- RMSE
- R²

## Inventory Analytics

- Forecast vs Actual
- Inventory Risk Distribution
- Shortage by Product Family
- Critical Products Table
- Suggested Purchase Quantity

## Interactive Filters

- Region
- Channel
- Product Family

---

# Repository Structure

```text
DemandCast-Paints/

├── docs/
│   ├── index.html
│   └── data/
│       └── dashboard_data.js
│
├── data/
├── models/
├── notebooks/
├── reports/
├── sql/
├── src/
├── README.md
├── requirements.txt
└── .gitignore
```

---

# Installation

Create virtual environment

```powershell
python -m venv .venv
```

Install dependencies

```powershell
pip install -r requirements.txt
```

Run pipeline

```powershell
python src/run_pipeline.py
```

Launch dashboard

```powershell
python -m http.server 8000
```

Open

```text
http://localhost:8000/docs/
```

or

```text
https://ardcsamir-hub.github.io/DemandCast-Paints/
```

---

# Technologies

- Python
- pandas
- NumPy
- scikit-learn
- SQL
- HTML
- CSS
- JavaScript
- Git
- GitHub Pages

---

# Future Improvements

- Time Series Cross Validation
- Hyperparameter Optimization
- Feature Importance Dashboard
- Model Monitoring
- Experiment Tracking
- REST API
- Docker
- Cloud Deployment
- Automated Retraining
- CI/CD Pipeline

---

# Author

**Samir Alvarado**

Economist specialized in Data Science, Business Intelligence and Applied Analytics.

**Areas of Interest**

- Machine Learning
- Forecasting
- Predictive Analytics
- Business Intelligence
- Supply Chain Analytics
- Inventory Optimization
- Python
- SQL
- Power BI

LinkedIn:

https://www.linkedin.com/

GitHub:

https://github.com/ardcsamir-hub

---

# License

This project was developed for educational, portfolio and technical demonstration purposes.
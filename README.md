# DemandCast Paints

## Descripción

**DemandCast Paints** es un proyecto de Machine Learning orientado al pronóstico de demanda semanal y a la identificación de riesgo de quiebre de inventario para una empresa hipotética del sector de pinturas y recubrimientos.

El proyecto integra:

- Generación de datos sintéticos.
- Limpieza y preparación de datos.
- Ingeniería de variables temporales.
- Entrenamiento de modelos predictivos.
- Comparación contra un modelo base.
- Evaluación mediante métricas de forecasting.
- Cálculo de cobertura y déficit potencial.
- Dashboard HTML interactivo.
- Propuesta de arquitectura con Python, SQL y visualización web.

> **Importante:** este proyecto utiliza exclusivamente datos sintéticos generados con Python. No contiene información interna de QROMA ni de ninguna otra empresa.

---

## Problema de negocio

Una empresa con múltiples productos, regiones y canales necesita anticipar la demanda para apoyar decisiones de:

- Reposición.
- Compras.
- Distribución.
- Asignación de inventario.
- Priorización de productos críticos.
- Planificación comercial.

El uso exclusivo de promedios históricos puede ser insuficiente cuando existen:

- Estacionalidad.
- Promociones.
- Variaciones de precio.
- Diferencias regionales.
- Cambios por canal.
- Tendencias recientes.
- Volatilidad por producto.

---

## Objetivo analítico

Predecir la demanda semanal para cada combinación de:

```text
Date + ProductId + Region + Channel
```

y convertir el resultado del modelo en indicadores accionables de inventario:

- Cobertura proyectada.
- Déficit potencial.
- Riesgo de quiebre.
- Compra sugerida.

---

## Arquitectura

```text
Datos sintéticos
      │
      ▼
Python
- Generación
- Limpieza
- Feature engineering
- Entrenamiento
- Evaluación
      │
      ▼
Archivos analíticos
- forecasts.csv
- model_metrics.csv
- inventory_risk.csv
- feature_importance.csv
      │
      ▼
Dashboard HTML
- KPIs
- Forecast
- Riesgo
- Tabla accionable
- Insights
```

La capa SQL incluida en el repositorio representa cómo podría persistirse la información en una implementación productiva.

---

## Datos

Los datos fueron generados de manera sintética con Python.

### Alcance simulado

- 104 semanas.
- 20 productos.
- 4 regiones.
- 3 canales.
- 4 familias de producto.
- Variables comerciales, temporales y de inventario.

### Familias simuladas

- Pintura Latex.
- Esmaltes.
- Recubrimientos Industriales.
- Complementos.

### Variables principales

| Variable | Descripción |
|---|---|
| `Date` | Fecha de la observación semanal |
| `ProductId` | Código del producto |
| `ProductFamily` | Familia del producto |
| `Region` | Región comercial |
| `Channel` | Canal de venta |
| `UnitPrice` | Precio unitario |
| `DiscountPct` | Porcentaje de descuento |
| `PromotionFlag` | Indicador de promoción |
| `DistributionPoints` | Puntos de distribución |
| `CustomerCount` | Clientes compradores |
| `CurrentStockQty` | Inventario disponible |
| `InboundQty` | Cantidad próxima a ingresar |
| `DemandQty` | Demanda observada |

---

## Ingeniería de variables

Se generaron variables históricas y temporales para mejorar la capacidad predictiva del modelo.

### Variables históricas

- `DemandLag1`
- `DemandLag2`
- `DemandLag4`
- `RollingMean4`
- `RollingMean8`
- `RollingStd4`
- `GrowthVsLag4`

### Variables temporales

- `WeekOfYear`
- `Month`
- `Quarter`
- `HighSeasonFlag`
- `HolidayFlag`

### Prevención de fuga de información

Las variables históricas se construyeron utilizando únicamente información previa a la semana pronosticada.

Ejemplo:

```text
RollingMean4(t) utiliza únicamente las semanas t-1, t-2, t-3 y t-4
```

La división de entrenamiento y prueba se realizó de forma temporal, reservando las últimas 12 semanas para evaluación.

---

## Modelos evaluados

### Modelo base

```text
RollingMean4Baseline
```

Utiliza el promedio móvil de las cuatro semanas anteriores.

### Modelo de Machine Learning

```text
HistGradientBoostingRegressor
```

Se seleccionó por su capacidad para:

- Capturar relaciones no lineales.
- Modelar interacciones entre variables.
- Trabajar eficientemente con datos tabulares.
- Entrenar rápidamente.
- Mantener una implementación sencilla y reproducible.

---

## Métricas de evaluación

| Métrica | Descripción |
|---|---|
| MAE | Error absoluto promedio |
| RMSE | Penaliza errores grandes |
| WAPE | Error absoluto ponderado por volumen |
| Bias | Identifica sobreestimación o subestimación |
| R² | Proporción de variabilidad explicada |

---

## Resultados

| Modelo | MAE | RMSE | WAPE | Bias | R² |
|---|---:|---:|---:|---:|---:|
| RollingMean4Baseline | 37.39 | 53.87 | 15.41% | -2.92% | 0.722 |
| HistGradientBoosting | 26.73 | 36.80 | 11.02% | -1.74% | 0.870 |

### Mejora frente al modelo base

- Reducción de MAE: **28.5%**.
- Reducción de RMSE: **31.7%**.
- Reducción de WAPE: **28.5%**.
- Mejora de Forecast Accuracy: de **84.6%** a **89.0%**.
- Incremento de R²: de **0.722** a **0.870**.
- Reducción del sesgo absoluto: aproximadamente **40.5%**.

### Interpretación

El modelo `HistGradientBoostingRegressor` supera al promedio móvil de cuatro semanas en todas las métricas principales.

El Bias de `-1.74%` indica una ligera tendencia a subestimar la demanda, aunque el valor se mantiene relativamente cercano a cero.

El WAPE de `11.02%` equivale a una precisión agregada aproximada de:

```text
Forecast Accuracy = 100% - WAPE
Forecast Accuracy = 88.98%
```

---

## Riesgo de inventario

El pronóstico se transforma en una capa de decisión mediante:

```text
AvailableQty =
CurrentStockQty + InboundQty
```

```text
ProjectedStockQty =
AvailableQty - ForecastDemandQty
```

```text
CoverageWeeks =
AvailableQty / ForecastDemandQty
```

```text
PotentialShortageQty =
MAX(0, ForecastDemandQty - AvailableQty)
```

### Clasificación de riesgo

| Condición | Riesgo |
|---|---|
| `ProjectedStockQty < 0` | Crítico |
| `CoverageWeeks < 1` | Alto |
| `CoverageWeeks entre 1 y 2` | Medio |
| `CoverageWeeks >= 2` | Bajo |

Estas reglas son demostrativas y deberían calibrarse con información real de:

- Lead time.
- Stock de seguridad.
- Nivel de servicio.
- Frecuencia de reposición.
- Restricciones logísticas.

---

## Dashboard

El proyecto incluye un dashboard HTML interactivo con:

- Demanda real.
- Demanda pronosticada.
- Forecast Accuracy.
- Bias.
- Riesgos críticos.
- Déficit potencial.
- WAPE, MAE, RMSE y R².
- Tendencia real versus pronóstico.
- Distribución de riesgo.
- Déficit por familia.
- Tabla de productos críticos.
- Compra sugerida.
- Filtros por región, canal y familia.
- Insights automáticos.

### Ejecución local

Desde la raíz del proyecto:

```powershell
.\.venv\Scripts\python.exe src\run_pipeline.py
```

Luego:

```powershell
.\.venv\Scripts\python.exe -m http.server 8000
```

Abrir:

```text
http://localhost:8000/dashboard/
```

También puede ejecutarse:

```powershell
.\src\run_project.ps1
```

---

## Estructura del repositorio

```text
demandcast-paints/
│
├── dashboard/
│   ├── index.html
│   └── data/
│       └── dashboard_data.js
│
├── data/
│   ├── raw/
│   ├── processed/
│   └── output/
│       ├── forecasts.csv
│       ├── inventory_risk.csv
│       ├── model_metrics.csv
│       └── feature_importance.csv
│
├── models/
│   └── demand_forecast_model.joblib
│
├── notebooks/
│   └── 01_eda.ipynb
│
├── reports/
│   └── figures/
│
├── sql/
│   └── 01_create_tables.sql
│
├── src/
│   ├── generate_data.py
│   ├── prepare_data.py
│   ├── train_model.py
│   ├── create_inventory_risk.py
│   ├── build_dashboard_data.py
│   ├── run_pipeline.py
│   └── run_project.ps1
│
├── .gitignore
├── README.md
└── requirements.txt
```

---

## Instalación

### 1. Crear entorno virtual

```powershell
python -m venv .venv
```

### 2. Activar entorno

```powershell
.venv\Scripts\activate
```

### 3. Instalar dependencias

```powershell
pip install -r requirements.txt
```

### 4. Ejecutar pipeline

```powershell
python src\run_pipeline.py
```

### 5. Iniciar dashboard

```powershell
python -m http.server 8000
```

---

## Archivos de salida

| Archivo | Contenido |
|---|---|
| `forecasts.csv` | Demanda real, baseline y pronóstico ML |
| `model_metrics.csv` | Métricas de evaluación |
| `inventory_risk.csv` | Cobertura, déficit y clasificación de riesgo |
| `feature_importance.csv` | Importancia de variables |
| `dashboard_data.js` | Datos consumidos por el dashboard |

---

## Insights del prototipo

A partir de la ejecución actual se observa que:

1. El modelo de Machine Learning supera al baseline de promedio móvil.
2. El WAPE disminuye de 15.41% a 11.02%.
3. El Bias permanece negativo, pero mejora frente al baseline.
4. La precisión agregada del modelo es cercana al 89%.
5. La capa de inventario permite identificar productos con déficit proyectado.
6. Los resultados pueden segmentarse por producto, región, canal y familia.

Estos resultados corresponden exclusivamente a datos sintéticos.

---

## Limitaciones

- Los datos son simulados.
- No se utilizan datos internos de QROMA.
- No se modelan restricciones reales de planta o almacén.
- No se incorporan lead times reales.
- No se modela stock de seguridad.
- El efecto promocional es sintético y no causal.
- No se consideran variables externas como clima, construcción o economía.
- El dashboard utiliza los registros de mayor riesgo disponibles para los filtros.

---

## Próximos pasos

- Incorporar validación cruzada temporal.
- Evaluar CatBoost, LightGBM o XGBoost.
- Agregar variables externas.
- Incorporar intervalos de confianza.
- Implementar monitoreo de drift.
- Persistir resultados en SQL Server.
- Agregar versionado de modelos.
- Implementar pruebas automáticas.
- Publicar el dashboard mediante GitHub Pages.
- Crear una API para consumo de predicciones.

---

## Tecnologías

- Python
- pandas
- NumPy
- scikit-learn
- joblib
- SQL
- HTML
- CSS
- JavaScript
- PowerShell
- Git
- GitHub

---
## Dashboard

![Dashboard](reports/figures/dashboard.png)
---

## Autor

**Samir Alvarado**

Economista especializado en Data Science, Business Intelligence y analítica aplicada a negocio.

---

## Licencia

Proyecto desarrollado con fines educativos, demostrativos y de portafolio profesional.

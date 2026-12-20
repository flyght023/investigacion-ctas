# Investigación CTA y réplica de Mulvaney

| Entregable | Archivo |
|---|---|
| Investigación, manual top-down, metodología y comparativa | [01_Informe_CTA.md](01_Informe_CTA.md) |
| Rulebook técnico y análisis forense | [02_Rulebook_Mulvaney.md](02_Rulebook_Mulvaney.md) |
| Guía práctica en España y Daily Trading Playbook | [03_Guia_DIY.md](03_Guia_DIY.md) |
| Matrices | [matriz_evidencia_mulvaney.csv](matriz_evidencia_mulvaney.csv) · [matriz_comparativa.csv](matriz_comparativa.csv) |
| Ejecución interactiva | [Investigacion_CTA.ipynb](Investigacion_CTA.ipynb) |
| Resultados reconstruidos de clase USD | [mulvaney_usd_metrics.csv](resultados/mulvaney_usd_metrics.csv) · [mulvaney_usd_history.png](resultados/mulvaney_usd_history.png) |
| Escenarios de futuros micro | [capital_scenarios.csv](resultados/capital_scenarios.csv) · [capital_sensitivity.png](resultados/capital_sensitivity.png) |
| Comparación de vehículos en USD | [dbmf_mulvaney_common_metrics.csv](resultados/dbmf_mulvaney_common_metrics.csv) · [dbmf_holdings_snapshot_summary.csv](resultados/dbmf_holdings_snapshot_summary.csv) |

## Ejecución

Usa Python 3.11+ y una carpeta de trabajo que contenga este README. En PowerShell, si el alias de tienda de `python` aparece primero, usa el ejecutable de tu instalación.

~~~bash
python -m pip install -r requirements.txt
python -m unittest -v tests
python historical.py
python demo.py data/demo
python backtest.py top --factors data/demo/factors.csv --target data/demo/target.csv --quotes data/demo/contracts.csv --out resultados/sintetico_top
python backtest.py trend --contracts data/demo/contracts.csv --cash data/demo/cash.csv --out resultados/sintetico_trend
~~~

El notebook abre las mismas funciones y usa las mismas dependencias. Para Colab, sube el ZIP a tu sesión, descomprímelo, sitúa el directorio de trabajo en la raíz y ejecuta `%pip install -r requirements.txt`.

### Datos

| Insumo | Esquema y convención |
|---|---|
| Factores top-down | `date,<mercado>,...`; rendimiento simple diario de futuros en exceso de efectivo y sin costes, en unidades compatibles. Columnas en orden predeclarado por tamaño/liquidez. El calendario es el de ejecución. |
| Objetivo | `date,total,cash[,available_date]`; total return y efectivo en decimales. `available_date` es el primer cierre que dispone del NAV o índice observado en `date`. Se aplica también el mínimo de sesiones `publication_lag`. No usar datos corregidos retrospectivamente como si se conocieran en la fecha. |
| Vencimientos | `date,market,sector,contract,first_notice,last_trade,open,high,low,settle,volume,multiplier,tick,fx,margin`. `first_notice` vacío si no existe. PX y tick en unidades del subyacente, multiplicador en moneda de liquidación por punto, `fx` en EUR por moneda y `margin` en EUR por contrato. Incluir ambos vencimientos el día de roll y antes de entrega. |
| Efectivo | `date,cash`; rendimiento diario efectivo sobre patrimonio de comienzo del día, con remuneración del colateral incorporada según tu supuesto. Columna completa en las fechas operativas. |
| Matriz de sectores | JSON con mercado a sector; activar `sector_cap` en `top_down` y pasar `--sectors mercados.json`. |
| Serie mensual oficial | `data/mulvaney_usd_2002_2022.csv`; clase USD, retorno neto mensual publicado, desde marzo de 2002 hasta enero de 2022. Números transcritos de la ficha oficial de enero 2022, rendimiento publicado en pasos de 0,01 pp. `historical.py` verifica el calendario y contrasta cada agregado anual. No sirve como y diario. |

Para una URL HTTPS directa con permiso de descarga, `python backtest.py download URL destino.csv`. No se incorporan claves ni licencias. La exportación de distintos proveedores debe adaptarse al esquema y conservar el momento de publicación de cada dato.

### Comparación de modelos y portfolios

~~~bash
python experiment.py --factors data/mi_panel.csv --target data/mi_objetivo.csv --boundaries 2013-01-01 2016-01-01 2019-01-01 2022-01-01 --out resultados/holdout_top
python calibrate_trend.py --contracts data/futuros.csv --cash data/efectivo.csv --benchmark data/mulvaney_serie_matched.csv --validation-start 2010-01-31 --holdout-start 2019-01-31 --horizons 120 200 300 --out resultados/holdout_trend
python combine.py data/mangas_alineadas.csv --cost-bps 15 --out resultados/carteras
~~~

Las primeras fechas de `--boundaries` son el comienzo de la precarga y los inicios de bloques de validación; la última inicia el holdout. Cada ventana usa solo observaciones anteriores y los coeficientes pueden actualizarse durante el holdout. `experiment.py` selecciona por TE de validación y registra el total de candidatos. Para `calibrate_trend.py`, los datos antes de validación inicializan las señales. La elección minimiza una combinación fija de TE, diferencia de drawdown y asimetría. Suministra un benchmark mensual de la **misma divisa** que la simulación, con conversión de EUR a USD o benchmark convertido de USD a EUR según la exposición FX que quieras medir. `combine.py` acepta `date,top,trend,cash[,stocks,bonds,world,sp500]` y las series deben ser retornos totales en igual frecuencia y divisa.

La rejilla pequeña concentra el cómputo en modelos con contrastes directos. El informe formula las extensiones a regresión robusta, ML, stops de colas gruesas, asignación entera optimizada y validación de múltiples pruebas. `config.yaml` contiene JSON compatible con YAML 1.2 para reducir dependencias; los nombres de método ejecutables son `ols`, `ridge`, `elastic_net`, `kalman`, `ensemble` y `hybrid`. Para Lasso usa `elastic_net` con `l1_ratio=1`. Para OLS/WLS usa `method=ols` y alterna `half_life=null` con un valor positivo. La opción de stop `probabilistic` usa NormalDist con drift cero. Para el control básico, configura `max_tranches=1` y sin salidas parciales.

### Convenciones de simulación

- Top-down: señal en cierre, fill en cierre de la siguiente sesión, P&L por factores sobre el intervalo posterior. Costes proporcionales al turnover. Opcionalmente exporta la última foto en contratos enteros; la curva del modelo de factores conserva pesos continuos. El backtest entero con roll para esa estrategia exige aplicar sus decisiones sobre una cinta de contratos. La CLI exporta la foto de contratos a modo paper y el usuario puede cotejar margen antes de simular un fill.
- Trend: señales al cierre, fills simulados en el siguiente open local, P&L por gaps y tramos intrasesión, coste por roll y margen inicial por contrato. Aplica límites al dar altas, contempla reducciones antes de altas y recalcula stops al cierre. El roll se procesa antes de reducciones de una señal pendiente y puede cobrar el roll completo de la posición, un criterio conservador relativo a netear ambas órdenes.
- El motor puede cargar mercados con calendarios distintos; el llamante valida huecos vs festivos, especificaciones y timestamps por bolsa. La conversión de multiplicadores entre contratos requiere normalización explícita. Los CSV expuestos contienen el contrato observado, un objetivo preliminar de próxima sesión, un stop en escala ajustada y un ledger de fills ejecutados.
- No se modelan el motor de liquidaciones del broker, margin offsets, opciones, una cartera externa de saldos FX, restricciones de participación en volumen, timestamps intradía ni tipo de orden real. Las cifras de riesgo de stop excluyen gaps y parte de los costes. MAE/MFE disponible por campaña mide cierre y fill final. Los resultados de la demostración sintetizan factores y una cinta reproducible y se etiquetan por ruta `sintetico_*`.
- Para comparar Sharpe entre fondos hay que aportar el cash apropiado. En el análisis oficial mensual la tasa de referencia es cero. Los resultados antiguos y las reglas de fuentes fechadas no confirman la cartera ni parámetros de Mulvaney actuales.

**Rastro reproducible.** Conserva ficheros originales y fechas de descarga, catálogo de contratos por fecha, horario operativo y hash del conjunto de entradas. Guarda configuración congelada, resumen de candidatos, fechas de train/validación/holdout, comisiones por contrato y una copia de las versiones del entorno. Las pruebas ejercitan señales al cierre, futuro desconocido, detección de roll, escalado, redondeo y resultados finitos.

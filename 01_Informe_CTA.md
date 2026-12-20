# Replicar managed futures y reconstruir el sistema de Mulvaney

Investigación cuantitativa para un inversor DIY con patrimonio en EUR · 20 de diciembre de 2026

## 1. Resumen ejecutivo

- **Replicación top-down.** El problema es estimar exposiciones negociables a partir de una sola serie del gestor. Ridge, con cinco a diez factores líquidos y ventanas de 60 a 120 sesiones, es el punto de partida experimental. OLS es el control. Kalman y el híbrido solo pasan a la fase operativa si reducen error de seguimiento fuera de muestra después de costes, retardos y redondeo.
- **Mulvaney.** El DDQ de 2013 y el memorando de 2014 permiten reconstruir el proceso económico: ruptura de canal dinámico, tramos añadidos al avanzar el precio en unidades de volatilidad, salidas parciales, stops recalculados y selección de mercados por liquidez y covarianza. El estimador probabilístico, los niveles exactos, el algoritmo de asignación y el overlay de opciones siguen siendo propietarios. [DDQ, pp. 14–17](https://www.mulvaneycapital.com/cmsfiles/file/commentaries2013/MCM%20DDQ%20February%202013.pdf#page=14) · [Memorando, pp. 13–14](https://www.mulvaneycapital.com/cmsfiles/Mulvaney%20Global%20Markets%20Fund%20Ltd%20Information%20Memorandum%20July%202014%281%29.pdf#page=13)
- **Evidencia empírica propia.** Se reconstruyen las series oficiales mensuales de Mulvaney USD (marzo de 2002–enero de 2022) y DBMF (junio de 2019–septiembre de 2026). Los 32 meses comunes permiten comparar los vehículos reales. Se reconcilian los agregados publicados de Mulvaney. Se ejecutan controles sintéticos para los dos motores. La comparación histórica de las réplicas requiere un panel de vencimientos, series objetivo con fechas de publicación y márgenes históricos. La serie mensual de Mulvaney permite validar el perfil agregado y no identifica operaciones.
- **Viabilidad en España.** La granularidad del stop es más restrictiva que el margen en el escenario micro estudiado. Los cuatro ejemplos alcanzan una unidad por mercado a €250.000 bajo los supuestos publicados aquí. A ese nivel todavía hay error de redondeo y la cesta de cuatro mercados carece de tipos de interés. La comparación fiscal y operativa va en la [guía DIY](03_Guia_DIY.md).

## 2. Qué paga una estrategia CTA

Un CTA gestiona asesoramiento o programas de derivados en el marco estadounidense. Managed futures es la familia económica de estrategias que usa futuros y forwards en commodities, tipos, FX y renta variable. Incluye tendencia, macro, carry y otras fuentes de retorno. El momentum **time series** opera el signo o intensidad de la propia historia del mercado, \(f_{it}=\operatorname{sign}(\sum_{\ell=1}^{L}r^e_{i,t-\ell})\). El momentum **cross-sectional** ordena activos frente a sus pares y compra ganadores relativos frente a perdedores, incluso si todos subieron o todos cayeron.

Con futuros, una tendencia persistente facilita mantener una exposición con el signo correcto. Una reversión rápida, un mercado lateral o dos giros sucesivos pueden liquidar ambas patas del beneficio. La convexidad estadística de tendencias lentas depende del horizonte, la velocidad de adaptación, la persistencia del shock y la financiación. Se puede evaluar con \(r^{CTA}=\alpha+\beta r^E+\gamma(r^E)^2+\varepsilon\) sobre meses o trimestres y comparar \(\gamma\) con un bootstrap por bloques. Preespecificar crisis y medir además drawdown, tiempo de reacción y contribución por mercado. Fung y Hsieh usan lookback straddles como factores que aproximan perfiles, mientras que los stops, gaps y trayectorias reales generan una exposición dependiente del camino. [Fung y Hsieh, 2001](https://doi.org/10.1093/rfs/14.2.313) · [Moskowitz, Ooi y Pedersen, 2012](https://doi.org/10.1016/j.jfineco.2011.11.003)

## 3. Replicar retornos y estimar posiciones

Top-down ajusta betas que explican la serie observada. Bottom-up especifica señales, compras, ventas y gestión del riesgo desde precios. Un híbrido combina ambas. Alternative beta es el componente sistemático, replicable con reglas o factores, del rendimiento que antes podía imputarse al gestor. Replicar holdings requiere posiciones fechadas o supuestos adicionales. En una cesta de \(p\) factores, cada día se observa un escalar, por lo que un vector libre diario de dimensión \(p>1\) tiene infinitas soluciones. Incluso con constantes locales, una matriz casi singular produce betas inestables ante pequeños cambios. Forward rates, duration, FX, basis y settlement desalineado pueden cambiar la lectura económica de los coeficientes. [Hasanhodzic y Lo, 2007](https://www.mit.edu/~alo/Papers/replicate.html)

## 4. Literatura y objetivos observables

| Investigación | Diseño y resultado que aporta | Límite para esta tarea |
|---|---|---|
| Moskowitz, Ooi y Pedersen (2012) | Tendencias del propio mercado en 58 futuros/forwards, persistencia aproximada de doce meses. | Señal de referencia, no identifica el canal de un gestor. [Artículo](https://www.aqr.com/insights/research/journal-article/time-series-momentum) |
| Hurst, Ooi y Pedersen (2013, 2017) | Relación entre fondos y TSMOM, y extensión con datos históricos hasta 1880. | Proxies, costes y mercados históricos no equivalen a ejecución moderna. [Demystifying](https://www.aqr.com/Insights/Research/Journal-Article/Demystifying-Managed-Futures) · [Century](https://www.aqr.com/insights/research/journal-article/a-century-of-evidence-on-trend-following-investing) |
| Fung y Hsieh (2001) | Factores no lineales tipo lookback straddle. | El payoff ideal con extremos retrospectivos es una referencia econométrica. [Artículo](https://doi.org/10.1093/rfs/14.2.313) |
| Hasanhodzic y Lo (2007) | Réplicas lineales con activos líquidos para estilos hedge fund. | Un factor explica el rendimiento sin revelar necesariamente posiciones. [Artículo](https://www.mit.edu/~alo/Papers/replicate.html) |
| Kim, Tse y Wald (2016) | Separan señal direccional y escalado por volatilidad. | Incluir baselines con el mismo presupuesto de riesgo y sin escalado. [Artículo](https://doi.org/10.1016/j.finmar.2016.05.003) |
| ReSolve/Newfound, *Peering Around Corners* | Declaran >0,85 de correlación en su enfoque combinado. | Investigación del gestor con interés comercial. La descarga de datos requiere formulario. [Estudio](https://investresolve.com/lp/peering-around-corners-how-to-replicate-trend-following-managed-futures/) · [Formulario](https://investresolve.com/lp/managed-futures-trend-replication-data/) |
| Bailey et al. y Bailey–López de Prado | PBO sobre estrategias ensayadas y Deflated Sharpe Ratio para el ganador; ambos incorporan selección. | Bloques dependientes y modelos correlacionados obligan a estimar el número efectivo de pruebas. [PBO](https://papers.ssrn.com/sol3/papers.cfm?abstract_id=2326253) · [DSR](https://papers.ssrn.com/sol3/papers.cfm?abstract_id=2460551) |
| Carver, Clenow, Kaufman, Covel, Chan | Diseño de futuros diversificados, escalado por riesgo, canales y microestructura. | Sirven para generar controles y reglas implementables. [pysystemtrade](https://github.com/pst-group/pysystemtrade) |

## 5. Concretum Research

| Investigación | Qué se pudo comprobar | Experimento que falta |
|---|---|---|
| *Replicate Me If You Can*, 18 dic. 2026 | Cesta equiponderada de cuatro fondos estadounidenses de tendencia con comisiones fijas. Publica ventana histórica 2014–2026, 40 futuros, correlación diaria 0,80, TE anual 5,7% y CAGR simulado 5,6% neto de costes. La variante de diez futuros frente a DBMF con 85 pb añadidos al año muestra 0,86 mensual. En su cesta de referencia, el TE decrece entre 4 y 20 mercados y se aplana después de 28–32. Los resultados pertenecen a distintas especificaciones. [Texto accesible](https://concretumgroup.substack.com/p/replicate-me-if-you-can) | Reconstruir cada cesta con constituyentes cotizados en la fecha, registrar pesos y roll, comparar bruto/neto y congelar un holdout. La parte de pago contiene detalles no verificados. |
| *You Can Trade (Almost) Like Mulvaney* | El resumen documenta búsqueda sobre miles de CTAs sintéticos. No publica la ficha completa del ajuste. [Resumen](https://concretumgroup.com/you-can-trade-almost-like-mulvaney/) | Necesarios especificación final, universo exacto, datos, número de pruebas y splits. La estimación citada de rentabilidad a largo plazo abarca un periodo distinto a la muestra oficial descargada. |
| *Insights Into Mulvaney’s Trend Trading Rules* | Vista previa sobre inferencia a nivel de operación. La sección de resultados requiere suscripción de pago. [Vista previa](https://concretumgroup.substack.com/p/the-anatomy-of-a-successful-trend) | Replicar MAE/MFE con el motor, distinguir salidas de campañas completas y verificar con operaciones reales si se obtienen. |
| *How Is Mulvaney Positioned Today?* | Declara 39 futuros y posiciones por tramos de su réplica a 24 jul. 2026, con parámetros congelados. La tabla exige suscripción gratuita. [Vista previa](https://concretumgroup.substack.com/p/mulvaney-update) | Comparar el recorrido posterior con una serie contemporánea de la misma clase. Las exposiciones publicadas corresponden al modelo de Concretum. |

La afirmación divulgativa de que el programa histórico nunca cambió queda matizada por el DDQ: registra cambios en asignación en 2000 y refinamiento de stops en 2002. La afirmación de estabilidad posterior debe fecharse al documento. [DDQ, p. 16](https://www.mulvaneycapital.com/cmsfiles/file/commentaries2013/MCM%20DDQ%20February%202013.pdf#page=16)

## 6. DBMF

DBMF aplica replicación top-down. El prospecto de 2021 documenta un universo de derivados líquidos en bolsas estadounidenses en cuatro grupos y una ventana retrospectiva de 60 días, con largos y cortos. El prospecto histórico menciona objetivo 8–10% anual y límites de nocional en futuros especialmente volátiles. El objetivo comercial actual es aproximar el rendimiento antes de comisiones de un conjunto representativo de CTAs; el SG CTA sirve como comparador. El ajuste por 85 pb revierte aproximadamente gastos declarados del ETF, mientras que revertir las comisiones de incentivo de los CTA requiere NAV por gestor, high-water mark, fechas y comisiones contractuales. La ficha fechada el 30 de septiembre de 2026 documenta rebalanceo semanal, inicio el 7 de mayo de 2019 y un gasto bruto anual del 0,85%. La frecuencia de publicación de holdings y la frecuencia de reajuste del motor son observables distintos. No se verificaron regularización, parámetros de colinealidad, restricciones exactas ni un historial diario completo de holdings. [Prospecto SEC 2021](https://www.sec.gov/Archives/edgar/data/1020425/000119312521277410/d200942d497k.htm) · [Emisor](https://www.imgp.com/dbmf-etf/) · [Ficha 30 sep. 2026](https://www.imgp.com/uploads/factsheets/DBMF_FACTSHEETS_EN.pdf)

La ficha del emisor compara DBMF con SG CTA neto a 30 de septiembre de 2026. CAGR desde inicio de 9,79% frente a 6,04%; volatilidad de cinco años de 12,33% frente a 9,94%. El emisor publica, usando retornos mensuales de cinco años, correlación 0,85, TE 6,61% anual y beta 1,05. En su snapshot de posiciones al cierre del trimestre se reconstruye un nocional absoluto de futuros de 378,8% del NAV, con −205,4% de nocional facial en tipos y 75,5% en letras del Tesoro. El riesgo de tipos depende del DV01 y de la distribución por duración. [Ficha y posiciones](https://www.imgp.com/uploads/factsheets/DBMF_FACTSHEETS_EN.pdf) · [Exposiciones extraídas](data/dbmf_holdings_2026_09_30.csv)

Para contrastar con una muestra longitudinal, tomar SG CTA neto, DBMF NAV total return y DBMF con gasto devengado revertido como tres y distintos. Descargar holdings oficiales por fecha, normalizar cada futuro por cantidad × multiplicador × precio × FX/NAV, agregar por subyacente y duración, tratar opciones/forwards con deltas comparables y cotejar fechas efectivas. Medir cobertura del universo, signo, error de peso y cambios de exposición separados de correlación de retornos. Los N-PORT de la SEC aportan observaciones espaciadas. Las series ajustadas por dividendos a precio de mercado son proxies, con error por prima/descuento.

## 7. RSST y RSBT

El emisor comunica un diseño 100/100: renta variable grande de EE. UU. más tendencia en RSST, y bonos agregados estadounidenses más tendencia en RSBT. El informe del cuarto trimestre de 2025 detalla mezcla 30% top-down y 70% bottom-up. El top-down utiliza versiones de 9 y 27 futuros dentro del universo de 27. El comparador relevante del componente es SG Trend en exceso de efectivo. Los ETF ajustan exposiciones y pueden combinar activos físicos, ETF y futuros; en RSBT la escalera de Treasuries introduce diferencias de duración, convexidad y spread frente a un índice agregado. [RSST](https://www.returnstackedetfs.com/rsst-return-stacked-us-stocks-managed-futures/) · [RSBT](https://www.returnstackedetfs.com/rsbt-return-stacked-bonds-managed-futures/) · [Informe del emisor](https://www.returnstackedetfs.com/wp-content/uploads/pdf/Return-Stacked-Q4-2025-Commentary.pdf#page=6)

Para cada día y en una sola divisa, una aproximación contable es \(R^{NAV}=aR^{core,total}+bR^{CTA,excess}+(1-a)r^{cash}-F-C+\delta\). Con la exposición base efectiva \(a\), escala CTA \(b\), gastos \(F\), costes netos de financiación y negociación \(C\), y residual \(\delta\) por bases y sincronización. Reconstruir con holdings, rendimientos del colateral y coste de la financiación implícita de futuros. El proxy más simple de RSST es \(R^{NAV}-R^{SP500,TR}\); el de RSBT usa bonos comparables al mandato y al DV01. Ambos arrastran \(\delta,F,C\). Añadir gastos explícitos solo cuando se busca estimar la manga bruta, y dejar una banda de error por exposición, duración y base. Para un stack DIY, pagar una vez el coste del efectivo y usar la rentabilidad en exceso para la segunda manga evita contar cupones o intereses dos veces.

## 8. Manual matemático

Sea \(r^e_i\) un retorno de futuros en exceso y \(y_t=(1+R^{CTA}_t)/(1+r^{cash}_t)-1\). Con datos cerrados a una hora común, el modelo operativo es \(y_t=\alpha+\mathbf{x}_t^\top\beta_{t-1}+\epsilon_t\). El subíndice de \(\beta\) designa la última posición ejecutada antes del intervalo. \(\alpha\) sirve como diagnóstico de omisiones. Con \(n\) observaciones y \(p\) factores, \(X\) es \(n\times p\), \(w_j\) es peso temporal y \(z_{ji}=(x_{ji}-\bar x_i)/s_i\). Se centra también \(y\). La solución en escala de exposición es \(\beta_i=b_i/s_i\).

| Modelo | Especificación | Riesgo y coste |
|---|---|---|
| OLS / rolling OLS | \(\min_b \lVert y-Xb\rVert^2\); QR/SVD \(O(np^2)\) con \(n\ge p\). Rolling: conservar últimas \(L\) observaciones disponibles. | Requiere rango completo para identificación. Usar SVD y monitorizar valores singulares. |
| WLS / EWLS | \(\sum_j w_j(y_j-z_j^\top b)^2\); \(w_j\propto2^{-(a_j/h)}\), antigüedad \(a_j\) y semivida \(h\). | Da prioridad a cambios; tamaño efectivo \(1/\sum w_j^2\) normalizados. |
| Ridge | \(\frac12\sum w_j e_j^2+\frac{\lambda}{2}\lVert b\rVert_2^2\). Solución \((Z^\top WZ+\lambda I)^{-1}Z^\top Wy\). | Estabiliza colinealidad y admite \(p\ge n\). Diluye entre factores similares. |
| Lasso / Elastic Net | \(\frac12\sum w_j e_j^2+\lambda[\eta\lVert b\rVert_1+(1-\eta)\lVert b\rVert^2/2]\); \(\eta=1\) para Lasso. | Selección inestable entre activos sustitutos. Descenso por coordenadas, monitorizar convergencia. |
| Robusta | Minimizar \(\sum_j w_j\rho_c(e_j)\), Huber cuadrática hasta \(c\) y lineal a partir de \(c\). | Un salto puede ser una actualización real de exposición. Comparar residuos de cola frente a Ridge. |
| Restringida | Añadir \(\lambda_T\lVert b-b_{prev}\rVert_1\) y restricciones de nocional bruto, sector y turnover, en unidades negociables. | QP/convexa con solver, salvo contratos enteros y reglas de margen por tramos. El código aplica límites y suavizado tras el ajuste. |
| Bayesiana | \(y\mid b\sim N(Xb,R)\), \(b\sim N(m_0,P_0)\), \(P_n=(P_0^{-1}+X^\top R^{-1}X)^{-1}\), \(m_n=P_n(P_0^{-1}m_0+X^\top R^{-1}y)\). | Intervalos dependen del prior y errores. Estimar bandas por bloques para verificar calibración. |
| Kalman / DLM | \(\theta_t=\theta_{t-1}+u_t,\ u_t\sim N(0,Q)\), \(y_t=z_t^\top\theta_t+e_t,\ e_t\sim N(0,R)\). \(K=P^-z/(z^\top P^-z+R)\), \(\theta=\theta^-+K(y-z^\top\theta^-)\). | Actualización común \(O(p^2)\), filtrado causal. \(Q/R\) gobierna giro y ruido. Ignorar novedades no publicadas y evitar suavizado retrospectivo. |
| RLS | \(K=P_{t-1}x/(\lambda_f+x^\top P_{t-1}x)\), \(P_t=(P_{t-1}-Kx^\top P_{t-1})/\lambda_f\). | EWLS recursivo con olvido \(\lambda_f\), sensible a colinealidad sin prior. |
| PCA / PLS | PCA diagonaliza \(Z^\top Z\), estima \(y\sim ZV_k\) y remapea a mercado. PLS maximiza covarianza factor–respuesta iterativamente. | PCA puede eliminar la dirección relevante de baja varianza. PLS usa \(y\) y requiere validar \(k\) dentro de cada fold. |
| Factores dinámicos / HMM | \(x_t=\Lambda F_t+u_t,\ F_t=AF_{t-1}+v_t\); HMM con \(P(s_t\mid s_{t-1})\) y \(\beta_{s_t}\). | Validar rotación, etiquetas, supervivencia de regímenes y usar probabilidades filtradas. |
| Bosques / boosting / redes | Estimar \(y_t=f(x_t,z_{t-1})+\epsilon_t\) con árboles, residual boosting o MLP. Para negociar, estimar \(\beta_{t-1}=g(z_{t-1})\) y restringir \(f=x_t^\top\beta_{t-1}\). | Una predicción no lineal contemporánea sobre \(x_t\) carece de cartera causal equivalente. Penalizar ensayos y usar validación anidada. |

Las bandas cubren incertidumbre de coeficiente y error residual por separado. Estimar incertidumbre de betas reentrenando bloques con longitud 10/20/60 sesiones y verificar estabilidad de signos. La matriz de covarianza de los futuros \(\Sigma\) gobierna riesgo de la réplica: \(\sigma_A=\sqrt{252\beta^\top\Sigma\beta}\). Multiplicar por \(\sigma^\star/\sigma_A\) cambia el objetivo de tracking, por lo que se mide también la versión sin rescalado. Una solución entera para pesos \(u(q)\) minimiza \((u(q)-\beta)^\top\Sigma (u(q)-\beta)+\lambda_C C(q-q_{prev})\), sujeta a margen, nocional y concentración. El código entrega redondeo hacia cero y permite medir su coste; el problema entero es el control avanzado.

## 9. Universo de mercados y datos objetivo

| Tamaño | Diseño preespecificado y acumulativo |
|---|---|
| 5 | S&P 500, Treasury 10Y, EUR/USD, oro, WTI. |
| 10 | Añadir Nasdaq-100, Treasury 2Y, JPY/USD, gas natural y maíz. |
| 15 | Añadir Euro Stoxx 50, Bund, GBP/USD, cobre y soja. |
| 20 | Añadir Nikkei, Treasury 5Y y 30Y, plata y trigo. |
| 30 | Añadir Russell, DAX, FTSE, Gilt, AUD, CAD, Brent, gasóleo, azúcar y café. |
| 50 | Añadir JGB, Bobl, Schatz, SOFR, Euribor, MSCI EM, CHF, NZD, USD Index, gasolina, platino, paladio, aceite y harina de soja, cacao, algodón, ganadería y mercados equivalentes con historial verificable. |
| 80 | Completar con mercados regionales, tipos, cruces, commodities y vencimientos económicamente diferenciados. Congelar el catálogo por fecha y evitar contar mini y micro del mismo subyacente como factores independientes. |

Medir \(\Delta TE\) y \(\Delta\sigma\) por bloque a igualdad de muestras, estimar condición de \(X\) y VIF, retirar cada mercado y cada clase y medir caída en crisis. Treasury 5Y/10Y/30Y comparten duración, ES/NQ beta bursátil y Brent/WTI riesgo energía. Mantener el sustituto más líquido hasta que la ventaja residual neta se sostenga. Normalizar tipos por DV01 y FX por moneda del contrato. Los ETF/ETC long-only son proxies de investigación para pequeños balances; posiciones cortas requieren disponibilidad y coste de préstamo o ETFs inversos con reseteo diario. Incluir dividendos, tracking y financiación del instrumento elegido.

## 10. Diseño de replicadores

| Modelo | Implementación en el proyecto | Prueba decisiva |
|---|---|---|
| Básico | OLS rolling, cinco a diez mercados. | Rango completo y estabilidad al dejar fuera un factor. |
| Intermedio | Ridge/Elastic Net, pesos uniformes o exponenciales, límites por mercado/sector y suavizado. | Reducción de TE y turnover neto frente a OLS. |
| Dinámico | Kalman con \(Q,R\) configurables y meses de warm-up. | Adaptación en giros con fechas de publicación reales. |
| Ensemble | Media de Ridge uniforme, Ridge ponderado y Kalman. | Preservar el tracking con menos sensibilidad a semivida y costes. |
| Multifactor | Usar carteras de tendencia negociables como columnas con mapas a futuros, junto a exposiciones lineales. | Aportación de factores rápidos y lentos tras penalizar solapamientos. |
| Híbrido | Media de exposiciones estimadas y señales TSMOM de múltiples horizontes. | Techo de riesgo común y comparación con el rebalanceo de la cesta base. |

Una decisión tomada al cierre \(t\), con valor del índice disponible únicamente a \(t+1\), solo puede usar lo ya publicado a esa hora. El motor de factores rellena objetivos en el siguiente cierre y reconoce el primer intervalo completo posterior. En mercados con distinto horario, definir los timestamps reales por mercado y construir factores con el settlement que se podía ver al decidir. SG anuncia sus índices diarios en T+1 hasta las 14:00 ET y puede revisar estimaciones; el desfase de seguridad depende de la hora concreta del rebalance. [SG](https://cib.societegenerale.com/en/prime-services-indices/)

## 11–19. Historia, reglas y reconstrucción de Mulvaney

El [rulebook](02_Rulebook_Mulvaney.md) documenta cada regla y sus fechas, formula los stops probabilísticos, especifica las fases simuladas y cubre sizing, riesgo de beneficios abiertos, construcción de cartera y variantes. La [matriz de evidencia](matriz_evidencia_mulvaney.csv) permite filtrar hechos institucionales, indicios y parámetros experimentales.

## 20. Backtesting y validación

1. **Universos vintage.** Construir un catálogo por fecha desde 1990 donde existan contratos verificables. El registro Mulvaney clase USD empieza en 2002, SG a partir de la fecha de cada índice y los ETFs en sus respectivas salidas. Referencias de 1990 para tendencia general no amplían la historia real de los fondos. Usar fechas de publicación originales de NAV y composición de índices.
2. **Comparabilidad.** Alinear el periodo común para Pearson/Spearman, \(R^2\), TE \(=\sqrt{252}\operatorname{sd}(r^{rep}-r^{obj})\), IR, MAE, RMSE, beta, alpha, acierto de dirección, correlación downside y coexcedencia P5. Separar métricas brutas, de factor, netas y ajustadas a EUR. Calcular CAGR, vol, Sharpe sobre efectivo, Sortino, Calmar, drawdown y duración, CVaR, Ulcer, asimetría, curtosis, turnover, costes y margen.
3. **Selección.** Preordenar activos según liquidez histórica y sector. Probar ventanas 10/15/20/30/40/60/90/120/180/252, semividas \(0,25L,0,5L,L\), filtros de 1/2×semana/semana/quincena/mes y objetivos 5/8/10/12/15/20%. Comparar rejillas por etapas con una ablación por vez. La CLI automatiza la rejilla principal de ventanas, modelos, tamaños y rebalanceo aproximado por sesiones. Una agenda de dos rebalanceos semanales fijos exige calendario explícito.
4. **Procedimiento.** Entrenar anclado y rolling. Validar en bloques cronológicos, usar purga/embargo acordes al solapamiento si se calibran etiquetas a varios días, y congelar una prueba final. En el test se actualizan coeficientes con información nueva, conservando hiperparámetros. Reportar todos los ensayos y corregir por búsqueda múltiple. Repetir bootstrap circular y por bloques, escenarios Monte Carlo con shocks correlacionados y cambios de correlación, costes ×1/2/3 y retardo ×0/1/2 sesiones. Mantener escenarios extremos en vez de eliminar meses adversos.
5. **Eventos.** Usar P&L de los vencimientos negociados con calendario de roll, margen de la fecha, conversión y tasas. Simular micro/estándar, desvíos de precio, falta de liquidez, límites y variación de margen; correr también un escenario con roll aplazado que aún respete first notice. Reportar 2000–02, 2007–09, deuda europea, 2010–19, 2020, 2022 y 2023+ por separado según cobertura.
6. **Mulvaney.** Reagrupar los retornos de ambos lados al mes. Medir correlación frente a familias rápida/intermedia/lenta, drawdown y sesgo de cola. Hacer selección multiobjetivo con TE, \(|\gamma-\gamma_{ref}|\), error en drawdown/convexidad y penalización por parámetros. Para los estudios de reglas granularizados usar únicamente registros por trade o posiciones originales cuando estén disponibles.

## 21. Resultados y comparativa

La [matriz de estrategias](matriz_comparativa.csv) describe objetivos y diferencias operativas. Las cifras de Concretum y ReSolve son resultados de sus respectivas investigaciones y con comparadores distintos. La [serie propia de Mulvaney](resultados/mulvaney_usd_metrics.csv) describe la clase USD. Se han cotejado 32 meses comunes de DBMF y Mulvaney, junio de 2019 a enero de 2022. La correlación mensual es 0,69, con 35,40 puntos porcentuales de tracking error anualizado y un coeficiente de DBMF frente a Mulvaney de 0,16. La muestra corta y la distinta escala de riesgo limitan las extrapolaciones. El cálculo usa retornos de ambos vehículos, no las dos réplicas. [Cálculo y datos comunes](resultados/dbmf_mulvaney_common_metrics.csv) · [Ficha DBMF](https://www.imgp.com/uploads/factsheets/DBMF_FACTSHEETS_EN.pdf) · [Ficha Mulvaney](https://www.mulvaneycapital.com/cmsfiles/01%20Mulvaney%20Monthly%20Fact%20Sheet%20-%20January%202022.pdf) Las métricas de los dos backtests de demostración provienen de datos sintéticos generados con semilla fija. No existe una comparación histórica propia entre modelos y fondos con un mismo periodo, universo y coste.

## 22–25. Datos, brokers, capital y operación en España

La [guía DIY](03_Guia_DIY.md) contiene el esquema de datos, la comparación de proveedores y brokers, cálculos reproducibles para siete patrimonios y el procedimiento de operación en papel. El margen histórico permitido y la operativa minorista de futuros en España son variables de entrada que deben verificarse con el intermediario.

## 26–27. Código Python y reproducibilidad

[README.md](README.md) documenta contratos de datos, ejecución, pruebas, conversión a contratos enteros, backtest por eventos y limitaciones. El motor top-down calcula P&L a nivel de factores y exporta una foto de contratos objetivo. El motor Mulvaney registra fills, campañas cerradas, riesgo de stops, P&L neto, roll y posiciones simuladas.

## 28. Combinar las dos estrategias

Para \(w\in\{0.25,0.50,0.75\}\), estimar \(R_P=wR_A+(1-w)R_B\) con exposiciones al inicio de periodo. La varianza es \(w^2\sigma_A^2+(1-w)^2\sigma_B^2+2w(1-w)\rho\sigma_A\sigma_B\). Para dos mangas y covarianza estable, equal risk contribution sin restricciones da \(w_A=\sigma_B/(\sigma_A+\sigma_B)\). Igualar también volatilidad de cartera antes de comparar. Medir correlación 63/252 sesiones y 12/36 meses, beta frente al mismo índice, riesgo residual y solapamiento de posiciones mediante el coseno \(\beta_A^\top\Sigma\beta_B/(\sigma_A\sigma_B)\). Hacer las mediciones en EUR cubierto y sin cubrir.

Para comparar inserciones en 60/40, MSCI World y S&P 500, fijar un benchmark invertible de retorno total. En sustitución usar \((1-a)R_{base}+aR_{CTA}\). En stacking usar \(R_{base}+a(R_{CTA}-r_{cash})-C_{fin/ex}\), añadiendo un ledger de colateral y margen conjunto. Aumentar spreads y correlación en crisis simultánea de bonos y bolsa. Si no existen series históricas comunes de ambas mangas, queda como ensayo preespecificado.

## 29–31. Límites, conclusiones y referencias

Se puede reconstruir el orden de decisiones y muchas propiedades cualitativas de Mulvaney con fuentes primarias fechadas. Los datos mensuales pueden refutar familias de reglas que produzcan un perfil incompatible, pero varias configuraciones comparten el mismo perfil. Las pruebas discriminantes son holdings por fecha, historiales de tramos y stops, net/gross por clase y las contribuciones de opciones. En top-down, holdings diarios y revisiones del objetivo separan errores de modelo, de precios, de publicación y de ejecución. La reducida cesta de microfuturos limita lo que puede hacerse con carteras pequeñas. Las referencias enlazadas al final de cada sección y los CSV derivados permiten auditar las afirmaciones y regenerar las cifras.

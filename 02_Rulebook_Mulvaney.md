# Mulvaney Trading Rulebook

Reconstrucción fechada del Global Diversified Program. Consultar también la [matriz de evidencia](matriz_evidencia_mulvaney.csv).

## 11. Origen, cartera y alcance

El DDQ remonta el desarrollo a 1995, la simulación del núcleo a 1998 y el inicio de la cuenta gestionada a mayo de 1999. El memorando describe una arquitectura con señal temporal, asignación de activos, gearing dinámico y opciones defensivas. El fondo USD que comienza en marzo de 2002 es una implementación posterior. La ficha de enero de 2022 informa comisiones históricas de 2% de gestión y 20% de incentivo con high-water mark, y distingue dos clases. [DDQ](https://www.mulvaneycapital.com/cmsfiles/file/commentaries2013/MCM%20DDQ%20February%202013.pdf) · [Memorando](https://www.mulvaneycapital.com/cmsfiles/Mulvaney%20Global%20Markets%20Fund%20Ltd%20Information%20Memorandum%20July%202014%281%29.pdf#page=13) · [Ficha de enero 2022](https://www.mulvaneycapital.com/cmsfiles/01%20Mulvaney%20Monthly%20Fact%20Sheet%20-%20January%202022.pdf)

La gestora describe un universo de futuros globales en índices, tipos, FX, energía, granos, softs, ganado y metales, con atención a mercados pequeños y a liquidez. El memorando de 2014 describe un filtro adicional de opciones cotizadas en paralelo en el proceso de selección. La lista vigente de vencimientos, mercados y pesos queda pendiente. Concretum declara 39 futuros en su propia réplica; usarlos como universo candidato después de obtener el listado con su fecha. [Ficha, atribución por clase de activo](https://www.mulvaneycapital.com/cmsfiles/01%20Mulvaney%20Monthly%20Fact%20Sheet%20-%20January%202022.pdf) · [Concretum, julio 2026](https://concretumgroup.substack.com/p/mulvaney-update)

## 12–13. Entrada

**A.** La documentación histórica confirma canal dinámico en horizonte largo, largos, cortos y neutral, subsistemas con distintos parámetros temporales, los mismos parámetros de cada subsistema en todos los mercados, señal al cierre y ejecución durante la sesión siguiente. También describe filtros adicionales no divulgados. La media histórica de permanencia cercana a seis meses es una consecuencia de las reglas y de la muestra. Estimar ventana de entrada a partir de esa media no está identificado. [DDQ, pp. 14–17](https://www.mulvaneycapital.com/cmsfiles/file/commentaries2013/MCM%20DDQ%20February%202013.pdf#page=14)

**D.** Sea \(P_t\) el settlement de una serie ajustada hacia delante, causal. Para ventana \(L\), \(U_t=\max_{t-L\le j<t}P_j\) y \(D_t=\min_{t-L\le j<t}P_j\). Entrar largo si \(P_t>U_t\), corto si \(P_t<D_t\), y neutral en otro caso. La ejecución candidata ocurre a \(O_{t+1}\) con slippage. Comparar:
- Donchian sobre cierres contra extremos intradía previos. La generación de señal permanece al cierre.
- Canal desplazado por \(k\sigma\), confirmación de dos cierres y filtro de pendiente EMA de 100/250 días.
- Entrada multihorizonte con ratings sumados, versus un solo canal largo. Los horizontes a ensayar son 20/40/60/80/100/120/150/200/250/300/400/500/750 sesiones.
- Reentrada con nueva ruptura, reset del canal después de stop y espera de \(M\) sesiones. En el prototipo se exige que vuelva a cumplirse la condición de ruptura cuando no quedan tramos. La espera es una hipótesis separada.

## 14–15. Salidas y calibración de stops

**A.** El DDQ de 2013 registra stops amplios, recalculables al añadir tramos, liquidaciones fraccionadas tras señales adversas y cambios de distancia asociados a volatilidad. El memorando de 2014 señala recálculo diario y dependencia tanto de volatilidad como de estructura técnica. El DDQ señala un método probabilístico de volatilidad adelantada y califica la fórmula de stops ajustados por probabilidad como propietaria. La fuente describe salida ante movimiento adverso significativo y el uso de stops como alternativa a objetivos fijos de beneficio. [DDQ](https://www.mulvaneycapital.com/cmsfiles/file/commentaries2013/MCM%20DDQ%20February%202013.pdf#page=14) · [Memorando](https://www.mulvaneycapital.com/cmsfiles/Mulvaney%20Global%20Markets%20Fund%20Ltd%20Information%20Memorandum%20July%202014%281%29.pdf#page=13)

**D.** Estimar \(TR_t=\max(H_t-L_t,|H_t-P_{t-1}|,|L_t-P_{t-1}|)\) y \(\mathrm{ATR}\) con recursión Wilder de \(m\) días. Inicial largo \(S=P-k_i\,ATR\); trailing candidato \(S_{t+1}=\max(S_t,M_t-k_t\,ATR_t)\), con \(M_t\) máximo favorable tras señal confirmada. Para cortos invertir signos. Si cierre cruza el stop conocido \(S_t\), simular ejecución al siguiente open. El prototipo reancla el stop tras una salida parcial y usa un canal de salida como segunda condición. Un stop intradía con gap exige órdenes resting, ticks o hipótesis explícita de orden de eventos con OHLC. Una señal al cierre seguida de ejecución de sesión puede sufrir una pérdida mayor que la distancia teórica.

**D.** Para un cambio de precio aritmético \(X_s=\mu s+\sigma W_s\) y barrera adversa a distancia \(d>0\), la probabilidad de tocarla en \(H\) sesiones es
\[
p_H(d)=\Phi\!\left(\frac{-d-\mu H}{\sigma\sqrt H}\right)+
\exp\!\left(-\frac{2\mu d}{\sigma^2}\right)
\Phi\!\left(\frac{-d+\mu H}{\sigma\sqrt H}\right).
\]
Con \(\mu=0\), elegir \(d=\sigma\sqrt{H}\Phi^{-1}(1-p/2)\). Para \(H=20\) y \(p=15\%\), la distancia es aproximadamente \(6,44\sigma\) en unidades de cambio diario. Es una primera llegada continua, mientras que los stops del simulador se comprueban al cierre. Una calibración más fiel a esa ejecución toma el cuantil \(1-p\) del máximo desplazamiento adverso en los siguientes \(H\) cierres sobre caminos históricos disponibles al calibrar. Comparar bootstrap por bloques, residuales t con volatilidad dinámica, saltos y drift conservador. La barrera de primera llegada de la gestora no se ha identificado.

**MAE/MFE.** Para una campaña, definir \(MAE=\min_s\mathrm{PnL}_{s}\) y \(MFE=\max_s\mathrm{PnL}_s\) con tramos, roll, coste, FX y base homogénea. Publicar métricas por tramo y por campaña con censura explícita de operaciones abiertas. En el motor ambas excursiones se toman en marcas de cierre y el valor final del fill de salida; OHLC intradía no reconstruye el orden de extremos cuando hay varias órdenes en una barra. Con rentabilidades de fondo mensuales solamente puede medirse la distribución de meses.

## 16. Fases operativas simuladas

| Fase experimental | Transición observable | Exposición / riesgo en la variante |
|---|---|---|
| 1. Ruptura | Cierre rompe el canal anterior y pasa datos, margen y coste. | Un tramo inicial, tamaño por distancia al stop y capital. |
| 2. Validación | Cierre favorable o disparo del primer stop. | Mantener el tramo con stop ancho. Si falla, cerrar en próxima sesión. |
| 3. Consolidación | Avance de \(k_a ATR\) desde último tramo. | Añadir si mejoró el precio, orden de salida vigente, riesgo conjunto debajo del techo. |
| 4. Expansión | Nuevas distancias favorables y covarianza admisible. | Añadir hasta \(J\); ratcheting entre reducciones. Registrar patrimonio inicial expuesto y beneficio devuelto. |
| 5. Tendencia excepcional | Fin de escalado, rating alto y beneficio acumulado. | Mantener exposición si no se activa la salida. Contrastar un stop por cuantiles condicionado a etapa y una variante de cobertura con opciones. |
| 6. Reversión | Cruce de barrera conocida, canal de salida u otra señal opuesta. | Reducir último tramo en stop parcial; sin posición, esperar nueva ruptura. |

El memorando confirma que el sistema es multifase y sus ratings van de −100 a +100, sin publicar el número de fases anterior ni la tabla de transición. El prototipo usa un solo subsistema por ejecución y estas fases son etiquetas del modelo de investigación. Para imitar ratings, ejecutar \(J\) subsistemas con canales diferentes, calcular \(100\sum_j a_j s_{ij,t}\), con \(a_j\ge0,\ \sum a_j=1\), y traducir en el tamaño máximo compatible con riesgo y stops. [Memorando](https://www.mulvaneycapital.com/cmsfiles/Mulvaney%20Global%20Markets%20Fund%20Ltd%20Information%20Memorandum%20July%202014%281%29.pdf#page=13)

## 17. Dimensionamiento y beneficio latente

El DDQ histórico indica compromiso inicial de 0,50% del patrimonio de cuenta o menos, tamaño por volatilidad y patrimonio agregado, aumentos por desplazamiento favorable medido en volatilidad y máximos por operación. La documentación no da la fórmula del denominador ni un nivel fijo de volatilidad objetivo. El memorando confirma una actitud más flexible al arriesgar beneficios latentes y menciona opciones para protegerlos. La caja de variación de futuros puede liquidarse diariamente aunque el beneficio económico de la campaña siga abierto. [DDQ, pp. 15–17](https://www.mulvaneycapital.com/cmsfiles/file/commentaries2013/MCM%20DDQ%20February%202013.pdf#page=15) · [Memorando, p. 13](https://www.mulvaneycapital.com/cmsfiles/Mulvaney%20Global%20Markets%20Fund%20Ltd%20Information%20Memorandum%20July%202014%281%29.pdf#page=13)

Para lado \(s=\pm1\), patrimonio \(E\), distancia \(d\), multiplicador \(m\) y EUR por unidad de moneda \(f\), usar \(q_0=\lfloor b_0E/(dmf)\rfloor\) en la variante de riesgo a stop. La alternativa de volatilidad sustituye \(d\) por un shock \(\sigma\sqrt{H}\) y debe publicar también el riesgo de stop efectivo. Con media de entrada \(\bar P\), patrimonio marcado \(P\), cantidad \(q\) y stop \(S\):
\[
U=sqm f(P-\bar P),\qquad C=sqm f(S-\bar P),\qquad
R_{\mathrm{ini}}=(-C)_+,\qquad
R_{\mathrm{abierto}}=\bigl(U-\max(0,C)\bigr)_+.
\]
El descenso desde el mark al stop es \(\max(0,U-C)\). \(C\) es el P&L teórico sobre la entrada al stop y excluye gaps, comisiones futuras y coberturas. Usar stops por lote cuando los hay, sumar P&L/costes realizados de cierres parciales si se quiere medir el riesgo de campaña completa. Para \(q=3,s=+1,\bar P=100,P=125,S=108,mf=10\) se tienen \(U=750,C=240,R_{\mathrm{ini}}=0,R_{\mathrm{abierto}}=510\) euros. Si \(S=95\), \(C=-150\), existe riesgo inicial €150 y €750 de beneficio por devolver; caída mark-to-stop €900.

En la hipótesis de ampliación, limitar \(R_{\mathrm{ini}}\) conjunto tras añadir, financiar parte del nuevo tramo con \(\kappa \max(U,0)\), y separar el límite de pérdida a stop del techo bruto de margen. El prototipo aplica \(\kappa=0,5\) como parámetro experimental, también controla volatilidad, nocional y concentración antes de sumar nuevas unidades. Probar \(\kappa=0,0,25,0,5,0,75,1\) y comparar capturas de cola netas. Un stop sin capital inicial expuesto puede conservar un riesgo de gap y de devolución de beneficios importante.

## 18. Construcción de cartera

El memorando documenta un algoritmo propietario que forma una matriz de covarianza tras filtrar instrumentos y resuelve una optimización análoga a retorno esperado/riesgo. Una versión auditable toma \(\Sigma_s=(1-\delta)\widehat\Sigma+\delta\operatorname{diag}\widehat\Sigma\), fija signo vía ratings, y resuelve riesgo equiponderado o \(\max_{w}\ s^\top w-\lambda w^\top\Sigma_sw-\tau\lVert w-w_{prev}\rVert_1\) con límites de liquidez, margen y clase. Un ensayo adicional combina futuros con opciones compradas, midiendo delta, vega, primas, expiraciones y coste de roll. No trasladar sin ajuste la cifra de apalancamiento AIFMD de 2014 a la volatilidad actual: instrumentos de tipos nominalmente grandes pueden tener poca sensibilidad por punto básico. [Memorando, pp. 13–14](https://www.mulvaneycapital.com/cmsfiles/Mulvaney%20Global%20Markets%20Fund%20Ltd%20Information%20Memorandum%20July%202014%281%29.pdf#page=13)

## 19. Reconstrucción, ablaciones y evidencia empírica

| Variante experimental | Especificación y prueba |
|---|---|
| Minimalist | Canal 200/80, ATR40, un tramo, sin escalado sobre beneficio. Comparar contra Donchian y cruces EMA. |
| Original Philosophy | Misma ventana por mercado, entradas escalonadas, salidas parciales, stop ancho. Es el prototipo ATR configurado. |
| Concretum | Tramos y universo comparable de 39 mercados; la especificación exacta solo se puede ejecutar si se obtienen parámetros y datos del artículo. |
| Probabilistic Stops | Activar stop de barrera, comparar a ATR ajustando simultáneamente tamaño para igual riesgo ex ante. |
| Dynamic Position Sizing | Alterar límites y crédito sobre beneficio, con y sin escalado; medir coste y concentración. |
| Multi-Phase | Alternar salidas parciales, tramos y reanclaje de stop para descomponer su aportación. |
| Full Diversified Futures | Misma hipótesis sobre una cesta líquida de 39–50 mercados, con margen, rolls y semanas reales. |
| Small Account Micros | Cesta micro, redondeo hacia cero y escenarios de capital; medir señales omitidas. |
| Robust Out-of-Sample | Seleccionar región estable por validación anidada, criterios congelados y holdout mensual. |

Ejecutar apertura, nuevos tramos, salidas y rollover sobre contratos fechados. La reconstrucción debe conservar logs de ejecución y contrastar el margen y tamaño por mercado. Para un contraste histórico usar como primer split marzo 2002–diciembre 2009, validación 2010–2015, segunda validación 2016–2018 y holdout 2019–enero 2022. La muestra temprana es corta a frecuencia mensual: comparar resultados con bootstrap por bloques de 3/6/12 meses y evitar seleccionar por sesgo de cola de un puñado de observaciones. Una serie posterior comparable permitiría fijar 2022–2026 como segunda prueba congelada.

### Serie USD auditada

| Métrica | Mar. 2002–ene. 2022 |
|---|---:|
| Observaciones mensuales | 239 |
| CAGR en USD, neto de gastos reportados | 12,41% |
| Volatilidad anualizada desde meses | 34,36% |
| Sharpe con \(r_f=0\) | 0,51 |
| Drawdown máximo a cierre de mes | −45,08% |
| Pico, valle y recuperación de ese episodio | Ago. 2018, feb. 2020, ago. 2021 |
| Mejor / peor mes | +45,49% / −25,79% |
| Meses positivos | 54,39% |
| Asimetría / exceso de curtosis | 0,52 / 1,69 |
| Media del peor 5% de meses | −18,38% |
| CAGR con diez mejores meses puestos a cero | −0,22% |

El rendimiento de 2008 (108,87%), 2012 (−33,72%) y 2019 (−21,28%) muestra la dispersión de regímenes. El fondo perdió 6,99% en febrero de 2020 y ganó 31,16% en marzo. Mantener los diez mejores meses equivale a más del 100% de la suma de log-rendimientos netos porque la suma de los restantes es ligeramente negativa. Este ejercicio es descriptivo y depende de extremos seleccionados retrospectivamente. Para examinar convexidad respecto de acciones o bonos se necesita emparejar benchmarks homogéneos; la asimetría positiva del fondo por sí sola no determina la convexidad condicional. [Ficha oficial](https://www.mulvaneycapital.com/cmsfiles/01%20Mulvaney%20Monthly%20Fact%20Sheet%20-%20January%202022.pdf) · [Serie del proyecto](data/mulvaney_usd_2002_2022.csv) · [Reconciliación anual](resultados/mulvaney_annual_reconciliation.csv)

![Evolución, caída y volatilidad de Mulvaney USD](resultados/mulvaney_usd_history.png)

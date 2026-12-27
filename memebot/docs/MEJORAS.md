# Registro de mejoras del bot

Cada sesión de mejora (domingo y miércoles) anota aquí qué vio en los datos, qué cambió, con qué evidencia y
qué métrica hay que revisar la vez siguiente.

## 2026-11-27 · Revisión manual (informe de las 23:01)

**Datos**
- Cripto (simulado): saldo 9.259 $ (−7,4 % desde 10.000). 59 operaciones cerradas en los últimos días:
  acierto 37 %, media −7,7 % por operación, −740 $. Salidas: candado de beneficio 19, time stop 12, stop loss ~12
  (todas entre −25 % y −30 %: deslizamiento de 1 a 5 puntos sobre el −25 %), trailing 2.
- Cerebro de cripto: 15.227 ejemplos, 283 tokens. Llegó a promocionar un modelo (v1: +11 %/op, 52 ops de prueba,
  LCB +4,9 %), pero los reentrenamientos recientes no confirman ventaja (mejor aspirante LCB −4 %) → defensivo.
  Venta inteligente estudiada: empeora (−9,9 %/op en test) → desactivada, correcto.
- Acciones: 29 abiertas, 17 cerradas (muchas por el reequilibrio del saldo conjunto). «Retroceso» suspendida por
  la realidad (10 alertas, −3,9 %). Momentum: 5 cerradas, −2,3 %; muestra todavía pequeña.
- Cazador: −133 $ en 68 cerradas (acierto 2,9 %). El estudio ya NO ve ventaja (165 lanzamientos; LCB −9 %):
  se corrigió solo. La regla «con ventaja» de días anteriores era casualidad de una muestra pequeña.
- Copia: +341,78 $ en 126 cerradas (acierto 33 %, media +13,6 %), PERO la mejor operación (19,9x sobre 10 $) aporta
  ~+189 $; sin ella la media es ≈ −1,5 %. Es el patrón «posible suerte». Estudio de copia: solo 9 lanzamientos con
  resultado, sin datos fuera de muestra todavía.
- Traders analizados: 66 bots, 8 pocos datos, 2 pierden. Ninguna «habilidad probable» aún.

**Cambios**
- Fallo: con el cerebro en defensivo pero con un campeón antiguo guardado, la cripto apostaba a tamaño completo.
  Ahora, en defensivo, siempre apuestas de exploración (×0,25).
- Fallo: la revisión por minuto de acciones mostraba la liquidez de la cuenta antigua (−3.089 €) en vez de la
  conjunta; ahora calcula la conjunta y también reequilibra si quedara negativa.
- El informe incluye liquidez, saldo conjunto, riesgo abierto y lo comprometido en acciones, para vigilarlo.
- La sesión programada del miércoles 25 analizó pero no pudo subir (403 de GitHub): la tarea se ejecuta ahora en
  la conversación principal, que sí tiene permiso.

**Qué revisar el domingo**
- Que `stocks.committed_eur` ≤ 70 % del saldo conjunto y que la liquidez conjunta no sea negativa.
- Pérdida media de cripto tras el ×0,25 en defensivo (debería caer en $ aunque el % por operación sea parecido).
- Copia: ¿sigue positiva quitando la mejor operación? Si con >200 cerradas la media sin la mejor sigue ≤ 0, no
  merece más atención.
- Stops de cripto: si el deslizamiento medio sobre −25 % sigue > 3 puntos, estudiar stop más ajustado o salida por
  liquidez/volumen antes del stop (con backtest).

## 2026-11-29 · Sesión programada (domingo) · informes del 27 23:01 al 29 08:03

**Evaluación de los cambios del 27**
- Saldo conjunto: liquidez positiva (2.645 $) y acciones comprometidas 5.760 € ≈ 63 % del saldo (límite 70 %).
  ✅ El reequilibrio y el cálculo conjunto funcionan.
- Defensivo ×0,25: importe medio por operación de cripto 75,9 $ (antes ~390 $). ✅ Las 21 operaciones desde el
  viernes perdieron −120 $ en total, frente a −740 $ de los días anteriores.

**Datos**
- Cripto (21 operaciones): stop loss 7 (−171 $; media −31 %, una a −47 %: el deslizamiento sobre el −25 % sigue
  siendo de ~6 puntos), candado de beneficio 7 (+96 $), time stop 7 (−45 $). El candado es la única salida rentable.
- Cerebro: la realidad (−6,4 %/op) frente a lo esperado (+8,7 %) ya llevó la corrección de costes al máximo
  (+8 pts). Todas las estrategias suspenden en datos no vistos → defensivo. Correcto.
- **Fallo grave detectado: los recolectores están parados desde el jueves 26 ~23:00.** Ejemplos del cerebro fijos
  en 15.227 (pools 283→284), lanzamientos 165→166, copia 9 lanzamientos desde el inicio. Sin velas nuevas, el
  cerebro reentrena con los mismos datos y no puede aprender nada. Nada avisaba (el vigilante solo miraba el bot,
  las acciones y el cerebro).
- Copia: +572 $ en 172 cerradas, pero en las 100 últimas la media es +0,1 % y sin la mejor −11 % (sin las 3
  mejores −21 %). Confirmado: suerte de unas pocas operaciones, no habilidad. Cazador: −164 $, acierto 2 %.
- Acciones: fin de semana (sin cambios de precio). 9 de las 17 cerradas son ventas del reequilibrio.

**Cambio**
- El vigilante comprueba cada minuto que llegan velas nuevas a `data/` (máx. 3 h) y `data_launches/` (máx. 6 h);
  si no, avisa por Telegram con el comando para ver el registro, y avisa cuando vuelven. El informe incluye
  `data_health` con la antigüedad de los últimos datos.
- Evidencia: test que reproduce un recolector parado 10 h (alerta una vez, recuperación). La parada se ve en los
  20 últimos informes (muestras constantes desde el 26 23:01).

**Qué revisar el miércoles**
- `data_health.data.age_h` < 3 y `crypto_brain.samples` creciendo. Si el recolector sigue parado, buscar la causa
  (registro del servicio `collector`; probablemente GeckoTerminal limitando la IP) y repartir mejor el cupo.
- Deslizamiento de los stops (~6 pts): con datos nuevos, probar en backtest un stop por cierre de vela de 1 min
  o salir por caída de liquidez/volumen antes de tocar el −25 %.

## 2026-12-02 · Sesión programada (miércoles) · informes del 29 08:03 al 2 05:01

**Evaluación del cambio del domingo (vigilante de datos)**
- ✅ Funcionó: `data_health` mostró el recolector del cerebro parado hasta 122 h; el 2/12 de madrugada volvió
  (edad 0,2 h) y el cerebro pasó de 15.227 a 15.324 ejemplos y de 290 a 300 tokens. El modelo ML candidato mejora
  con los datos nuevos (+4,8 %/op en prueba, 28 ops), aún sin aprobar → defensivo.

**Datos**
- Cripto desde el domingo: 45 operaciones, −339 $. Stop loss 15 (−321 $), time stop 13 (−61 $), candado 17 (+43 $).
  Los stops siguen siendo casi toda la pérdida (deslizamiento de ~6 pts sobre el −25 %).
- Saldo conjunto 8.706 $; liquidez 2.609 $; acciones comprometidas 5.510 € (≈ 69 %). Correcto.
- Acciones: −135 €; en real 0 aciertos en 18 cierres (Retroceso suspendida). Muestra aún pequeña.
- Cazador −248 $ (acierto 3,6 %). Copia: +16.898 $ con mejor operación ×1.686 → **imposible** (ver cambio 2).
- Traders: primer trader con «habilidad probable» (1), 65 bots, 5 pierden.
- **Lanzamientos: solo +7 en 3 días** (166→173). Causa: el recolector de lanzamientos volvía a descargar las velas de
  TODO su índice en cada vuelta (2 peticiones × ~8 s por lanzamiento); con cientos, cada vuelta duraba horas y apenas
  se apuntaban lanzamientos nuevos.

**Cambios**
1. `research/sample_launches.py`: solo se descargan los lanzamientos a los que les falta su ventana de 26 h (los
   completos se marcan `complete` y no se repiten). Evidencia: test con 50 completos + 6 pendientes → 12 peticiones
   en vez de 112. Debería multiplicar los lanzamientos estudiados por día.
2. Fallo (con test): el cazador/copia compraba con el precio de DexScreener cuando Jupiter no tenía precio; ese
   precio a veces es erróneo y al vender con Jupiter fabricaba ×1.686. Ahora solo compran con precio de Jupiter, y
   las cerradas imposibles (> ×50) se anulan y se descuentan del saldo simulado.

**Qué revisar el domingo**
- `hunter.study.launches` debe crecer decenas al día (no 2-3). Copia: saldo sin operaciones anuladas y
  ¿«habilidad probable» se mantiene con más datos?
- `data_health` de ambos recolectores < 3-6 h y `crypto_brain.samples` creciendo.
- Si el modelo ML aprueba (LCB > 0) con los datos nuevos, comprobar su resultado real frente al esperado.
- Stops de cripto: con más datos, backtest de salida anticipada por caída de liquidez/volumen.

## 2026-12-06 · Sesión programada (domingo) · informes del 2/12 05:01 al 5/12 02:00

**Evaluación de los cambios del miércoles**
- ✅ Lanzamientos: de +7 en 3 días a +67 en 2,5 días (173 → 240). El recolector de lanzamientos ya no se atasca.
- ✅ Copia: las operaciones imposibles quedaron anuladas (de +17.292 $ a ~+555 $). Mejor operación ahora ×28,5.

**Datos**
- ⚠️ **Sin informes desde el viernes 5 a las 03:00** (más de 31 h): el PC está apagado o dormido, o el bot parado.
- ⚠️ **El recolector del cerebro se volvió a parar** el 3/12 (45 h sin velas en el último informe). Ejemplos del
  cerebro casi parados (20.163 → 20.308).
- Cripto desde el miércoles: 10 operaciones, −146 $ (4 stops −157 $, 6 candados +11 $). En la realidad acumulada
  (90 ops): −9 %/op frente a +8,7 % esperado; stops a −29,4 % de media.
- Cerebro: defensivo. Aspirantes con muy pocas operaciones de prueba (momentum +22,7 % en 5, dip +29,9 % en 2):
  no son fiables todavía; el umbral mínimo de operaciones los mantiene fuera. Correcto.
- Cazador: −471 $ (acierto 7 %); el estudio con 240 lanzamientos sigue sin ventaja (mediana −53 %).
- Copia: +555 $ en 300 cerradas, pero fuera de muestra solo 2 copias (−24 %). Traders: ninguno con habilidad
  probable ahora (el de la semana pasada no se confirmó).
- Acciones: −67 €; 20 cierres reales sin aciertos (Retroceso suspendida; Ruptura −4,6 %, Momentum −2,3 %).

**Cambio**
- Causa encontrada de las paradas del recolector: solo actualizaba las pools con `last_trade` de menos de 4 h según
  sus propias velas. Tras cualquier hueco de más de 4 h (PC dormido, GeckoTerminal limitando) todas quedaban como
  «inactivas» para siempre y solo entraban pools nunca vistas → días sin datos nuevos. Ahora también actualiza las
  que GeckoTerminal lista en ese momento como activas.
- Evidencia: test `tests/test_collect.py` que reproduce el hueco de 6 h: falla con el código anterior (0 pools
  actualizadas) y pasa con el arreglo (las 2 que siguen activas).

**Qué revisar el miércoles**
- Que vuelvan los informes (encender el PC / pasar al servidor).
- `data_health.data.age_h` < 3 de forma estable y `crypto_brain.samples` creciendo varios cientos al día.
- Con más datos, si algún aspirante del cerebro supera las 25 operaciones de prueba con LCB > 0.

## 2026-12-09 · Sesión programada (miércoles) · informes del 5/12 02:00 al 9/12 00:01

**Datos**
- El bot estuvo apagado del 5/12 02:00 al 8/12 ~17:40 (3,5 días sin informes). Desde que volvió: 0 operaciones de
  cripto (defensivo, pocas señales); saldo conjunto 8.379 $ (cripto 8.654 $, acciones −275 $).
- ⚠️ **El recolector del cerebro sigue sin traer datos aunque ya tiene el arreglo del domingo** (138 h). El de
  lanzamientos sí funciona (edad 0,3 h; 240 → 249). Hipótesis: el recolector se cae en cada ronda antes de escribir
  (p. ej. `universe()` lanza «demasiados reintentos» con GeckoTerminal limitando) y Docker lo reinicia en bucle; sin
  registro no se puede confirmar.
- Copia: −5,7 % de media en las últimas 100, −27,8 % sin la mejor. **Descartada como estrategia** (suerte).
  Cazador −683 $ (acierto 7 %). Estudio sin ventaja con 249 lanzamientos.
- Acciones: −257 € (22 cerradas, 0 aciertos en real; Ruptura −9,8 % en 5). El histórico promete +1,2 a +5,7 % pero
  la realidad no lo confirma todavía; las estrategias se suspenden solas si siguen así.
- Cerebro: campeón ML con solo 6 operaciones de prueba; sigue defensivo (correcto).

**Cambio**
- `research/collect.py`: el recolector ya no se cae si GeckoTerminal falla: cada página de la lista se intenta por
  separado, una lista vacía no impide actualizar las pools que vio activas en las últimas 24 h, y cualquier error
  de ronda queda registrado sin tumbar el proceso.
- Escribe `data/collector_status.json` (última ronda, páginas fallidas, velas escritas, último error) y el informe
  lo incluye en `data_health.data.status`: la próxima sesión verá la causa exacta si vuelve a pararse.
- Evidencia: test con GeckoTerminal caído (todas las listas dan error): antes la ronda lanzaba excepción y no
  escribía nada; ahora actualiza la pool vista hace 1 h y deja el estado.

**Qué revisar el domingo**
- `data_health.data.age_h` < 3 y `data_health.data.status` (errores de lista / último error).
- Si sigue parado con el estado en 0 escritas y errores 429: repartir el cupo de GeckoTerminal (bajar el ritmo del
  cazador/panel o subir el intervalo del recolector) o añadir otra fuente de velas.

## 2026-12-13 · Sesión programada (domingo) · informes del 9/12 al 12/12 20:01

**Evaluación del cambio del miércoles (recolector resistente)**
- ✅ El recolector del cerebro vuelve a traer datos desde el 11/12: edad 0,2 h; ejemplos 20.328 → 23.424 y tokens
  411 → 470. (El PC estuvo apagado del 9/12 17:29 al 11/12 18:24.) Pendiente: `collector_status.json` aún no
  aparece en el informe; revisar si el recolector completa rondas.

**Datos**
- Cripto: 1 operación desde el miércoles (+9,7 $); defensivo. El prefiltro relajado ya deja pasar 8 de 198 (antes 2).
  Realidad acumulada: −8,6 %/op en 92 ops; stops a −29,4 % de media.
- Cerebro: aspirantes aún con pocas operaciones de prueba (momentum +9,1 % en 8; ML −3,1 % en 26) → defensivo.
- Cazador −708 $; copia +366 $ (descartada como estrategia: suerte). Traders: ninguno con habilidad.
- **Acciones: 26 cierres reales y 0 aciertos (−331 €).** Desglose: 9 ventas forzadas del reequilibrio (eligen las
  peores, sesgo a propósito), 2 antiguas, 3 stops, y **12 por «pierde la media de 200/50 días», varias el mismo día
  de la compra** (NEOG 0 días, P y NTAP 0,2 días, CENT 0,5).

**Cambio**
- Fallo de coherencia con el histórico: `stocks_brain.simulate` aplica la tendencia rota con el CIERRE diario y desde
  el día siguiente a la entrada; en directo se aplicaba con el precio de cada momento (también pre-market). Como
  «Retroceso» compra justo encima de la media de 200, cualquier bajada intradía lo vendía en horas.
- Ahora `analyze` guarda la última vela diaria terminada y `exit_reason` aplica la tendencia rota solo con su cierre
  y solo si es de un día posterior a la compra. Stop y objetivo siguen al momento (como en el histórico, por mínimos
  y máximos del día).
- Evidencia: 12 de 26 cierres reales por esta regla, varios en < 1 día; test que reproduce una bajada intradía bajo
  la media el día de compra y al día siguiente (no vende) y un cierre diario por debajo (vende).

**Qué revisar el miércoles**
- Duración media de las operaciones de acciones (debería acercarse a la del histórico, días o semanas) y que dejen
  de cerrarse por tendencia el mismo día.
- Acierto real de acciones frente al del histórico (~40 %) con las nuevas operaciones.
- Que `data_health.data.status` aparezca (rondas completas del recolector).

## 2026-12-16 · Sesión programada (miércoles) · informes del 12/12 21:00 al 15/12 04:55

**Datos**
- ⚠️ Un solo informe desde el domingo (15/12 04:55) y ninguno después: el PC ha estado apagado casi todo el tiempo.
  Sin operaciones nuevas de acciones no se puede evaluar todavía el arreglo de la tendencia rota (13/12).
- Cripto sin cambios (8.670 $, defensivo). Cerebro 23.641 ejemplos / 479 tokens: crece solo cuando el PC está
  encendido. El recolector tenía 54,9 h sin datos en ese informe (el PC acababa de arrancar).
- `data_health.data.status` no ha aparecido en ningún informe, ni los días en que el recolector sí traía datos.

**Cambio**
- `collector_status.json` solo se escribía al terminar una ronda completa, que dura horas; con el PC durmiéndose o
  reiniciándose antes de acabar, nunca llegaba a existir. Ahora se escribe al empezar (pools a actualizar, nuevas,
  errores de la lista) y cada 20 pools actualizadas (progreso, velas escritas, último error).
- Evidencia: ningún informe del 9 al 15/12 trae el estado; test que corta una ronda a mitad (25 de 30) y comprueba
  que el estado existe con el progreso «20/30».

**Qué revisar el domingo**
- Que haya informes seguidos (PC encendido o servidor) y que `data_health.data.status` aparezca.
- Acciones: duración media y acierto real de las operaciones abiertas después del 13/12.
- **Recomendación al usuario:** pasar el bot al servidor gratuito; con el PC apagándose, el cerebro apenas aprende.

## 2026-12-20 · Sesión programada (domingo) · sin informes nuevos

- Último informe: 15/12 04:55. Más de 5 días sin datos: el bot (PC) está apagado. Sin datos no se cambia código.
- Pendiente de comprobar cuando vuelva: el arreglo de la tendencia rota en acciones (13/12), el estado del
  recolector durante la ronda (16/12) y que el cerebro siga creciendo.
- Recomendación: pasar el bot al servidor gratuito (guía «Mudanza a Oracle»); en las últimas tres semanas el PC ha
  estado apagado más de la mitad del tiempo y el cerebro apenas ha podido aprender.

## 2026-12-23 · Sesión programada (miércoles) · sin informes nuevos

- Sigue sin haber informes desde el 15/12 04:55 (8 días). Sin datos no se cambia código; queda todo lo pendiente
  del 20/12.

## 2026-12-27 · Sesión programada (domingo) · informes del 26/12 07:50 y 10:50

**Datos** (el bot volvió el 26/12 por la mañana tras 11 días apagado; último informe 26/12 11:50)
- Recolector del cerebro: trae datos de nuevo (edad 0,0 h); ejemplos 23.641 → 24.484, tokens 481 → 510.
  `collector_status` aún no aparece: el PC seguía con la versión bb49516 en esos informes (el arreglo del 16/12 no
  se había aplicado todavía).
- **Evaluación del arreglo de la tendencia rota en acciones (13/12): ✅.** Las 6 operaciones cerradas después
  duraron 21–31 días (antes, horas) y 3 ganaron (MEDP +7,2 %, PUIG +4,7 %, RNG +2,5 %). Cartera simulada de −331 € a
  −151 €, con +149 € latentes en las 22 abiertas. «Ruptura» quedó suspendida por la realidad (9 cierres, −6,6 %),
  como prevé la regla de seguimiento; «Retroceso» también (18 cierres, −3,1 %, pero arrastra los cierres erróneos
  previos al arreglo).
- Cripto: sin operaciones (defensivo). El modelo ML aspirante ya tiene 71 operaciones de prueba y pierde −4,7 %:
  confirmado que no hay ventaja con los datos actuales. Cazador −739 $; copia +403 $ (descartada).

**Cambio**
- Ninguno: con dos informes no hay evidencia suficiente para otra mejora, y el arreglo anterior está funcionando.

**Qué revisar el miércoles**
- Que el PC aplique la versión actual y aparezca `data_health.data.status`.
- «Retroceso»: su seguimiento real mezcla cierres anteriores y posteriores al arreglo del 13/12; si con 8+ cierres
  posteriores rinde como el histórico, valorar reiniciar su seguimiento real desde esa fecha (con evidencia).

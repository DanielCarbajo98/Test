import json

import numpy as np

from bot import stocks as st


def bars(closes, vol=1e6, sym="TEST"):
    c = np.array(closes, dtype=float)
    ts = 1_700_000_000 + 86400 * np.arange(len(c))
    return st.Bars(sym, "Test Corp", "USD", ts, c, c * 1.005, c * 0.995, c, np.full(len(c), vol), float(c[-1]), True)


def test_indicators():
    x = np.arange(1, 301, dtype=float)
    assert st.sma(x, 50)[-1] == np.mean(x[-50:])
    assert st.rsi(x)[-1] == 100.0                  # solo sube
    down = st.rsi(x[::-1])
    assert down[-1] < 1


def activate_all(tmp_path):
    """Simula un cerebro de acciones que ya aprendió y dio por buenas ambas estrategias."""
    from bot.stocks_brain import DEFAULT_PARAMS
    (tmp_path / "stocks_brain.json").write_text(json.dumps({"setups": {
        k: {"params": v, "active": True} for k, v in DEFAULT_PARAMS.items()}}))
    # saldo conjunto: la cripto publica su liquidez (sin ella, las acciones no compran)
    (tmp_path / "status.json").write_text(json.dumps({"mode": "paper", "cash": 10_000.0, "equity": 10_000.0}))


def test_no_alerts_before_the_brain_has_learned(tmp_path):
    up = list(np.linspace(100, 200, 260)) + [200 - 3 * i for i in range(1, 8)]
    s = st.run_once(tmp_path, ["TEST"], http=object(), fetcher=lambda h, sym: bars(up))
    assert s["watchlist"][0]["signal"] is None and not s["positions"]


def test_pullback_buy_then_stop_sell(tmp_path):
    activate_all(tmp_path)
    # tendencia alcista larga y retroceso brusco -> RSI bajo con precio aún sobre la media de 200
    up = list(np.linspace(100, 200, 260))
    pull = up + [200 - 3 * i for i in range(1, 8)]          # 197 … 179
    data = {"TEST": bars(pull)}
    fetcher = lambda http, sym: data.get(sym)  # noqa: E731
    s = st.run_once(tmp_path, ["TEST"], http=object(), fetcher=fetcher)
    row = s["watchlist"][0]
    assert row["signal"] == "Retroceso en tendencia" and row["status"] == "compra"
    assert "TEST" in s["positions"] and s["alerts"][-1]["side"] == "COMPRA"
    # misma señal el mismo día: no repite la alerta
    s = st.run_once(tmp_path, ["TEST"], http=object(), fetcher=fetcher)
    assert sum(1 for a in s["alerts"] if a["side"] == "COMPRA") == 1
    assert "TEST" in s["positions"]                  # no se vende en el mismo retroceso que la originó
    # se hunde bajo el stop -> alerta de venta con resultado
    data["TEST"] = bars(pull + [150])
    s = st.run_once(tmp_path, ["TEST"], http=object(), fetcher=fetcher)
    assert "TEST" not in s["positions"] and s["alerts"][-1]["side"] == "VENTA"
    assert s["closed"][-1]["ret"] < 0 and s["track"]["n"] == 1
    chart = json.loads((tmp_path / "stock_charts" / "TEST.json").read_text())
    assert len(chart["candles"]) == 180 and len(chart["alerts"]) == 2


def test_no_signal_in_downtrend(tmp_path):
    down = list(np.linspace(200, 100, 267))
    s = st.run_once(tmp_path, ["X"], http=object(), fetcher=lambda h, sym: bars(down, sym="X"))
    assert s["watchlist"][0]["signal"] is None and not s["positions"]


def test_breakout_not_given_when_overextended():
    base = list(np.linspace(100, 150, 250))
    spike = base + [150] * 10 + [190]                      # salto de +27 % en un día con RSI disparado
    a = st.analyze(bars(spike))
    assert a["signal"] is None
    assert any("salto brusco" in t and not ok for t, ok in a["checks"]["Ruptura"])


def test_stock_brain_learns_and_alerts_carry_sl_tp(tmp_path):
    from bot import stocks_brain
    rng = np.random.default_rng(1)
    bars = {}
    for k in range(40):                       # acciones con tendencia alcista y retrocesos que se recuperan
        c = [100.0]
        for i in range(700):
            c.append(c[-1] * (1 + 0.0012 + rng.normal(0, 0.012) - (0.05 if i % 60 == 30 else 0)))
        c = np.array(c)
        ts = 1_600_000_000 + 86400 * np.arange(len(c))
        bars[f"S{k}"] = {"ts": ts.tolist(), "o": c.tolist(), "h": (c * 1.01).tolist(), "l": (c * 0.99).tolist(),
                         "c": c.tolist(), "v": [1e6] * len(c)}
    res = stocks_brain.run(tmp_path, bars, [])
    pull = res["setups"]["Retroceso en tendencia"]
    assert pull["in_sample"]["n"] > 0 and "stop_atr" in pull["params"] and res["lessons"]
    params, active, info = stocks_brain.params_for(tmp_path, "Retroceso en tendencia")
    assert params["stop_atr"] == pull["params"]["stop_atr"]
    # una señal con estos parámetros lleva stop loss y take profit
    up = np.linspace(100, 200, 300)
    clean = {"ts": (1_600_000_000 + 86400 * np.arange(300)).tolist(), "o": up.tolist(), "h": (up * 1.01).tolist(),
             "l": (up * 0.99).tolist(), "c": up.tolist(), "v": [1e6] * 300}
    a = st.analyze(bars_obj(clean), {"Retroceso en tendencia": (dict(params, rsi_max=101), True, info)})
    assert a["signal"] == "Retroceso en tendencia" and a["plan"]["stop"] < a["price"] < a["plan"]["tp"]


def test_live_failures_suspend_a_strategy():
    from bot import stocks_brain
    learned = {"Retroceso en tendencia": {"out_of_sample": {"expectancy": 1.5}}, "Ruptura": {}}
    closed = [{"setup": "Retroceso en tendencia", "ret": -4.0}] * 9
    fb = stocks_brain.live_feedback(learned, closed)
    assert fb["Retroceso en tendencia"]["suspended"] and not fb["Ruptura"]["suspended"]


def bars_obj(b):
    a = {k: np.array(b[k], dtype=float) for k in ("ts", "o", "h", "l", "c", "v")}
    return st.Bars("S0", "S0", "USD", a["ts"], a["o"], a["h"], a["l"], a["c"], a["v"], float(a["c"][-1]), True)


def test_paper_portfolio_counts_euros_with_fees(tmp_path):
    activate_all(tmp_path)
    up = list(np.linspace(100, 200, 260))
    pull = up + [200 - 3 * i for i in range(1, 8)]
    data = {"TEST": bars(pull)}
    s = st.run_once(tmp_path, ["TEST"], http=object(), fetcher=lambda h, sym: data.get(sym))
    amt = s["positions"]["TEST"]["amount"]
    assert s["paper"]["open"] == 1 and s["paper"]["invested_open"] == amt and 100 <= amt <= 0.1 * st.CAPITAL_EUR
    assert s["positions"]["TEST"]["size_why"]                 # explica por qué ese importe
    data["TEST"] = bars(pull + [150])                       # salta el stop
    s = st.run_once(tmp_path, ["TEST"], http=object(), fetcher=lambda h, sym: data.get(sym))
    c = s["closed"][-1]
    assert abs(c["pnl_eur"] - (amt * c["ret"] / 100 - c["fees_eur"])) < 0.01
    assert s["paper"]["closed"] == 1 and s["paper"]["realized"] == c["pnl_eur"] and s["paper"]["total"] < 0


def test_mute_switch_stops_alerts(tmp_path):
    activate_all(tmp_path)
    (tmp_path / "control.json").write_text(json.dumps({"stocks_alerts": False}))
    pull = list(np.linspace(100, 200, 260)) + [200 - 3 * i for i in range(1, 8)]
    s = st.run_once(tmp_path, ["TEST"], http=object(), fetcher=lambda h, sym: bars(pull))
    assert not s["positions"] and s["watchlist"][0]["status"] == "señal (silenciada)"


def test_alert_with_market_closed_buys_at_next_open(tmp_path):
    activate_all(tmp_path)
    pull = list(np.linspace(100, 200, 260)) + [200 - 3 * i for i in range(1, 8)]
    closed_mkt = bars(pull)._replace(market_open=False) if hasattr(bars(pull), "_replace") else None
    b = bars(pull)
    import dataclasses
    shut = dataclasses.replace(b, market_open=False) if dataclasses.is_dataclass(b) else closed_mkt
    s = st.run_once(tmp_path, ["TEST"], http=object(), fetcher=lambda h, sym: shut)
    p = s["positions"]["TEST"]
    assert p["pending_open"] and s["paper"]["pending_open"] == 1
    assert abs(s["paper"]["move_open"]) < 1e-9                      # sin movimiento hasta que abra
    # el precio cae de noche por debajo del stop: no salta, porque aún no se ha comprado
    low = pull + [150]
    s = st.run_once(tmp_path, ["TEST"], http=object(),
                    fetcher=lambda h, sym: dataclasses.replace(bars(low), market_open=False) if dataclasses.is_dataclass(b) else None)
    assert "TEST" in s["positions"] and not s["closed"]
    # abre el mercado por debajo de la media de 200: ya no se cumple -> alerta cancelada, sin comisiones
    s = st.run_once(tmp_path, ["TEST"], http=object(), fetcher=lambda h, sym: bars(low))
    assert "TEST" not in s["positions"] and not s["closed"] and s["alerts"][-1]["side"] == "CANCELADA"


def test_pending_alert_buys_at_open_and_shifts_stop(tmp_path):
    import dataclasses
    activate_all(tmp_path)
    pull = list(np.linspace(100, 200, 260)) + [200 - 3 * i for i in range(1, 8)]
    s = st.run_once(tmp_path, ["TEST"], http=object(), fetcher=lambda h, sym: dataclasses.replace(bars(pull), market_open=False))
    old = s["positions"]["TEST"]
    gap = pull + [pull[-1] + 2]                                        # abre 2 $ más arriba
    s = st.run_once(tmp_path, ["TEST"], http=object(), fetcher=lambda h, sym: bars(gap))
    p = s["positions"]["TEST"]
    assert not p["pending_open"] and p["entry"] == gap[-1]
    assert abs((p["entry"] - p["stop"]) - (old["entry"] - old["stop"])) < 1e-9


def test_premarket_price_buys_and_values(tmp_path):
    import dataclasses
    import time as _t
    activate_all(tmp_path)
    pull = list(np.linspace(100, 200, 260)) + [200 - 3 * i for i in range(1, 8)]
    shut = dataclasses.replace(bars(pull), market_open=False)
    pre = lambda price: (lambda h, sym: {"price": price, "ts": int(_t.time()), "session": "pre"})  # noqa: E731
    s = st.run_once(tmp_path, ["TEST"], http=object(), fetcher=lambda h, sym: shut, ext_fetcher=pre(pull[-1] + 1))
    p = s["positions"]["TEST"]
    assert not p["pending_open"] and p["entry"] == pull[-1] + 1 and p["entry_session"] == "pre"
    s = st.run_once(tmp_path, ["TEST"], http=object(), fetcher=lambda h, sym: shut, ext_fetcher=pre(pull[-1] + 3))
    p = s["positions"]["TEST"]
    assert p["price"] == pull[-1] + 3 and p["price_session"] == "pre" and s["paper"]["move_open"] > 0
    # sin pre-market (o dato viejo): sigue esperando a poder operar
    stale = lambda h, sym: {"price": 1.0, "ts": int(_t.time()) - 7200, "session": "pre"}  # noqa: E731
    other = tmp_path / "otro"
    other.mkdir()
    activate_all(other)
    s2 = st.run_once(other, ["TEST"], http=object(), fetcher=lambda h, sym: shut, ext_fetcher=stale)
    assert s2["positions"]["TEST"]["pending_open"]


def test_live_tick_values_and_sells_at_stop_in_real_time(tmp_path):
    import time as _t
    activate_all(tmp_path)
    pull = list(np.linspace(100, 200, 260)) + [200 - 3 * i for i in range(1, 8)]
    s = st.run_once(tmp_path, ["TEST"], http=object(), fetcher=lambda h, sym: bars(pull))
    p = s["positions"]["TEST"]
    up = lambda price, ses="regular": (lambda h, sym: {"price": price, "ts": int(_t.time()), "session": ses})  # noqa: E731
    assert st.live_tick(tmp_path, None, up(p["entry"] + 1, "pre")) == 1
    d = json.loads((tmp_path / "stocks.json").read_text())
    assert d["positions"]["TEST"]["price"] == p["entry"] + 1 and d["positions"]["TEST"]["price_session"] == "pre"
    assert st.live_tick(tmp_path, None, up(1.0, "closed")) == 0          # bolsa cerrada: no toca nada
    st.live_tick(tmp_path, None, up(p["stop"] - 0.5))                     # toca el stop: vende ya
    d = json.loads((tmp_path / "stocks.json").read_text())
    assert "TEST" not in d["positions"] and d["closed"][-1]["reason"].startswith("STOP")


def test_trend_break_uses_completed_daily_close_not_intraday_dips():
    """Caso real: «Retroceso» compra cerca de la media de 200 y una bajada pasajera durante la sesión lo vendía en
    horas. Como en el histórico, la tendencia rota se mira con velas diarias cerradas y no el día de la compra."""
    import time as _t
    day = 86400
    entry_ts = 1_796_000_000.0
    pos = {"setup": "Retroceso en tendencia", "stop": 80.0, "tp": 130.0, "entry_ts": entry_ts, "max_days": 20}
    # mismo día: el precio de este momento cae bajo la media, la última vela cerrada (ayer) estaba por encima
    a = {"price": 98.0, "sma50": 102.0, "sma200": 99.0,
         "closed_bar": {"close": 101.0, "sma50": 102.0, "sma200": 99.0, "ts": entry_ts - day}}
    assert st.exit_reason(pos, a, entry_ts + 3600) == ""
    # al día siguiente, con la sesión abierta y una bajada pasajera, sigue sin vender si el cierre de la vela
    # terminada (la del día de compra) no rompió la media
    a2 = dict(a, closed_bar={"close": 100.0, "sma50": 102.0, "sma200": 99.0, "ts": entry_ts + 1000})
    assert st.exit_reason(pos, a2, entry_ts + day) == ""
    # dos días después: la vela del día siguiente CERRÓ por debajo de la media de 200 → tendencia rota
    a3 = dict(a, closed_bar={"close": 97.0, "sma50": 102.0, "sma200": 99.0, "ts": entry_ts + day + 1000})
    assert "tendencia rota" in st.exit_reason(pos, a3, entry_ts + 2 * day)
    # el stop sí actúa al momento, como en el histórico (mínimos del día)
    assert st.exit_reason(pos, dict(a, price=79.0), entry_ts + 3600).startswith("STOP")

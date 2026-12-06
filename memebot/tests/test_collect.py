import json
import time

from research import collect


def test_collector_recovers_after_a_long_gap(tmp_path, monkeypatch):
    """Caso real: tras >4 h sin actualizar, ninguna pool contaba como viva y el recolector se quedaba parado días."""
    now = int(time.time())
    (tmp_path / "ohlcv").mkdir()
    index = {f"P{k}": {"pool": f"P{k}", "name": f"P{k}", "created_at": now - 86400, "sources": ["x"],
                       "fdv_now": 1, "price_now": 1, "last_trade": now - 6 * 3600} for k in range(3)}
    (tmp_path / "pools.json").write_text(json.dumps(index))
    # GeckoTerminal sigue listando P0 y P1 como activas (y no hay pools nuevas)
    monkeypatch.setattr(collect, "universe", lambda g, pages, hours: {k: dict(index[k]) for k in ("P0", "P1")})
    fetched = []
    monkeypatch.setattr(collect, "fetch_ohlcv", lambda g, addr, since: fetched.append(addr) or [[now - 60, 1, 1, 1, 1, 1]])
    monkeypatch.setattr("bot.context.build", lambda *a, **k: {"ts": now})
    collect.collect_round(None, tmp_path, 1, 48, 400)
    assert sorted(fetched) == ["P0", "P1"]                     # antes: [] (parado)
    idx = json.loads((tmp_path / "pools.json").read_text())
    assert idx["P0"]["last_trade"] == now - 60 and idx["P2"]["last_trade"] == now - 6 * 3600

import json
import time

from research import sample_launches as sl


class FakeGecko:
    def __init__(self):
        self.calls = 0

    def get(self, url, params=None):
        self.calls += 1
        return {"data": {"attributes": {"ohlcv_list": [[int(time.time()) - 60, 1, 1, 1, 1, 1]]}}}


def test_completed_launches_are_not_refetched(tmp_path, monkeypatch):
    now = time.time()
    (tmp_path / "ohlcv").mkdir()
    index = {}
    for k in range(50):                                   # viejos, con su ventana de 26 h ya descargada
        index[f"OLD{k}"] = {"name": f"OLD{k}", "created_at": int(now - 3 * 86400), "price_now": 1, "fdv_now": 1,
                            "complete": True}
        (tmp_path / "ohlcv" / f"OLD{k}.json").write_text("[]")
    for k in range(5):                                    # recién nacidos
        index[f"NEW{k}"] = {"name": f"NEW{k}", "created_at": int(now - 3600), "price_now": 1, "fdv_now": 1}
    index["LATE"] = {"name": "LATE", "created_at": int(now - 2 * 86400), "price_now": 1, "fdv_now": 1}  # sin completar
    (tmp_path / "pools.json").write_text(json.dumps(index))
    assert len(sl.pending(index, tmp_path, now)) == 6
    g = FakeGecko()
    monkeypatch.setattr(sl, "fetch_ohlcv", lambda g, addr, since: g.get("x") and [])
    sl.fetch(g, tmp_path)
    assert g.calls == 12                                  # 6 lanzamientos x 2 peticiones (antes: 56 x 2)
    idx = json.loads((tmp_path / "pools.json").read_text())
    assert idx["LATE"]["complete"] and not idx["NEW0"].get("complete")
    assert sorted(sl.pending(idx, tmp_path, now)) == [f"NEW{k}" for k in range(5)]

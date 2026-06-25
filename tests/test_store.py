"""Query + aggregate correctness on a known set."""
from unitybridge.normalizer import normalize_batch
from unitybridge.store.order_store import OrderStore


def _store():
    raws = [
        "8=FIX.4.4|11=1|55=MC.PA|54=1|38=100|44=10|100=XLON|39=2",   # filled XLON buy
        "8=FIX.4.4|11=2|55=MC.PA|54=2|38=100|44=10|100=XLON|39=8",   # rejected XLON sell
        "8=FIX.4.4|11=3|55=TTE.PA|54=1|38=100|44=10|100=TRQX|39=8",  # rejected TRQX buy
        "8=FIX.4.4|11=4|55=TTE.PA|54=1|38=100|44=10|100=TRQX|39=0",  # new TRQX buy
    ]
    s = OrderStore()
    s.add(normalize_batch(raws).orders)
    return s


def test_query_filters():
    s = _store()
    assert len(s.query(venue="XLON")) == 2
    assert len(s.query(symbol="TTE.PA", side="BUY")) == 2
    assert len(s.query(status="REJECTED")) == 2


def test_reject_rate():
    s = _store()
    assert s.reject_rate("XLON") == 50.0
    assert s.reject_rate("TRQX") == 50.0
    assert s.reject_rate() == 50.0


def test_latency_p50_present_per_venue():
    s = _store()
    p50 = s.latency_p50_by_venue()
    assert set(p50) == {"XLON", "TRQX"}
    assert all(v > 0 for v in p50.values())

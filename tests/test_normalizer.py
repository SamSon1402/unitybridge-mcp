"""Format detection routes correctly and malformed input is captured, not dropped."""
from unitybridge.normalizer import normalize_batch, normalize_one
from unitybridge.parsers.base import ParseError
from unitybridge.schema import SourceFormat


def test_detection_routes_each_format():
    fix = normalize_one("8=FIX.4.4|11=A|55=MC.PA|54=1|38=100|44=10.0|100=XLON|39=0")
    js = normalize_one('{"ordId":"B","instr":"MC.PA","mkt":"XLON","dir":"buy","size":100,"lmt":10.0}')
    csv = normalize_one("C,MC.PA,XLON,B,100,10.0,EUR,N")
    assert fix.source_format is SourceFormat.FIX
    assert js.source_format is SourceFormat.VENUE_JSON
    assert csv.source_format is SourceFormat.BROKER_CSV


def test_latency_is_enriched():
    o = normalize_one("D,MC.PA,XLON,B,100,10.0,EUR,N")
    assert o.latency_ms is not None and o.latency_ms > 0


def test_unrecognised_format_raises():
    try:
        normalize_one("this is not a trade message at all")
        assert False, "expected ParseError"
    except ParseError:
        pass


def test_batch_captures_errors_without_dropping():
    good = "8=FIX.4.4|11=A|55=MC.PA|54=1|38=100|44=10.0|100=XLON|39=0"
    bad = "8=FIX.4.4|11=A|55=MC.PA"          # missing required tags
    result = normalize_batch([good, bad, good])
    assert len(result.orders) == 2
    assert len(result.errors) == 1
    assert 0.0 < result.success_rate < 1.0

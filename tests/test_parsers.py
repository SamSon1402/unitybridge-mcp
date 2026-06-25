"""Each parser must map its format onto identical normalised fields."""
from unitybridge.parsers.broker_csv import BrokerCSVParser
from unitybridge.parsers.fix import FIXParser
from unitybridge.parsers.venue_json import VenueJSONParser
from unitybridge.schema import Side, Status


def test_fix_parses_core_fields():
    raw = "8=FIX.4.4|35=8|11=ORD1|55=MC.PA|54=1|38=1200|44=712.5|100=XLON|39=2|15=EUR"
    o = FIXParser().parse(raw)
    assert o.order_id == "ORD1"
    assert o.symbol == "MC.PA"
    assert o.side is Side.BUY
    assert o.quantity == 1200
    assert o.price == 712.5
    assert o.venue == "XLON"
    assert o.status is Status.FILLED


def test_json_handles_key_aliases():
    raw = '{"ordId":"ORD2","instr":"tte.pa","mkt":"TRQX","dir":"sell","size":300,"lmt":58.4,"status":"rejected"}'
    o = VenueJSONParser().parse(raw)
    assert o.order_id == "ORD2"
    assert o.symbol == "TTE.PA"          # validator upper-cased it
    assert o.side is Side.SELL
    assert o.status is Status.REJECTED


def test_csv_positional():
    o = BrokerCSVParser().parse("ORD3,BNP.PA,AQXE,B,500,61.2,EUR,F")
    assert o.order_id == "ORD3"
    assert o.side is Side.BUY
    assert o.quantity == 500
    assert o.status is Status.FILLED


def test_three_formats_agree():
    # Same logical order in three shapes -> same normalised fields.
    fix = FIXParser().parse("8=FIX.4.4|11=O9|55=OR.PA|54=2|38=800|44=400.0|100=XLON|39=0")
    js = VenueJSONParser().parse('{"ordId":"O9","instr":"OR.PA","mkt":"XLON","dir":"sell","size":800,"lmt":400.0}')
    csv = BrokerCSVParser().parse("O9,OR.PA,XLON,S,800,400.0,EUR,N")
    for field in ("order_id", "symbol", "venue", "side", "quantity", "price", "status"):
        assert getattr(fix, field) == getattr(js, field) == getattr(csv, field)

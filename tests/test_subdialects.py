from src.pipeline import run_turn
from src.subdialects import (
    detect_subdialect,
    list_subdialects,
    normalize_subdialect_id,
    resolve_variety,
)


def test_subdialect_catalog_covers_four_parents():
    parents = {s["parent_id"] for s in list_subdialects()}
    assert parents == {
        "coastal_andhra",
        "telangana",
        "rayalaseema",
        "north_andhra",
    }
    assert len(list_subdialects()) >= 15


def test_district_alias_to_subdialect():
    assert normalize_subdialect_id("Vijayawada") == "krishna"
    assert normalize_subdialect_id("Srikakulam") == "srikakulam"
    assert normalize_subdialect_id("Hyderabad") == "hyderabad"
    assert normalize_subdialect_id("Nellore") == "nellore"


def test_detect_godavari_cluster():
    hit = detect_subdialect("నేను కాకినాడ / గోదావరి నుంచి మాట్లాడుతున్నాను")
    assert hit is not None
    assert hit["subdialect_id"] == "godavari"
    assert hit["parent_id"] == "coastal_andhra"


def test_detect_srikakulam():
    hit = detect_subdialect("శ్రీకాకుళం జిల్లా నుంచి కాల్")
    assert hit is not None
    assert hit["subdialect_id"] == "srikakulam"
    assert hit["parent_id"] == "north_andhra"


def test_district_preference():
    hit = detect_subdialect("hello", preferred_district="Warangal")
    assert hit["subdialect_id"] == "warangal"
    assert hit["source"] == "district_preference"


def test_resolve_variety_sets_parent_from_subdialect():
    meta = resolve_variety("విశాఖ నుంచి", preferred_subdialect="visakhapatnam")
    assert meta["subdialect_id"] == "visakhapatnam"
    assert meta["dialect_id"] == "north_andhra"
    assert meta["subdialect_applied"] is True


def test_pipeline_district_param():
    turn = run_turn(
        transcript="ORD-1001 స్థితి చెప్పండి",
        language="te",
        district="Godavari",
        image_labels=["payment failed dialog"],
        confirm_writes=True,
    )
    assert turn.subdialect_id == "godavari"
    assert turn.dialect_id == "coastal_andhra"

from src.dialects import detect_dialect, list_dialects, normalize_dialect_id
from src.language import reply
from src.pipeline import demo_all_dialects, run_turn


def test_four_main_dialects_listed():
    ids = {d["id"] for d in list_dialects()}
    assert ids == {
        "coastal_andhra",
        "telangana",
        "rayalaseema",
        "north_andhra",
    }


def test_alias_andhra_maps_to_coastal():
    assert normalize_dialect_id("Andhra") == "coastal_andhra"
    assert normalize_dialect_id("kalingandhra") == "north_andhra"


def test_detect_telangana_cues():
    hit = detect_dialect("ఇది తెలంగాణ యాస కదా బావుంది")
    assert hit["dialect_id"] == "telangana"


def test_detect_rayalaseema_cues():
    hit = detect_dialect("రాయలసీమ నుంచి కాల్")
    assert hit["dialect_id"] == "rayalaseema"


def test_detect_north_andhra_cues():
    hit = detect_dialect("విశాఖ ఉత్తరాంధ్ర నుంచి")
    assert hit["dialect_id"] == "north_andhra"


def test_user_preference_overrides_cues():
    hit = detect_dialect("రాయలసీమ", preferred="telangana")
    assert hit["dialect_id"] == "telangana"
    assert hit["source"] == "user_preference"


def test_dialect_reply_variants_differ():
    coastal = reply("ticket_done", "te", dialect_id="coastal_andhra")
    tg = reply("ticket_done", "te", dialect_id="telangana")
    assert coastal != tg
    assert "టికెట్" in coastal and "టికెట్" in tg


def test_pipeline_respects_dialect_preference():
    turn = run_turn(
        transcript="ORD-1001 స్థితి చెప్పండి",
        language="te",
        dialect_id="telangana",
        image_labels=["payment failed dialog"],
        confirm_writes=True,
    )
    assert turn.dialect_id == "telangana"
    assert turn.dialect == "Telangana"


def test_demo_all_dialects():
    rows = demo_all_dialects()
    assert len(rows) == 4
    assert {r["dialect_id"] for r in rows} == {
        "coastal_andhra",
        "telangana",
        "rayalaseema",
        "north_andhra",
    }

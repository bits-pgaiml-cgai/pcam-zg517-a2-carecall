from src.lexicon import list_proverbs, list_slang, score_lexicon_cues, slang_for
from src.phonetics import list_phonetic_rules, rules_for, score_phonetic_cues
from src.subdialects import resolve_variety, variety_style_prompt


def test_phonetic_rules_cover_four_regions():
    regions = set()
    for r in list_phonetic_rules():
        regions.update(r["regions"])
    assert {"coastal_andhra", "telangana", "rayalaseema", "north_andhra"} <= regions


def test_telangana_che_je_detection():
    scores = score_phonetic_cues("వాళ్లు ప్లాట్ కబ్జా జేసిండ్రు")
    assert scores["dialect"]["telangana"] > 0
    assert scores["subdialect"].get("hyderabad", 0) > 0


def test_godavari_seppeenu_rule():
    rules = rules_for("coastal_andhra", "godavari")
    ids = {r.id for r in rules}
    assert "godavari_seppeenu" in ids
    scores = score_phonetic_cues("నేను ముందే సెప్పేను ఆయ్")
    assert scores["subdialect"].get("godavari", 0) > 0


def test_slang_seeded_for_godavari_and_hyderabad():
    assert any(s.term == "సెప్పేను" for s in slang_for("coastal_andhra", "godavari"))
    assert any(s.term == "కబ్జా" for s in slang_for("telangana", "hyderabad"))
    assert len(list_slang()) >= 15
    assert len(list_proverbs()) >= 4


def test_lexicon_scores_telangana_particle():
    hit = score_lexicon_cues("ఇది బావుంది కదా")
    assert hit["dialect"]["telangana"] > 0
    assert "కదా" in hit["hits"] or "బావుంది" in hit["hits"]


def test_resolve_uses_phonetics_and_lexicon():
    meta = resolve_variety("నేను ముందే సెప్పేను ఆయ్ గోదారి")
    assert meta["subdialect_id"] == "godavari"
    assert meta["dialect_id"] == "coastal_andhra"
    assert meta["lexicon"]["hits"]


def test_style_prompt_includes_phonetics_and_slang():
    text = variety_style_prompt("telangana", "hyderabad")
    assert "che → je" in text or "Telangana" in text
    assert "కబ్జా" in text or "Slang" in text or "slang" in text.lower()

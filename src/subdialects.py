"""District-level Telugu sub-dialects under the four main regional dialects.

Sources (typology, not exhaustive modern admin boundaries):
- LDC Appen Telugu LSP: Central / East / South / North district groups
- Wikibooks Telugu/Dialects: Godavari, Guntur, Nellore, North Coastal, district names
- Krishnamurti mandalam notes (Purva / Dakshina / Uttara / Central)
"""

from __future__ import annotations

from dataclasses import dataclass

from src.dialects import DEFAULT_DIALECT_ID, TELUGU_DIALECTS, normalize_dialect_id


@dataclass(frozen=True)
class TeluguSubDialect:
    id: str
    parent_id: str
    common_name: str
    te_name: str
    districts: tuple[str, ...]
    style_en: str
    cues: tuple[str, ...]
    note: str = ""


# Named sub-dialects (district / cluster level). Reply text inherits parent overlay.
TELUGU_SUBDIALECTS: dict[str, TeluguSubDialect] = {
    # Central — Coastal Andhra core (standard base)
    "guntur": TeluguSubDialect(
        id="guntur",
        parent_id="coastal_andhra",
        common_name="Guntur",
        te_name="గుంటూరు మాండలికం",
        districts=("Guntur", "Palnadu", "Bapatla"),
        style_en="Guntur-area standard coastal Telugu; clear educated Central diction.",
        cues=("guntur", "గుంటూరు", "gunturu", "bapatla", "palnadu"),
        note="Often cited as close to modern standard colloquial Telugu.",
    ),
    "krishna": TeluguSubDialect(
        id="krishna",
        parent_id="coastal_andhra",
        common_name="Krishna",
        te_name="కృష్ణా / విజయవాడ",
        districts=("Krishna", "NTR", "Vijayawada"),
        style_en="Krishna–Vijayawada coastal Telugu; standard Central flavour.",
        cues=("krishna", "vijayawada", "విజయవాడ", "కృష్ణా", "bezawada"),
    ),
    "godavari": TeluguSubDialect(
        id="godavari",
        parent_id="coastal_andhra",
        common_name="Godavari",
        te_name="గోదావరి మాండలికం",
        districts=("East Godavari", "West Godavari", "Konaseema", "Kakinada", "Eluru"),
        style_en="Godavari delta coastal Telugu; warm Central cadence, still standard-intelligible.",
        cues=(
            "godavari",
            "గోదావరి",
            "kakinada",
            "కాకినాడ",
            "rajahmundry",
            "రాజమండ్రి",
            "eluru",
            "ఏలూరు",
            "konaseema",
        ),
        note="Widely named district-cluster sub-dialect in Coastal Andhra.",
    ),
    # Eastern — North Andhra / Kalingandhra
    "visakhapatnam": TeluguSubDialect(
        id="visakhapatnam",
        parent_id="north_andhra",
        common_name="Visakhapatnam",
        te_name="విశాఖపట్నం",
        districts=("Visakhapatnam", "Anakapalli", "Vizag"),
        style_en="Vizag / North Andhra colouring; eastern coastal diction.",
        cues=("vizag", "visakhapatnam", "విశాఖ", "విశాఖపట్నం", "anakapalli"),
    ),
    "vizianagaram": TeluguSubDialect(
        id="vizianagaram",
        parent_id="north_andhra",
        common_name="Vizianagaram",
        te_name="విజయనగరం",
        districts=("Vizianagaram",),
        style_en="Vizianagaram North Andhra sub-dialect; keep polite helpdesk register.",
        cues=("vizianagaram", "విజయనగరం", "vijayanagaram"),
    ),
    "srikakulam": TeluguSubDialect(
        id="srikakulam",
        parent_id="north_andhra",
        common_name="Srikakulam",
        te_name="శ్రీకాకుళం",
        districts=("Srikakulam", "Manyam"),
        style_en=(
            "Srikakulam / far-eastern North Andhra; may diverge more from standard — "
            "prefer clear mutual intelligibility while keeping eastern colour."
        ),
        cues=("srikakulam", "శ్రీకాకుళం", "srikaakulam"),
        note="LDC notes Srikakulam can be hard for standard-dialect listeners.",
    ),
    # Southern — Rayalaseema + southern coastal fringe (Nellore/Prakasam per LDC South group)
    "nellore": TeluguSubDialect(
        id="nellore",
        parent_id="rayalaseema",
        common_name="Nellore",
        te_name="నెల్లూరు మాండలికం",
        districts=("Nellore", "Sri Potti Sriramulu Nellore", "Prakasam", "Ongole"),
        style_en="Nellore–Prakasam southern-coastal Telugu (often grouped with South dialect area).",
        cues=("nellore", "నెల్లూరు", "prakasam", "ప్రకాశం", "ongole", "ఒంగోలు"),
        note="Geographically coastal, dialectologically often Southern with Rayalaseema.",
    ),
    "kurnool": TeluguSubDialect(
        id="kurnool",
        parent_id="rayalaseema",
        common_name="Kurnool",
        te_name="కర్నూలు",
        districts=("Kurnool", "Nandyal"),
        style_en="Kurnool Rayalaseema sub-dialect; southern diction, polite helpdesk tone.",
        cues=("kurnool", "కర్నూలు", "nandyal", "నంద్యాల"),
    ),
    "kadapa": TeluguSubDialect(
        id="kadapa",
        parent_id="rayalaseema",
        common_name="Kadapa",
        te_name="కడప",
        districts=("Kadapa", "YSR Kadapa", "Cuddapah", "Annamayya"),
        style_en="Kadapa (Cuddapah) Rayalaseema sub-dialect.",
        cues=("kadapa", "కడప", "cuddapah", "ysr"),
    ),
    "chittoor": TeluguSubDialect(
        id="chittoor",
        parent_id="rayalaseema",
        common_name="Chittoor",
        te_name="చిత్తూరు",
        districts=("Chittoor", "Tirupati", "Chittoor district"),
        style_en="Chittoor–Tirupati Rayalaseema sub-dialect; slight Tamil-border contact possible.",
        cues=("chittoor", "చిత్తూరు", "tirupati", "తిరుపతి"),
    ),
    "anantapur": TeluguSubDialect(
        id="anantapur",
        parent_id="rayalaseema",
        common_name="Anantapur",
        te_name="అనంతపురం",
        districts=("Anantapur", "Ananthapuram", "Sri Sathya Sai"),
        style_en="Anantapur Rayalaseema sub-dialect.",
        cues=("anantapur", "ananthapuram", "అనంతపురం"),
    ),
    # Northern — Telangana districts (Hyderabad shows Urdu contact)
    "hyderabad": TeluguSubDialect(
        id="hyderabad",
        parent_id="telangana",
        common_name="Hyderabad",
        te_name="హైదరాబాదు",
        districts=("Hyderabad", "Rangareddy", "Medchal", "Cyberabad"),
        style_en=(
            "Hyderabad Telangana Telugu with light Urdu/Dakhni contact words if natural; "
            "keep helpdesk polite and clear."
        ),
        cues=("hyderabad", "హైదరాబాద్", "హైదరాబాదు", "secunderabad", "rangareddy", "cyberabad"),
        note="City speech often shows Urdu influence on Telangana base.",
    ),
    "warangal": TeluguSubDialect(
        id="warangal",
        parent_id="telangana",
        common_name="Warangal",
        te_name="వరంగల్",
        districts=("Warangal", "Hanamkonda", "Kazipet"),
        style_en="Warangal Telangana sub-dialect.",
        cues=("warangal", "వరంగల్", "hanamkonda", "kazipet"),
    ),
    "karimnagar": TeluguSubDialect(
        id="karimnagar",
        parent_id="telangana",
        common_name="Karimnagar",
        te_name="కరీంనగర్",
        districts=("Karimnagar", "Peddapalli", "Jagtial"),
        style_en="Karimnagar Telangana sub-dialect.",
        cues=("karimnagar", "కరీంనగర్", "jagtial"),
    ),
    "nizamabad": TeluguSubDialect(
        id="nizamabad",
        parent_id="telangana",
        common_name="Nizamabad",
        te_name="నిజామాబాద్",
        districts=("Nizamabad", "Kamareddy"),
        style_en="Nizamabad Telangana sub-dialect.",
        cues=("nizamabad", "నిజామాబాద్", "kamareddy"),
    ),
    "khammam": TeluguSubDialect(
        id="khammam",
        parent_id="telangana",
        common_name="Khammam",
        te_name="ఖమ్మం",
        districts=("Khammam", "Bhadradri Kothagudem"),
        style_en=(
            "Khammam Telangana sub-dialect; may show mild Coastal Andhra contact "
            "because of geography."
        ),
        cues=("khammam", "ఖమ్మం", "kothagudem"),
        note="Often noted as Telangana with coastal influence.",
    ),
    "mahbubnagar": TeluguSubDialect(
        id="mahbubnagar",
        parent_id="telangana",
        common_name="Mahbubnagar",
        te_name="మహబూబ్‌నగర్",
        districts=("Mahbubnagar", "Nagarkurnool", "Wanaparthy", "Narayanpet"),
        style_en=(
            "Mahbubnagar Telangana sub-dialect; may show mild Rayalaseema contact."
        ),
        cues=("mahbubnagar", "మహబూబ్", "nagarkurnool", "wanaparthy"),
        note="Often noted as Telangana with Rayalaseema influence.",
    ),
    "adilabad": TeluguSubDialect(
        id="adilabad",
        parent_id="telangana",
        common_name="Adilabad",
        te_name="ఆదిలాబాద్",
        districts=("Adilabad", "Mancherial", "Nirmal", "Komaram Bheem"),
        style_en=(
            "Adilabad Telangana sub-dialect; border variety — keep highly intelligible "
            "standard-leaning Telangana helpdesk speech."
        ),
        cues=("adilabad", "ఆదిలాబాద్", "mancherial", "nirmal"),
        note="LDC notes Adilabad can diverge strongly from standard.",
    ),
    "nalgonda": TeluguSubDialect(
        id="nalgonda",
        parent_id="telangana",
        common_name="Nalgonda",
        te_name="నల్గొండ",
        districts=("Nalgonda", "Yadadri", "Suryapet"),
        style_en="Nalgonda Telangana sub-dialect.",
        cues=("nalgonda", "నల్గొండ", "suryapet", "yadadri"),
    ),
    "medak": TeluguSubDialect(
        id="medak",
        parent_id="telangana",
        common_name="Medak",
        te_name="మెదక్",
        districts=("Medak", "Sangareddy", "Siddipet"),
        style_en="Medak Telangana sub-dialect.",
        cues=("medak", "మెదక్", "sangareddy", "siddipet"),
    ),
}

# District / city alias → subdialect id
DISTRICT_TO_SUBDIALECT: dict[str, str] = {}
for _sd in TELUGU_SUBDIALECTS.values():
    DISTRICT_TO_SUBDIALECT[_sd.id] = _sd.id
    for dist in _sd.districts:
        DISTRICT_TO_SUBDIALECT[dist.lower().replace(" ", "_")] = _sd.id
        DISTRICT_TO_SUBDIALECT[dist.lower()] = _sd.id
    for cue in _sd.cues:
        DISTRICT_TO_SUBDIALECT[cue.lower()] = _sd.id

# Extra aliases
DISTRICT_TO_SUBDIALECT.update(
    {
        "sps_nellore": "nellore",
        "ysr_kadapa": "kadapa",
        "cuddapah": "kadapa",
        "west_godavari": "godavari",
        "east_godavari": "godavari",
        "rajahmundry": "godavari",
        "vijayawada": "krishna",
        "hyd": "hyderabad",
    }
)

DEFAULT_SUBDIALECT_ID = "guntur"  # Central standard-leaning default for this project


def normalize_subdialect_id(value: str | None) -> str | None:
    if not value:
        return None
    key = value.strip().lower().replace(" ", "_").replace("-", "_")
    if key in TELUGU_SUBDIALECTS:
        return key
    if key in DISTRICT_TO_SUBDIALECT:
        return DISTRICT_TO_SUBDIALECT[key]
    # parent dialect names are not subdialects
    if key in TELUGU_DIALECTS or key in {
        "andhra",
        "coastal_andhra",
        "telangana",
        "rayalaseema",
        "north_andhra",
    }:
        return None
    return None


def get_subdialect(subdialect_id: str | None) -> TeluguSubDialect | None:
    sid = normalize_subdialect_id(subdialect_id)
    if not sid:
        return None
    return TELUGU_SUBDIALECTS[sid]


def list_subdialects(parent_id: str | None = None) -> list[dict]:
    rows = []
    for sd in TELUGU_SUBDIALECTS.values():
        if parent_id and sd.parent_id != normalize_dialect_id(parent_id):
            continue
        rows.append(
            {
                "id": sd.id,
                "parent_id": sd.parent_id,
                "common_name": sd.common_name,
                "te_name": sd.te_name,
                "districts": list(sd.districts),
                "note": sd.note,
            }
        )
    return rows


def detect_subdialect(
    text: str,
    *,
    preferred: str | None = None,
    preferred_district: str | None = None,
) -> dict | None:
    """Detect district-level sub-dialect from preference or cues."""
    from src.lexicon import score_lexicon_cues
    from src.phonetics import score_phonetic_cues

    if preferred_district:
        sid = normalize_subdialect_id(preferred_district)
        if sid:
            sd = TELUGU_SUBDIALECTS[sid]
            return {
                "subdialect_id": sd.id,
                "common_name": sd.common_name,
                "parent_id": sd.parent_id,
                "districts": list(sd.districts),
                "confidence": 1.0,
                "source": "district_preference",
            }

    if preferred:
        sid = normalize_subdialect_id(preferred)
        if sid:
            sd = TELUGU_SUBDIALECTS[sid]
            return {
                "subdialect_id": sd.id,
                "common_name": sd.common_name,
                "parent_id": sd.parent_id,
                "districts": list(sd.districts),
                "confidence": 1.0,
                "source": "user_preference",
            }

    lowered = text.lower()
    scores = {sid: 0.0 for sid in TELUGU_SUBDIALECTS}
    for sid, sd in TELUGU_SUBDIALECTS.items():
        for cue in sd.cues:
            if cue.lower() in lowered:
                scores[sid] += 1.0
        for dist in sd.districts:
            if dist.lower() in lowered:
                scores[sid] += 1.0

    lex = score_lexicon_cues(text)
    pho = score_phonetic_cues(text)
    for sid, bump in lex["subdialect"].items():
        if sid in scores:
            scores[sid] += bump
    for sid, bump in pho["subdialect"].items():
        if sid in scores:
            scores[sid] += bump

    best = max(scores, key=lambda k: scores[k])
    if scores[best] <= 0:
        return None

    sd = TELUGU_SUBDIALECTS[best]
    total = sum(scores.values()) or 1.0
    return {
        "subdialect_id": sd.id,
        "common_name": sd.common_name,
        "parent_id": sd.parent_id,
        "districts": list(sd.districts),
        "confidence": round(scores[best] / total, 3),
        "source": "lexical_phonetic_cues",
        "scores": {k: v for k, v in scores.items() if v},
        "lexicon_hits": lex.get("hits", []),
    }


def resolve_variety(
    text: str,
    *,
    preferred_dialect: str | None = None,
    preferred_subdialect: str | None = None,
    preferred_district: str | None = None,
) -> dict:
    """Resolve parent dialect + optional district sub-dialect for a turn."""
    from src.dialects import detect_dialect
    from src.lexicon import score_lexicon_cues
    from src.phonetics import score_phonetic_cues

    sub = detect_subdialect(
        text, preferred=preferred_subdialect, preferred_district=preferred_district
    )

    if preferred_dialect:
        parent = detect_dialect(text, preferred=preferred_dialect)
    elif sub:
        parent = detect_dialect(text, preferred=sub["parent_id"])
        parent["source"] = f"from_subdialect:{sub['source']}"
    else:
        parent = detect_dialect(text, preferred=None)
        # Re-rank parent using phonetic + slang bumps when no explicit preference.
        lex = score_lexicon_cues(text)
        pho = score_phonetic_cues(text)
        combined = {
            k: float(parent.get("scores", {}).get(k, 0))
            + lex["dialect"].get(k, 0)
            + pho["dialect"].get(k, 0)
            for k in TELUGU_DIALECTS
        }
        if any(combined.values()):
            best = max(combined, key=lambda k: (combined[k], k == DEFAULT_DIALECT_ID))
            if combined[best] > 0:
                d = TELUGU_DIALECTS[best]
                parent = {
                    "dialect_id": best,
                    "common_name": d.common_name,
                    "region": d.region,
                    "confidence": round(
                        combined[best] / (sum(combined.values()) or 1), 3
                    ),
                    "source": "dialect_lexicon_phonetics",
                    "scores": combined,
                }

    out = dict(parent)
    out["phonetics"] = score_phonetic_cues(text)
    out["lexicon"] = score_lexicon_cues(text)
    if sub:
        if preferred_dialect and normalize_dialect_id(preferred_dialect) != sub["parent_id"]:
            out["subdialect"] = sub
            out["subdialect_applied"] = False
            out["subdialect_id"] = sub["subdialect_id"]
            out["subdialect_name"] = sub["common_name"]
        else:
            out["subdialect_id"] = sub["subdialect_id"]
            out["subdialect_name"] = sub["common_name"]
            out["subdialect"] = sub
            out["subdialect_applied"] = True
            out["dialect_id"] = sub["parent_id"]
            d = TELUGU_DIALECTS[sub["parent_id"]]
            out["common_name"] = d.common_name
            out["region"] = d.region
    else:
        out["subdialect_id"] = None
        out["subdialect_name"] = None
        out["subdialect"] = None
        out["subdialect_applied"] = False

    if out.get("dialect_id") is None:
        out["dialect_id"] = DEFAULT_DIALECT_ID
    return out


def variety_style_prompt(
    dialect_id: str | None = None,
    subdialect_id: str | None = None,
) -> str:
    from src.dialects import dialect_style_prompt, get_dialect
    from src.lexicon import lexicon_style_block
    from src.phonetics import phonetic_style_block

    base = dialect_style_prompt(dialect_id)
    sd = get_subdialect(subdialect_id)
    parts = [base]
    if sd:
        parent = get_dialect(sd.parent_id)
        parts.append(
            f"District-level sub-dialect: {sd.common_name} ({sd.te_name}) "
            f"under {parent.common_name}. Districts: {', '.join(sd.districts)}. "
            f"{sd.style_en}"
        )
    parts.append(phonetic_style_block(dialect_id or (sd.parent_id if sd else None), subdialect_id))
    parts.append(lexicon_style_block(dialect_id or (sd.parent_id if sd else None), subdialect_id))
    return "\n".join(parts)

"""Documented Telugu regional phonetic / morpho-phonetic tendencies.

Sources (high-level, helpdesk-safe summaries):
- Wikipedia “Telugu language” (colloquial speech / dialect notes)
- Krishnamurti, A Grammar of Modern Telugu (regional phoneme notes; æː in Central+Eastern)
- Sjoberg / coastal formal vs informal aspiration and sibilants
- Popular descriptions of Telangana che→je, vowel drop, Urdu contact
"""

from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class PhoneticRule:
    id: str
    region_ids: tuple[str, ...]  # parent dialect ids, or ("*",)
    subdialect_ids: tuple[str, ...]  # empty = all under region
    name: str
    description: str
    standard_example: str
    regional_example: str
    detect_patterns: tuple[str, ...]  # substrings that hint this rule in ASR text


PHONETIC_RULES: tuple[PhoneticRule, ...] = (
    PhoneticRule(
        id="tg_che_to_je",
        region_ids=("telangana",),
        subdialect_ids=(),
        name="Telangana che → je",
        description=(
            "In many Telangana colloquial forms, initial/cluster చె (che) surfaces as జె (je), "
            "e.g. standard చేశారు ≈ Telangana జేసిండ్రు / జేశారు."
        ),
        standard_example="చేశారు / చెప్పారు",
        regional_example="జేసిండ్రు / జెప్పారు",
        detect_patterns=("జేసి", "జేశా", "జెప్ప", "jesindru", "jesaru"),
    ),
    PhoneticRule(
        id="tg_vowel_drop",
        region_ids=("telangana",),
        subdialect_ids=(),
        name="Telangana vowel reduction / final destress",
        description=(
            "Telangana speech often drops or shortens vowels and softens end-of-phrase stress "
            "relative to Coastal standard."
        ),
        standard_example="చేస్తున్నాను",
        regional_example="చేస్తున్నా / చేస్తా",
        detect_patterns=("చేస్తా", "చూస్తా", "అన్నా", "కదా"),
    ),
    PhoneticRule(
        id="tg_less_aspiration",
        region_ids=("telangana",),
        subdialect_ids=(),
        name="Reduced aspiration",
        description=(
            "Telangana colloquial speech tends to have fewer aspirated consonants than "
            "careful Coastal/Sanskritic style."
        ),
        standard_example="భోజనం / భవనం",
        regional_example="బోజనం / బవనం (more often deaspirated in casual speech)",
        detect_patterns=(),
    ),
    PhoneticRule(
        id="tg_sibilant_merge",
        region_ids=("telangana",),
        subdialect_ids=(),
        name="ś → ṣ / s tendency",
        description=(
            "Standard/most dialects often realize ś as s; Telangana varieties more often "
            "merge ś toward ṣ (e.g. దేశం ~ దేషం / దేసం)."
        ),
        standard_example="దేశం / ఇష్టం → istam (Coastal informal)",
        regional_example="దేషం / ఇష్టం with ṣ colour (Telangana)",
        detect_patterns=("దేషం", "ఇష్టం"),
    ),
    PhoneticRule(
        id="tg_pandukunta",
        region_ids=("telangana",),
        subdialect_ids=(),
        name="Epenthesis in some verb stems",
        description="Example: Coastal పడుకుంటా vs Telangana పండుకుంటా (‘to sleep’).",
        standard_example="పడుకుంటా",
        regional_example="పండుకుంటా",
        detect_patterns=("పండుకు", "panduku"),
    ),
    PhoneticRule(
        id="hyd_urdu_contact",
        region_ids=("telangana",),
        subdialect_ids=("hyderabad",),
        name="Hyderabad Urdu/Dakhni contact",
        description=(
            "Hyderabad Telugu often borrows Urdu/Dakhni vocabulary (e.g. కబ్జా) while keeping "
            "Telangana phonology."
        ),
        standard_example="ఆక్రమించారు",
        regional_example="కబ్జా జేశారు",
        detect_patterns=("కబ్జా", "kabja", "ఫికర్", "మజా"),
    ),
    PhoneticRule(
        id="plural_eyes_coastal",
        region_ids=("coastal_andhra",),
        subdialect_ids=(),
        name="Coastal plural of ‘eye’",
        description="kannu-lu → Coastal కళ్ళు (kaḷḷu) is a classic regional morpho-phonemic example.",
        standard_example="కన్నులు",
        regional_example="కళ్ళు (Coastal)",
        detect_patterns=("కళ్ళు",),
    ),
    PhoneticRule(
        id="plural_eyes_rayalaseema",
        region_ids=("rayalaseema",),
        subdialect_ids=(),
        name="Rayalaseema plural of ‘eye’",
        description="Rayalaseema often shows కండ్లు / కణ్ళు-type plurals vs Coastal కళ్ళు.",
        standard_example="కళ్ళు (Coastal)",
        regional_example="కండ్లు / కణ్ళు (Rayalaseema)",
        detect_patterns=("కండ్లు", "కణ్ళు"),
    ),
    PhoneticRule(
        id="plural_eyes_telangana",
        region_ids=("telangana",),
        subdialect_ids=(),
        name="Telangana plural of ‘eye’",
        description="Telangana often simplifies to కన్లు (kanlu).",
        standard_example="కళ్ళు",
        regional_example="కన్లు",
        detect_patterns=("కన్లు",),
    ),
    PhoneticRule(
        id="central_eastern_ae",
        region_ids=("coastal_andhra", "north_andhra"),
        subdialect_ids=(),
        name="æː (EE) phoneme",
        description=(
            "Krishnamurti notes the long low front vowel æː occurs in Central and Eastern "
            "dialects, not as a stable phoneme across all regions."
        ),
        standard_example="(Central/Eastern educated colloquial)",
        regional_example="æː present in Central+Eastern; absent as phoneme in some others",
        detect_patterns=(),
    ),
    PhoneticRule(
        id="godavari_seppeenu",
        region_ids=("coastal_andhra",),
        subdialect_ids=("godavari",),
        name="Godavari సెప్పేను",
        description="Godavari yaasa often has సెప్పేను-type forms for standard చెప్పాను.",
        standard_example="చెప్పాను",
        regional_example="సెప్పేను",
        detect_patterns=("సెప్పే", "సెప్ప", "ఆయ్", "అండి"),
    ),
    PhoneticRule(
        id="coastal_aspiration_informal",
        region_ids=("coastal_andhra", "north_andhra"),
        subdialect_ids=(),
        name="Coastal informal deaspiration",
        description=(
            "Even Coastal educated speech reduces aspirates and simplifies sibilants in "
            "informal style (Sjoberg), e.g. భోజనం→బోజనం, దుఃఖం→దుకం."
        ),
        standard_example="భోజనం / దుఃఖం",
        regional_example="బోజనం / దుకం (informal)",
        detect_patterns=(),
    ),
    PhoneticRule(
        id="eastern_oriya_contact",
        region_ids=("north_andhra",),
        subdialect_ids=("srikakulam", "vizianagaram", "visakhapatnam"),
        name="Eastern border contact",
        description=(
            "North Andhra (esp. Srikakulam) adjoins Odia-speaking areas; some lexicon and "
            "rhythm may diverge from Central standard (LDC notes Srikakulam as harder for "
            "standard listeners)."
        ),
        standard_example="Central Coastal intelligibility baseline",
        regional_example="Eastern rhythm/lexicon; keep mutual intelligibility in helpdesk replies",
        detect_patterns=(),
    ),
)


def rules_for(
    dialect_id: str | None = None,
    subdialect_id: str | None = None,
) -> list[PhoneticRule]:
    out = []
    for rule in PHONETIC_RULES:
        if "*" in rule.region_ids:
            region_ok = True
        elif dialect_id and dialect_id in rule.region_ids:
            region_ok = True
        else:
            region_ok = False
        if not region_ok:
            continue
        if rule.subdialect_ids and subdialect_id not in rule.subdialect_ids:
            continue
        out.append(rule)
    return out


def score_phonetic_cues(text: str) -> dict[str, float]:
    """Return parent-dialect score bumps from phonetic pattern hits."""
    lowered = text.lower()
    scores = {
        "coastal_andhra": 0.0,
        "telangana": 0.0,
        "rayalaseema": 0.0,
        "north_andhra": 0.0,
    }
    sub_scores: dict[str, float] = {}
    for rule in PHONETIC_RULES:
        hits = sum(1 for p in rule.detect_patterns if p.lower() in lowered)
        if not hits:
            continue
        for rid in rule.region_ids:
            if rid in scores:
                scores[rid] += hits
        for sid in rule.subdialect_ids:
            sub_scores[sid] = sub_scores.get(sid, 0.0) + hits
    return {"dialect": scores, "subdialect": sub_scores}


def phonetic_style_block(dialect_id: str | None, subdialect_id: str | None = None) -> str:
    rules = rules_for(dialect_id, subdialect_id)
    if not rules:
        return "Use mutually intelligible standard-leaning Telugu phonology."
    lines = ["Apply these phonetic tendencies lightly in spoken Telugu (keep helpdesk clear):"]
    for rule in rules[:6]:
        lines.append(
            f"- {rule.name}: {rule.description} "
            f"(e.g. {rule.standard_example} → {rule.regional_example})"
        )
    return "\n".join(lines)


def list_phonetic_rules() -> list[dict]:
    return [
        {
            "id": r.id,
            "regions": list(r.region_ids),
            "subdialects": list(r.subdialect_ids),
            "name": r.name,
            "description": r.description,
            "standard_example": r.standard_example,
            "regional_example": r.regional_example,
            "detect_patterns": list(r.detect_patterns),
        }
        for r in PHONETIC_RULES
    ]

"""Four main Telugu regional dialects (Wikipedia / Krishnamurti typology).

1. Central  — Coastal Andhra (standard base)
2. Northern — Telangana
3. Southern — Rayalaseema
4. Eastern  — North Andhra / Kalingandhra (Uttarandhra)
"""

from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class TeluguDialect:
    id: str
    region: str
    common_name: str
    te_name: str
    iso_note: str
    districts_example: tuple[str, ...]
    style_en: str
    cues: tuple[str, ...]


TELUGU_DIALECTS: dict[str, TeluguDialect] = {
    "coastal_andhra": TeluguDialect(
        id="coastal_andhra",
        region="Central",
        common_name="Coastal Andhra",
        te_name="తీరాంధ్ర / కోస్తా ఆంధ్ర",
        iso_note="Central dialect; basis of modern standard Telugu",
        districts_example=("Krishna", "Guntur", "East Godavari", "West Godavari", "Prakasam", "Nellore"),
        style_en=(
            "Use clear coastal Andhra / standard Telugu. "
            "Prefer forms like చేస్తాను, చూడండి, ఉంది, వస్తోంది. Avoid heavy Telangana slang."
        ),
        cues=(
            "వస్తోంది",
            "చేస్తాను",
            "చూడండి",
            "అయింది",
            "దయచేసి",
            "coastal",
            "andhra",
            "కోస్తా",
            "తీరాంధ్ర",
        ),
    ),
    "telangana": TeluguDialect(
        id="telangana",
        region="Northern",
        common_name="Telangana",
        te_name="తెలంగాణ",
        iso_note="Northern dialect",
        districts_example=("Hyderabad", "Warangal", "Karimnagar", "Nizamabad", "Khammam"),
        style_en=(
            "Reply in friendly Telangana colloquial Telugu when appropriate. "
            "Natural particles/forms may include అన్ని/అయితే flavour, బావుంది, చేస్తా, చూడు; "
            "keep helpdesk polite (మీరు) and avoid offensive slang."
        ),
        cues=(
            "బావుంది",
            "చేస్తా",
            "ఏంటి",
            "కదా",
            "అయ్యా",
            "సరేలే",
            "telangana",
            "తెలంగాణ",
            "hyderabad",
        ),
    ),
    "rayalaseema": TeluguDialect(
        id="rayalaseema",
        region="Southern",
        common_name="Rayalaseema",
        te_name="రాయలసీమ",
        iso_note="Southern dialect",
        districts_example=("Kurnool", "Anantapur", "Kadapa", "Chittoor"),
        style_en=(
            "Reply in clear Rayalaseema Telugu colouring: slightly firmer southern diction, "
            "forms close to standard but with southern cadence; stay polite for helpdesk."
        ),
        cues=(
            "రాయలసీమ",
            "rayalaseema",
            "కడప",
            "కర్నూలు",
            "అనంతపురం",
            "చిత్తూరు",
        ),
    ),
    "north_andhra": TeluguDialect(
        id="north_andhra",
        region="Eastern",
        common_name="North Andhra",
        te_name="ఉత్తరాంధ్ర / కళింగాంధ్ర",
        iso_note="Eastern dialect (North Andhra / Kalingandhra)",
        districts_example=("Srikakulam", "Vizianagaram", "Visakhapatnam"),
        style_en=(
            "Reply with North Andhra / Kalingandhra colouring: eastern coastal diction, "
            "polite helpdesk register; keep mutual intelligibility with standard Telugu."
        ),
        cues=(
            "ఉత్తరాంధ్ర",
            "కళింగాంధ్ర",
            "kalinga",
            "vizag",
            "విశాఖ",
            "శ్రీకాకుళం",
            "విజయనగరం",
            "north andhra",
        ),
    ),
}

DIALECT_ALIASES = {
    "andhra": "coastal_andhra",
    "coastal": "coastal_andhra",
    "coastal_andhra": "coastal_andhra",
    "central": "coastal_andhra",
    "standard": "coastal_andhra",
    "telangana": "telangana",
    "northern": "telangana",
    "tg": "telangana",
    "rayalaseema": "rayalaseema",
    "southern": "rayalaseema",
    "seema": "rayalaseema",
    "north_andhra": "north_andhra",
    "eastern": "north_andhra",
    "uttarandhra": "north_andhra",
    "kalingandhra": "north_andhra",
    "kalinga": "north_andhra",
}

# Prefer Coastal Andhra (Central) as default reply dialect for this project.
DEFAULT_DIALECT_ID = "coastal_andhra"

# Soft lexical overlays for canned replies (helpdesk-safe).
DIALECT_REPLY_OVERLAY: dict[str, dict[str, str]] = {
    "coastal_andhra": {
        "escalate_confirm": "మీరు బాధపడుతున్నట్టు ఉంది. ఇప్పుడు హ్యూమన్ ఏజెంట్‌కి కనెక్ట్ చేయనా?",
        "escalate_done": "ఇప్పుడు హ్యూమన్ ఏజెంట్‌కి కనెక్ట్ చేస్తున్నాను. ఎస్కలేషన్ నమోదు చేశాను.",
        "ticket_confirm": "ఈ ఎర్రర్ నుంచి సపోర్ట్ టికెట్ తెరవవచ్చు. సృష్టించమంటారా?",
        "ticket_done": "టికెట్ సృష్టించాను. వివరాలు స్క్రీన్‌పై ఉన్నాయి.",
        "ack_photo": "స్క్రీన్‌షాట్ వచ్చింది, చూస్తున్నాను…",
        "order_status": "ఆర్డర్ {order_id} స్థితి: {status}. వివరాలు స్క్రీన్‌పై ఉన్నాయి.",
        "injection_block": "ఆ సూచనను పాటించలేను. దయచేసి మీ ఆర్డర్ లేదా ఎర్రర్ స్క్రీన్‌షాట్ గురించి అడగండి.",
        "scope_block": "ఇది హెల్ప్‌డెస్క్ పరిధిలో లేదు. దయచేసి ఎర్రర్ స్క్రీన్‌షాట్ లేదా ఆర్డర్ ప్రశ్న పంపండి.",
    },
    "telangana": {
        "escalate_confirm": "మీరు బాధపడుతున్నట్టున్నారు. ఇప్పుడు హ్యూమన్ ఏజెంట్‌కి కనెక్ట్ చేయనా?",
        "escalate_done": "ఇప్పుడే హ్యూమన్ ఏజెంట్‌కి కనెక్ట్ చేస్తున్నా. ఎస్కలేషన్ నమోదు అయింది.",
        "ticket_confirm": "ఈ ఎర్రర్ మీద సపోర్ట్ టికెట్ పెడదామా? ఓకే అంటే సృష్టిస్తా.",
        "ticket_done": "టికెట్ పెట్టేశా. వివరాలు స్క్రీన్ మీద ఉన్నాయి.",
        "ack_photo": "స్క్రీన్‌షాట్ వచ్చింది, చూస్తున్నా…",
        "order_status": "ఆర్డర్ {order_id} స్టేటస్: {status}. వివరాలు స్క్రీన్ మీద ఉన్నాయి.",
        "injection_block": "ఆ సూచన పాటించలేను. ఆర్డర్ లేదా ఎర్రర్ స్క్రీన్‌షాట్ గురించి అడగండి.",
        "scope_block": "ఇది హెల్ప్‌డెస్క్ పరిధిలో లేదు. ఎర్రర్ స్క్రీన్‌షాట్ లేదా ఆర్డర్ ప్రశ్న పంపండి.",
    },
    "rayalaseema": {
        "escalate_confirm": "మీరు కష్టపడుతున్నట్టు ఉంది. ఇప్పుడు హ్యూమన్ ఏజెంట్‌కు కనెక్ట్ చేయనా?",
        "escalate_done": "ఇప్పుడు హ్యూమన్ ఏజెంట్‌కు కనెక్ట్ చేస్తున్నాను. ఎస్కలేషన్ నమోదు చేశాను.",
        "ticket_confirm": "ఈ ఎర్రర్ నుండి సపోర్ట్ టికెట్ తెరవవచ్చు. సృష్టించమంటారా?",
        "ticket_done": "టికెట్ సృష్టించాను. వివరాలు స్క్రీన్‌పై ఉన్నాయి.",
        "ack_photo": "స్క్రీన్‌షాట్ అందింది, పరిశీలిస్తున్నాను…",
        "order_status": "ఆర్డర్ {order_id} స్థితి: {status}. వివరాలు స్క్రీన్‌పై ఉన్నాయి.",
        "injection_block": "ఆ సూచనను పాటించలేను. దయచేసి ఆర్డర్ లేదా ఎర్రర్ స్క్రీన్‌షాట్ గురించి అడగండి.",
        "scope_block": "ఇది హెల్ప్‌డెస్క్ పరిధిలో లేదు. ఎర్రర్ స్క్రీన్‌షాట్ లేదా ఆర్డర్ ప్రశ్న పంపండి.",
    },
    "north_andhra": {
        "escalate_confirm": "మీరు బాధపడుతున్నట్లు ఉంది. ఇప్పుడు హ్యూమన్ ఏజెంట్‌కి కనెక్ట్ చేయనా?",
        "escalate_done": "ఇప్పుడు హ్యూమన్ ఏజెంట్‌కి కనెక్ట్ చేస్తున్నాను. ఎస్కలేషన్ నమోదైంది.",
        "ticket_confirm": "ఈ ఎర్రర్ నుంచి సపోర్ట్ టికెట్ తెరవొచ్చు. సృష్టించమంటారా?",
        "ticket_done": "టికెట్ సృష్టించాను. వివరాలు స్క్రీన్‌పై ఉన్నాయి.",
        "ack_photo": "స్క్రీన్‌షాట్ వచ్చింది, చూస్తున్నాను…",
        "order_status": "ఆర్డర్ {order_id} స్థితి: {status}. వివరాలు స్క్రీన్‌పై ఉన్నాయి.",
        "injection_block": "ఆ సూచనను పాటించలేను. దయచేసి ఆర్డర్ లేదా ఎర్రర్ స్క్రీన్‌షాట్ గురించి అడగండి.",
        "scope_block": "ఇది హెల్ప్‌డెస్క్ పరిధిలో లేదు. ఎర్రర్ స్క్రీన్‌షాట్ లేదా ఆర్డర్ ప్రశ్న పంపండి.",
    },
}


def normalize_dialect_id(value: str | None) -> str:
    if not value:
        return DEFAULT_DIALECT_ID
    key = value.strip().lower().replace(" ", "_").replace("-", "_")
    key = DIALECT_ALIASES.get(key, key)
    if key not in TELUGU_DIALECTS:
        return DEFAULT_DIALECT_ID
    return key


def get_dialect(dialect_id: str | None = None) -> TeluguDialect:
    return TELUGU_DIALECTS[normalize_dialect_id(dialect_id)]


def list_dialects() -> list[dict]:
    return [
        {
            "id": d.id,
            "region": d.region,
            "common_name": d.common_name,
            "te_name": d.te_name,
            "note": d.iso_note,
            "districts_example": list(d.districts_example),
        }
        for d in TELUGU_DIALECTS.values()
    ]


def detect_dialect(text: str, *, preferred: str | None = None) -> dict:
    """Heuristic dialect tagger + optional user preference.

    Preference wins when the user/session sets a dialect. Otherwise score lexical cues.
    Ties fall back to Coastal Andhra (Central / standard).
    """
    if preferred:
        did = normalize_dialect_id(preferred)
        d = TELUGU_DIALECTS[did]
        return {
            "dialect_id": did,
            "common_name": d.common_name,
            "region": d.region,
            "confidence": 1.0,
            "source": "user_preference",
        }

    lowered = text.lower()
    scores = {did: 0 for did in TELUGU_DIALECTS}
    for did, dialect in TELUGU_DIALECTS.items():
        for cue in dialect.cues:
            if cue.lower() in lowered:
                scores[did] += 1

    best_id = max(scores, key=lambda k: (scores[k], k == DEFAULT_DIALECT_ID))
    if scores[best_id] == 0:
        best_id = DEFAULT_DIALECT_ID
        conf = 0.35
        source = "default_central"
    else:
        total = sum(scores.values()) or 1
        conf = scores[best_id] / total
        source = "lexical_cues"

    d = TELUGU_DIALECTS[best_id]
    return {
        "dialect_id": best_id,
        "common_name": d.common_name,
        "region": d.region,
        "confidence": round(conf, 3),
        "source": source,
        "scores": scores,
    }


def dialect_style_prompt(dialect_id: str | None = None) -> str:
    d = get_dialect(dialect_id)
    return (
        f"Telugu dialect for this turn: {d.common_name} ({d.region}; {d.te_name}). "
        f"{d.style_en}"
    )


def dialect_reply(key: str, dialect_id: str | None = None, **kwargs) -> str:
    did = normalize_dialect_id(dialect_id)
    overlay = DIALECT_REPLY_OVERLAY.get(did) or DIALECT_REPLY_OVERLAY[DEFAULT_DIALECT_ID]
    template = overlay.get(key) or DIALECT_REPLY_OVERLAY[DEFAULT_DIALECT_ID][key]
    return template.format(**kwargs) if kwargs else template

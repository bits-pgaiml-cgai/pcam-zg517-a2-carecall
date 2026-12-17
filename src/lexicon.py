"""District / regional slang and proverb seeds for CareCall.

Helpdesk policy: slang is used for detection + LLM colouring guidance.
Customer-facing canned replies stay polite; optional soft particles only.
Proverbs may be offered as on-screen cultural colour, not as factual claims.
"""

from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class SlangEntry:
    term: str
    meaning_en: str
    parent_id: str
    subdialect_ids: tuple[str, ...]
    example: str = ""
    register: str = "colloquial"  # colloquial | polite_particle | contact


@dataclass(frozen=True)
class ProverbEntry:
    text: str
    gloss_en: str
    parent_id: str
    subdialect_ids: tuple[str, ...]
    when_to_use: str


SLANG: tuple[SlangEntry, ...] = (
    # Godavari (Central coastal cluster) — te.wikipedia గోదావరి యాస
    SlangEntry("ఆయ్", "vocative / address particle", "coastal_andhra", ("godavari",), "ఆయ్, ఏమిటండి?", "polite_particle"),
    SlangEntry("అండి", "respectful address", "coastal_andhra", ("godavari", "guntur", "krishna"), "చెప్పండి అండి", "polite_particle"),
    SlangEntry("సెప్పేను", "I told (Godavari)", "coastal_andhra", ("godavari",), "నేను ముందే సెప్పేను", "colloquial"),
    SlangEntry("గోదారి", "Godavari river (local form)", "coastal_andhra", ("godavari",), "గోదారి పొంగింది", "colloquial"),
    SlangEntry("రేవు", "river bank / shore", "coastal_andhra", ("godavari",), "రేవు దగ్గర", "colloquial"),
    SlangEntry("లంక", "river island", "coastal_andhra", ("godavari",), "లంకలో ఉంది", "colloquial"),
    SlangEntry("డిబ్బ", "raised ground in lanka", "coastal_andhra", ("godavari",), "డిబ్బ మీద", "colloquial"),
    SlangEntry("ఎల్లొద్దు", "don’t go (Godavari colour)", "coastal_andhra", ("godavari",), "అటేపు ఎల్లొద్దంటే", "colloquial"),
    # Guntur / Krishna — standard-leaning particles
    SlangEntry("చూడండి", "please look (Central polite)", "coastal_andhra", ("guntur", "krishna"), "స్క్రీన్ చూడండి", "polite_particle"),
    SlangEntry("వస్తోంది", "is coming (Central)", "coastal_andhra", ("guntur", "krishna", "godavari"), "కోపం వస్తోంది", "colloquial"),
    # Telangana / Hyderabad
    SlangEntry("జేసిండ్రు", "they did (TG)", "telangana", ("hyderabad", "warangal", "karimnagar"), "కబ్జా జేసిండ్రు", "colloquial"),
    SlangEntry("కబ్జా", "encroachment (Urdu contact)", "telangana", ("hyderabad",), "ప్లాట్ కబ్జా", "contact"),
    SlangEntry("బాయి", "well (bavi→bayi)", "telangana", ("hyderabad", "warangal", "nalgonda"), "బాయి నీళ్లు", "colloquial"),
    SlangEntry("కైనీడ", "lamp shadow (vs క్రీనీడ)", "telangana", ("hyderabad", "medak"), "కైనీడలో", "colloquial"),
    SlangEntry("కదా", "tag question", "telangana", (), "అయింది కదా", "polite_particle"),
    SlangEntry("బావుంది", "it’s good/fine (TG)", "telangana", (), "బావుంది అన్ని", "colloquial"),
    SlangEntry("అన్ని", "discourse particle", "telangana", (), "చెప్పు అన్ని", "colloquial"),
    SlangEntry("పండుకుంటా", "I sleep (TG)", "telangana", (), "పండుకుంటా", "colloquial"),
    SlangEntry("గంజు", "market / bazaar (TG sense)", "telangana", ("hyderabad", "warangal"), "గంజులకు పోయిండా?", "colloquial"),
    # Rayalaseema / Nellore
    SlangEntry("రాయలసీమ", "region self-name", "rayalaseema", (), "రాయలసీమ నుంచి", "colloquial"),
    SlangEntry("సీమ", "Rayalaseema shorthand", "rayalaseema", ("kurnool", "kadapa", "anantapur"), "సీమ యాస", "colloquial"),
    # North Andhra
    SlangEntry("ఉత్తరాంధ్ర", "North Andhra self-name", "north_andhra", (), "ఉత్తరాంధ్ర యాస", "colloquial"),
    SlangEntry("కళింగాంధ్ర", "Kalingandhra", "north_andhra", ("srikakulam", "vizianagaram", "visakhapatnam"), "కళింగాంధ్ర", "colloquial"),
)

PROVERBS: tuple[ProverbEntry, ...] = (
    ProverbEntry(
        text="కొత్తంత పండగ లేదు — అల్లుడంత చుట్టము లేడు",
        gloss_en="No festival like the new-harvest feast; no relative like a son-in-law (Telangana harvest culture).",
        parent_id="telangana",
        subdialect_ids=("hyderabad", "warangal", "mahbubnagar"),
        when_to_use="Optional cultural colour on-screen; never as evidence for order facts.",
    ),
    ProverbEntry(
        text="ఆలస్యం అమృతం విషం",
        gloss_en="Delay turns nectar into poison — act promptly.",
        parent_id="coastal_andhra",
        subdialect_ids=("guntur", "krishna", "godavari"),
        when_to_use="Soft nudge when user delays confirming a ticket (screen only).",
    ),
    ProverbEntry(
        text="చెట్టు కింద నీడ — అబ్బాయి కింద ఆసరా",
        gloss_en="Shade under a tree; support under a good person (shared moral proverb).",
        parent_id="rayalaseema",
        subdialect_ids=("kurnool", "kadapa", "chittoor", "anantapur"),
        when_to_use="Optional empathy colour; not a factual claim.",
    ),
    ProverbEntry(
        text="ఊరు పొమ్మన్నా పొద్దు పొమ్మనదు",
        gloss_en="Even if the village says go, the sun won’t — persistence / inevitability.",
        parent_id="north_andhra",
        subdialect_ids=("visakhapatnam", "vizianagaram", "srikakulam"),
        when_to_use="Rare screen flavour; keep helpdesk tone serious for outages.",
    ),
    ProverbEntry(
        text="అన్నం పెట్టినవాడే దేవుడు",
        gloss_en="The one who feeds you is like God — gratitude / hospitality.",
        parent_id="coastal_andhra",
        subdialect_ids=("godavari",),
        when_to_use="Not for payment disputes; avoid blaming the user.",
    ),
)


def slang_for(
    parent_id: str | None = None,
    subdialect_id: str | None = None,
) -> list[SlangEntry]:
    rows = []
    for s in SLANG:
        if parent_id and s.parent_id != parent_id:
            continue
        if subdialect_id and s.subdialect_ids and subdialect_id not in s.subdialect_ids:
            continue
        rows.append(s)
    return rows


def proverbs_for(
    parent_id: str | None = None,
    subdialect_id: str | None = None,
) -> list[ProverbEntry]:
    rows = []
    for p in PROVERBS:
        if parent_id and p.parent_id != parent_id:
            continue
        if subdialect_id and p.subdialect_ids and subdialect_id not in p.subdialect_ids:
            continue
        rows.append(p)
    return rows


def score_lexicon_cues(text: str) -> dict:
    lowered = text.lower()
    dialect_scores = {
        "coastal_andhra": 0.0,
        "telangana": 0.0,
        "rayalaseema": 0.0,
        "north_andhra": 0.0,
    }
    sub_scores: dict[str, float] = {}
    hits: list[str] = []
    for s in SLANG:
        if s.term.lower() in lowered:
            hits.append(s.term)
            dialect_scores[s.parent_id] += 1.5
            for sid in s.subdialect_ids or ():
                sub_scores[sid] = sub_scores.get(sid, 0.0) + 1.5
    return {"dialect": dialect_scores, "subdialect": sub_scores, "hits": hits}


def lexicon_style_block(dialect_id: str | None, subdialect_id: str | None = None) -> str:
    slang = slang_for(dialect_id, subdialect_id)[:8]
    prover = proverbs_for(dialect_id, subdialect_id)[:2]
    lines = [
        "Regional lexicon guidance (detect in user speech; use lightly in replies):",
    ]
    if slang:
        for s in slang:
            lines.append(f"- Slang/particle «{s.term}» ≈ {s.meaning_en} [{s.register}]")
    else:
        lines.append("- No special slang seed for this slice; keep standard polite Telugu.")
    if prover:
        lines.append("Optional on-screen proverb (never as factual evidence):")
        for p in prover:
            lines.append(f"- «{p.text}» — {p.gloss_en}")
    return "\n".join(lines)


def soft_particles(dialect_id: str | None, subdialect_id: str | None = None) -> list[str]:
    return [
        s.term
        for s in slang_for(dialect_id, subdialect_id)
        if s.register == "polite_particle"
    ][:4]


def list_slang() -> list[dict]:
    return [
        {
            "term": s.term,
            "meaning_en": s.meaning_en,
            "parent_id": s.parent_id,
            "subdialect_ids": list(s.subdialect_ids),
            "example": s.example,
            "register": s.register,
        }
        for s in SLANG
    ]


def list_proverbs() -> list[dict]:
    return [
        {
            "text": p.text,
            "gloss_en": p.gloss_en,
            "parent_id": p.parent_id,
            "subdialect_ids": list(p.subdialect_ids),
            "when_to_use": p.when_to_use,
        }
        for p in PROVERBS
    ]

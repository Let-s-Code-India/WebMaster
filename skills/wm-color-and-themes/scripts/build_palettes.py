#!/usr/bin/env python3
"""Rebuild assets/palettes.json from the curated seeds below. Fails loudly if any palette fails contrast."""
import json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from palette_gen import make  # noqa: E402

# id, name, brand(h,c), neutral(h,c), accent(h,c), mood, suits, avoid, note
SEEDS = [
 ("vermilion-ink", "Vermilion Ink", (30, 0.165), (70, 0.008), (195, 0.07), "editorial, warm, confident", "magazines, restaurants, culture, portfolios", "tech dashboards needing a calm tone", "Use vermilion on one action per view; let ink and cream carry the page."),
 ("forest-ledger", "Forest Ledger", (155, 0.09), (140, 0.007), (75, 0.13), "grounded, trustworthy, quiet", "finance, sustainability, wellness, legal", "playful consumer brands", "Amber is a pin-prick accent: prices, badges, one highlight."),
 ("saffron-charcoal", "Saffron Charcoal", (68, 0.15), (60, 0.005), (20, 0.10), "warm, heritage, energetic", "food, commerce, festivals, Indian heritage brands", "medical or clinical contexts", "Charcoal text on cream, saffron for the single primary action, maroon for emphasis."),
 ("ultramarine-bone", "Ultramarine Bone", (264, 0.16), (85, 0.010), (38, 0.12), "precise, confident, human", "B2B tools, studios, education", "anything that needs to feel soft or organic", "Warm bone neutrals stop ultramarine from reading as a default SaaS blue."),
 ("oxblood-cream", "Oxblood Cream", (15, 0.11), (55, 0.011), (110, 0.08), "luxurious, mature, tactile", "boutiques, wine, hospitality, jewelry", "youth or budget brands", "Keep large areas cream; oxblood only for type and key buttons."),
 ("teal-atlas", "Teal Atlas", (195, 0.09), (200, 0.006), (40, 0.13), "clear, calm, modern", "travel, health tech, data products", "fast-food or high-urgency retail", "Terracotta accent adds warmth against cool slate."),
 ("clay-sage", "Clay and Sage", (45, 0.10), (100, 0.010), (145, 0.05), "earthy, gentle, crafted", "interiors, wellness, ceramics, slow food", "high-tech or security products", "Sage is a supporting surface colour, never a text colour."),
 ("graphite-citrus", "Graphite Citrus", (118, 0.14), (260, 0.005), (230, 0.05), "technical, sharp, restrained", "developer tools, automotive, hardware", "traditional or heritage brands", "Dark-first. Citrus occupies under 5% of any screen."),
 ("midnight-brass", "Midnight Brass", (85, 0.10), (262, 0.012), (240, 0.06), "premium, calm, serious", "fintech, private banking, watches, luxury services", "children's products", "Blue-black base; brass for rules, numerals and one button style."),
 ("mulberry-linen", "Mulberry Linen", (345, 0.085), (80, 0.009), (150, 0.05), "refined, expressive, soft but not pastel", "beauty, fashion, editorial commerce", "industrial or enterprise software", "Linen neutrals keep the mulberry deliberate rather than trendy."),
 ("slate-ember", "Slate Ember", (42, 0.16), (250, 0.010), (215, 0.07), "industrial, energetic, dependable", "engineering, logistics, energy, hardware shops", "spa or luxury contexts", "Cold slate with one hot action colour; avoid a second hot colour."),
 ("moss-bone", "Moss Bone", (130, 0.08), (95, 0.010), (45, 0.12), "organic, steady, practical", "outdoor, agriculture, craft, community projects", "finance dashboards", "Rust accent should appear in at most two places per page."),
 ("garnet-stone", "Garnet Stone", (6, 0.14), (30, 0.006), (90, 0.11), "formal, warm, assured", "education, law, heritage, institutions", "playful startups", "Gold is for small details: rules, icons, numerals."),
 ("deep-sea-sand", "Deep Sea Sand", (235, 0.09), (85, 0.012), (25, 0.15), "coastal, hospitable, stable", "real estate, hospitality, marine, travel", "gaming or neon-adjacent brands", "Sand is the page; deep sea blue is type and primary action; coral is a rare highlight."),
 ("newsprint-signal", "Newsprint Signal", (27, 0.20), (95, 0.004), (260, 0.04), "stark, editorial, direct", "portfolios, publications, brutalist and manifesto sites", "soft wellness brands", "Near-monochrome page; the signal red covers 5% of area at most."),
]

out = {"generated_by": "scripts/build_palettes.py", "contrast_standard": "WCAG 2.x text 4.5:1 (7:1 for body text), UI borders 3:1",
       "how_to_use": "Copy light/dark tokens into CSS variables. Do not add extra hues. Use brand on at most one primary action per view.",
       "palettes": []}
bad = []
for pid, name, b, n, a, mood, suits, avoid, note in SEEDS:
    p = make(name, b[0], b[1], n[0], n[1], a[0], a[1])
    p.update({"id": pid, "mood": mood, "suits": suits, "avoid_for": avoid, "usage_note": note})
    if not p["all_checks_pass"]:
        bad.append((pid, p["failed"]))
    # keep file compact: drop verbose checks, keep summary
    p["checks_summary"] = {"total": len(p["checks"]), "passed": sum(c["pass"] for c in p["checks"]),
                           "min_text_ratio": min(c["ratio"] for c in p["checks"] if "text" in c["name"] or "label" in c["name"] or "link" in c["name"])}
    del p["checks"]
    out["palettes"].append(p)
path = os.path.join(HERE, "..", "assets", "palettes.json")
with open(path, "w") as f:
    json.dump(out, f, indent=1)
for p in out["palettes"]:
    L, D = p["light"], p["dark"]
    print(f"{p['id']:<18} light bg {L['bg']} text {L['text']} brand {L['brand']} accent {L['accent']} | dark bg {D['bg']} brand {D['brand']} | min text {p['checks_summary']['min_text_ratio']}")
if bad:
    print("FAILED:", bad); sys.exit(1)
print(f"OK: {len(out['palettes'])} palettes verified -> assets/palettes.json")

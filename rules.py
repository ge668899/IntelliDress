"""
Recommendation rules & scoring with style-aware (mood) color logic.
"""
from __future__ import annotations
from typing import List, Dict, Tuple
from models import Garment, WeatherProfile

PALETTES = {
    "minimalist": {"base": ["black","white","grey","navy"], "avoid": ["red","orange","yellow","green","pink","purple"], "allow_strong_contrast": False},
    "street":     {"base": ["black","white","red","blue","khaki"], "avoid": ["neon"], "allow_strong_contrast": True},
    "natural":    {"base": ["khaki","beige","olive","green","brown","cream","white"], "avoid": ["neon","purple","pink"], "allow_strong_contrast": False},
    "warm":       {"base": ["brown","beige","orange","maroon","red","cream","white"], "avoid": ["blue","navy","grey"], "allow_strong_contrast": False},
    "cool":       {"base": ["blue","navy","grey","black","white"], "avoid": ["orange","red","brown"], "allow_strong_contrast": False},
}

def target_warmth(temp_c: float) -> int:
    if temp_c <= 5:   return 5
    if temp_c <= 12:  return 4
    if temp_c <= 18:  return 3
    if temp_c <= 24:  return 2
    return 1

def _season_ok(g: Garment, season: str) -> bool:
    return (not g.seasons) or ("all" in g.seasons) or (season in g.seasons)

def score_garment(g: Garment, tgt: int, wp: WeatherProfile) -> int:
    s = 0
    s += max(0, 4 - abs(g.warmth - tgt))
    if wp.rain and g.waterproof: s += 2
    if wp.wind_kmh >= 25 and g.windproof: s += 1
    occ_target = {'casual':2,'sport':2,'work':3,'formal':5}.get(wp.occasion.lower(), 2)
    s += max(0, 3 - abs(g.formality - occ_target))
    return s

def _color_penalty(colors: List[str], style: str) -> int:
    prefs = PALETTES.get(style, PALETTES["minimalist"])
    base, avoid = prefs.get("base", []), prefs.get("avoid", [])
    penalty = 0
    for c in colors:
        if c in avoid:
            penalty += 1
    if all(c in base for c in colors if c not in ("neutral",)):
        penalty = max(0, penalty - 1)
    if not prefs.get("allow_strong_contrast", False):
        non_neutral = [c for c in colors if c not in ("black","white","grey","neutral")]
        if len(non_neutral) >= 2 and len(set(non_neutral)) == 1:
            penalty += 1
    return penalty

def recommend_outfit(items: List[Dict], wp: WeatherProfile, style: str = "minimalist"
                    ) -> Tuple[List[Garment], Dict]:
    # Convert dicts to Garment objects; skip invalid ones to prevent crashes
    gs = []
    for it in items:
        try:
            g = Garment(**it)
            g.validate()
            gs.append(g)
        except Exception:
        # Skip invalid or incomplete entries
            continue

    # If everything is invalid, return a clear reason instead of crashing
    if not gs:
        return [], {"reason": "No valid garments in wardrobe (data invalid). Please check item fields."}


    season = wp.season_name()
    pool = [g for g in gs if _season_ok(g, season)]

    tops      = [g for g in pool if g.category == "top"]
    bottoms   = [g for g in pool if g.category == "bottom"]
    outers    = [g for g in pool if g.category == "outerwear"]
    shoes     = [g for g in pool if g.category == "footwear"]
    accs      = [g for g in pool if g.category == "accessory"]

    if not tops or not bottoms or not shoes:
        return [], {"reason": "Missing essential categories(top/bottom/footwear)"}

    tgt = target_warmth(wp.temp_c)
    pick_top    = max(tops,    key=lambda g: score_garment(g, tgt, wp))
    pick_bottom = max(bottoms, key=lambda g: score_garment(g, tgt, wp))
    pick_shoes  = max(shoes,   key=lambda g: score_garment(g, tgt, wp))

    outfit = [pick_top, pick_bottom, pick_shoes]

    need_outer = (tgt >= 3) or wp.rain or (wp.wind_kmh >= 25)
    if outers and need_outer:
        pick_outer = max(outers, key=lambda g: score_garment(g, tgt, wp))
        outfit.append(pick_outer)

    if accs:
        pick_acc = max(accs, key=lambda g: score_garment(g, tgt, wp))
        if score_garment(pick_acc, tgt, wp) >= 2:
            outfit.append(pick_acc)

    penalty = _color_penalty([g.color for g in outfit], style=style)
    tip = None
    if penalty and len(tops) >= 2:
        alt_tops = sorted(tops, key=lambda g: score_garment(g, tgt, wp), reverse=True)
        for cand in alt_tops:
            if cand is pick_top: continue
            new_colors = [cand.color, pick_bottom.color, pick_shoes.color]
            if need_outer: new_colors.append(outfit[-1].color)
            if _color_penalty(new_colors, style=style) < penalty:
                outfit[0] = cand
                tip = f"Palette Tip: Change top to {cand.name} to better match the {style} style"
                break

    detail = {"tgt_warmth": tgt, "color_match_score": penalty, "occasion": wp.occasion, "style": style}
    if tip: detail["tip"] = tip
    return outfit, detail

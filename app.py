"""
CLI entrypoint with style (mood) selection + style memory.
Run:  python3 app.py
"""

from models import Garment, WeatherProfile
from storage import load_wardrobe, save_wardrobe
from climate import estimate_by_city_month
from rules import recommend_outfit, PALETTES, target_warmth, score_garment
from config import load_config, save_config


def _next_id(items):
    if not items:
        return 1
    return max([it["id"] for it in items]) + 1


def _input_int(prompt, default=None, lo=None, hi=None):
    while True:
        raw = input(prompt).strip()
        if raw == "":
            if default is not None:
                val = default
            else:
                print("Please enter an integer.")
                continue
        else:
            try:
                val = int(raw)
            except ValueError:
                print("Please enter an integer.")
                continue
        if lo is not None and val < lo:
            print("Must be≥{}".format(lo))
            continue
        if hi is not None and val > hi:
            print("Must be≤{}".format(hi))
            continue
        return val


def _input_bool(prompt, default=False):
    raw = input(prompt).strip().lower()
    if raw == "":
        return default
    return raw in ("y", "yes", "true", "1")


def add_garment(items):
    print("\n=== New clothing added ===")
    name = input("Name: ").strip()
    category = input("Category[top/bottom/outerwear/footwear/accessory]: ").strip()
    material = input("Material: ").strip()
    warmth = _input_int("Warmth(1-5) [default 3]: ", default=3, lo=1, hi=5)
    waterproof = _input_bool("Waterproof? (y/N): ")
    windproof = _input_bool("Windproof? (y/N): ")
    formality = _input_int("Formality(1-5) [default 3]: ", default=3, lo=1, hi=5)
    color = input("Color[black/white/grey/neutral/other]: ").strip()
    if color == "":
        color = "neutral"
    tags_input = input("table(Separated by commas, can be blank): ").strip()
    if tags_input:
        tags = [t.strip() for t in tags_input.split(",")]
    else:
        tags = []
    seasons_input = input("Seasons[summer/autumn/winter/spring/all] (Separated by commas, can be blank): ").strip()
    if seasons_input:
        seasons = [s.strip() for s in seasons_input.split(",")]
    else:
        seasons = []

    g = Garment(
        id=_next_id(items),
        name=name,
        category=category,
        material=material,
        warmth=warmth,
        waterproof=waterproof,
        windproof=windproof,
        formality=formality,
        color=color,
        tags=tags,
        seasons=seasons
    )

    try:
        g.validate()
    except ValueError as e:
        print("Invalid input：", e)
        return

    items.append(g.to_dict())
    print("Added：#{} {}".format(g.id, g.name))


def list_wardrobe(items):
    print("\n=== Wardrobe List ===")
    if not items:
        print("No items in the wardrobe yet 👕👗")
        return

    print("# | category | name | warmth | formality | color | features | seasons")
    print("--|-----------|----------------|---------|-----------|--------|-----------|----------------")

    for idx, g in enumerate(items, 1):
        category = g.get("category", "-")
        name = g.get("name", "-")
        warmth = g.get("warmth", "-")
        formality = g.get("formality", "-")
        color = g.get("color", "-")
        seasons = g.get("seasons", [])
        waterproof = bool(g.get("waterproof", False))
        windproof = bool(g.get("windproof", False))

        features = []
        if waterproof:
            features.append("💧")
        if windproof:
            features.append("🌬️")
        feature_str = " ".join(features) if features else "-"

        print("{} | {} | {} | warm {} | F{} | {} | {} | {}".format(
            idx, category, name, warmth, formality, color, feature_str, ",".join(seasons)
        ))

    print("---------------------------------------------------------------\n")


def plan_outfit(items):
    from math import isfinite

    print("\n=== Today's Outfit Recommendation ===")
    city = input("City(e.g., Sydney/Italy/Beijing/上海, etc): ").strip()
    if city == "":
        city = "Sydney"
    month_raw = input("Month(1-12) [default 1]: ").strip()
    if month_raw.isdigit() and 1 <= int(month_raw) <= 12:
        month = int(month_raw)
    else:
        month = 1


    mode = input("Weather mode: 1-Estimate by city(offline)  2-Manual input [default 1]: ").strip()
    if mode == "":
        mode = "1"

    if mode == "1":
        from climate import estimate_by_city_month, supported_city_names
        while True:
            try:
                temp_c, rain = estimate_by_city_month(city, month)
                break
            except (ValueError, IndexError) as e:
                print("[X] {}".format(e))
                print("Available cities:", ", ".join(supported_city_names()))
                new_city = input("Please re-enter the city (or press Enter to keep current): ").strip()
                if new_city:
                    city = new_city
                new_month = input("Re-enter month 1-12 (or Enter to keep {}): ".format(month)).strip()
                if new_month.isdigit() and 1 <= int(new_month) <= 12:
                    month = int(new_month)
        wind = 15


    else:
        while True:
            try:
                t = float(input("Current temperature(°C): ").strip())
                if not isfinite(t):
                    raise ValueError
                temp_c = t
                break
            except ValueError:
                print("Please enter a numeric temperature.")
        rain_ans = input("Is it raining? (y/N): ").strip().lower()
        if rain_ans == "":
            rain_ans = "n"
        rain = rain_ans in ("y", "yes", "1", "true")
        wind_raw = input("Wind speed(km/h) [default 10]: ").strip()
        if wind_raw.isdigit():
            wind = int(wind_raw)
        else:
            wind = 10

    occasion = input("Occasion[casual/work/formal/sport] [default casual]: ").strip().lower()
    if occasion == "":
        occasion = "casual"

    cfg = load_config()
    last_style = cfg.get("default_style", "minimalist")
    print("\n👗 Hello! The style you chose last time was '{}'".format(last_style))
    use_last = input("Continue with yesterday's style?(Y/n): ").strip().lower()
    if use_last == "" or use_last == "y":
        style = last_style
        print("Alright~ Continuing with the '{}' style".format(style))
    else:
        print("\nWant to change your style today? Pick one👇")
        print(" 1️⃣ Minimalist  2️⃣ Street  3️⃣ Natural  4️⃣ Cute  5️⃣ Cool")
        num = input("Please enter the number [default 1]: ").strip()
        if num == "":
            num = "1"
        style_map = {"1": "minimalist", "2": "street", "3": "natural", "4": "warm", "5": "cool"}
        style = style_map.get(num, "minimalist")
        cfg["default_style"] = style
        save_config(cfg)

# === Create WeatherProfile ===
    wp = WeatherProfile(
    city=city,
    month=month,
    temp_c=temp_c,
    rain=rain,
    wind_kmh=wind,
    occasion=occasion,
)

    outfit, detail = recommend_outfit(items, wp, style=style)
    if not outfit:
        print("Failed to generate outfit：", detail.get("reason", "Unknown reason"))
        return

    print("\nCity:{} Month:{} Temp:{:.1f}°C Rain:{} Wind:{}km/h Occasion:{}".format(
        city, month, wp.temp_c, "Y" if wp.rain else "N", wp.wind_kmh, occasion))
    print("Style: {}  Target Warmth: {}  Color Match Score: {}".format(
        style,
        detail.get("tgt_warmth", "?"),
        detail.get("color_match_score", "?")
    ))



    print("\nRecommended Outfit: ")
    for g in outfit:
        flags = []
        if g.waterproof:
            flags.append("Wtr")
        if g.windproof:
            flags.append("Wnd")
        flag_str = " ".join(flags)
        print("- {} {} (warm {}, {}F{}, {})".format(
            g.category, g.name, g.warmth, flag_str + " " if flag_str else "", g.formality, g.color))

    # ====== Interpretable output ======
    def _split_dayparts(base_temp):
        if base_temp <= 12:
            m_delta, e_delta = 4, 3
        elif base_temp <= 22:
            m_delta, e_delta = 3, 2
        else:
            m_delta, e_delta = 2, 2
        return {
            "morning": max(-20.0, base_temp - m_delta),
            "noon": float(base_temp),
            "evening": max(-20.0, base_temp - e_delta)
        }

    def _feel(t, w, r):
        if t <= 0:
            desc = "Bitterly cold, feels piercing"  #寒气逼人，体感刺骨
        elif t <= 5:
            desc = "Very cold, easy to shiver" #非常寒冷，容易打颤
        elif t <= 10:
            desc = "Chilly and cold, needs a heavy coat" #清冷偏寒，需要厚外套
        elif t <= 15:
            desc = "Mildly cool, comfortable with a light jacket" #微风略凉，轻便外套更舒适
        elif t <= 20:
            desc = "Cool and comfortable, pleasant for activities" #凉爽舒适，活动体感友好
        elif t <= 25:
            desc = "Warm and pleasant, light clothing recommended" #温暖宜人，轻装为主
        elif t <= 30:
            desc = "A bit hot, short sleeves are suitable" #偏热，短袖更合适
        else:
            desc = "Hot and humid, mind sun protection and hydration" #闷热炎暑，注意防晒补水
        if r:
            desc += ", Air is humid"
        if w >= 30:
            desc += ", Feels very windy"
        elif w >= 15:
            desc += ", Noticeable wind"
        elif w <= 5:
            desc += ", Almost no wind"
        return desc

    # === Morning/Noon/Evening Feels Like ===
    dayparts = _split_dayparts(wp.temp_c)
    tw = {}
    feel = {}
    for k, v in dayparts.items():
        tw[k] = target_warmth(v)
        feel[k] = _feel(v, wp.wind_kmh, wp.rain)

    print("\n— Morning/Noon/Evening Temp Gaps & Feel —")
    labels = {"morning": "Morning", "noon": "Noon", "evening": "Evening"}
    for k in ("morning", "noon", "evening"):
        print("{}：{:.1f}°C｜Feels: {}｜Target Warmth {}".format(labels[k], dayparts[k], feel[k], tw[k]))
    if abs(tw["morning"] - tw["noon"]) >= 1 or abs(tw["evening"] - tw["noon"]) >= 1:
        print("Tip: Significant feel difference between morning/evening and noon. Layering / removable jacket recommended.")

    # === summary ===
    #  avoid detail Missing Field Report" KeyError
    tgt = detail.get("tgt_warmth", target_warmth(wp.temp_c))
    cms = detail.get("color_match_score", 1)

    summary = []
    if tgt >= 4:
        summary.append("It's cold today, recommend extra warmth")
    elif tgt == 3:
        summary.append("It's cool today, light layers are suitable")
    elif tgt == 2:
        summary.append("It's comfortable today, a light jacket is enough")
    else:
        summary.append("It's warm today, dress lightly")

    if wp.rain:
        summary.append("It's raining, prioritize waterproof items")
    if wp.wind_kmh >= 25:
        summary.append("It's windy, add windproof items")

    if cms == 0:
        summary.append("Color palette matches the {} style, overall coordination is good.".format(style))
    else:
        summary.append("Color palette has room for improvement")

    print("— summary: {}".format(";".join(summary)))



    # === Justification ===
    print("\n—— Justification —————————————————————————")
    # 1) Temperature → Target warmth
    print(
        "- Temperature {:.1f}°C → Target warmth level {} (Rule: ≤5→5, 6–12→4, 13–18→3, 19–24→2, ≥25→1)".format(
            wp.temp_c, detail["tgt_warmth"]
        )
    )

    # 2) Rain / Wind
    if wp.rain:
        has_wtr = any(getattr(g, "waterproof", False) for g in outfit)
        print(
            "- Weather: Rainy → {}".format(
                "Waterproof item selected ✅" if has_wtr else "Consider adding a waterproof outer layer ⚠️"
            )
        )
    else:
        print("- Weather: No rain → Waterproof not required")

    if wp.wind_kmh >= 25:
        has_wnd = any(getattr(g, "windproof", False) for g in outfit)
        print(
            "- Wind: {} km/h (strong) → {}".format(
                wp.wind_kmh,
                "Windproof item selected ✅" if has_wnd else "Consider adding a windproof layer ⚠️"
            )
        )
    else:
        print("- Wind: {} km/h (mild)".format(wp.wind_kmh))

    # 3) Occasion → Formality
    occ_map = {"casual": 2, "sport": 2, "work": 3, "formal": 5}
    occ_tgt = occ_map.get(wp.occasion.lower(), 2)
    fvals = [g.formality for g in outfit]
    print(
        "- Occasion: {} → Target formality ≈ {}; Current F-values = {} (closer is better)".format(
            wp.occasion, occ_tgt, fvals
        )
    )

    # 4) Style palette → Color coordination
    palette = PALETTES.get(style, {})
    base = palette.get("base", [])
    avoid = palette.get("avoid", [])
    colors = [g.color for g in outfit]
    in_base = [c for c in colors if c in base]
    in_avoid = [c for c in colors if c in avoid]
    print("- Style: {}; Colors = {}".format(style, colors))
    print("  · Base colors matched: {}".format(in_base if in_base else "None"))
    print("  · Avoided colors used: {}".format(in_avoid if in_avoid else "None"))
    print("  · Color match score: {} (lower is better)".format(detail["color_match_score"]))



    print("- Item Score (Higher = better match for today's weather/occasion): ")
    for g in outfit:
        sc = score_garment(g, detail["tgt_warmth"], wp)
        tags = []
        if g.waterproof:
            tags.append("Waterproof")
        if g.windproof:
            tags.append("Windproof")
        tag_str = ""
        if tags:
            tag_str = ";Features:" + ",".join(tags)
        print("  · {}: {} → Score {} Warmth {}, F{},{}{})".format(
            g.category, g.name, sc, g.warmth, g.formality, g.color, tag_str))


def delete_item(items):
    if not items:
        print("Wardrobe is empty.")
        return
    try:
        gid = int(input("Enter ID to delete: ").strip())
    except ValueError:
        print("Please enter a numeric ID.")
        return
    before = len(items)
    new_items = []
    for it in items:
        if it["id"] != gid:
            new_items.append(it)
    items[:] = new_items
    if len(items) < before:
        print("Deleted.")
    else:
        print("ID not found.")


def main():
    items = load_wardrobe()
    while True:
        print("\n=== Wardrobe CLI ===")
        print("[1] New clothing added  [2] List Wardrobe  [3] Plan Outfit  [4] Delete Item  [5] Save  [0] Exit")
        op = input("> ").strip()
        if op == "1":
            add_garment(items)
        elif op == "2":
            list_wardrobe(items)
        elif op == "3":
            plan_outfit(items)
        elif op == "4":
            delete_item(items)
        elif op == "5":
            save_wardrobe(items)
            print("Saved.")
        elif op == "0":
            save_wardrobe(items)
            print("Goodbye!")
            break
        else:
            print("Invalid option.")


if __name__ == "__main__":
    main()

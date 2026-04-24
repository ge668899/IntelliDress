"""
JSON storage layer, supports safe read/write and corruption recovery.
"""
import json
import os
import shutil

DATA_FILE = "wardrobe.json"

def load_wardrobe():
    """
    Reads wardrobe.json:
    - Not exist: Create empty file [] and return []
    - Corrupted content: Backup to .bak, rewrite as empty [],return []
    - Content is not a list: Also rewrite as empty [],return []
    """
    if not os.path.exists(DATA_FILE):
        f = open(DATA_FILE, "w", encoding="utf-8")
        f.write("[]")
        f.close()
        return []

    try:
        f = open(DATA_FILE, "r", encoding="utf-8")
        text = f.read()
        f.close()
        obj = json.loads(text)

        if isinstance(obj, list):
            return obj
        # Reset if structure is incorrect
        f = open(DATA_FILE, "w", encoding="utf-8")
        f.write("[]")
        f.close()
        return []

    except json.JSONDecodeError:
        # JSON content is corrupted: first backup, then rebuild
        try:
            shutil.copy(DATA_FILE, DATA_FILE + ".bak")
        except Exception:
            pass
        f = open(DATA_FILE, "w", encoding="utf-8")
        f.write("[]")
        f.close()
        return []

def save_wardrobe(items):
    """Save wardrobe data to JSON file"""
    f = open(DATA_FILE, "w", encoding="utf-8")
    f.write(json.dumps(items, ensure_ascii=False, indent=2))
    f.close()

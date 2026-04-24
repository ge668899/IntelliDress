"""
Configuration file management module
Responsible for reading and saving config.json 
Automatically creates default config if the file does not exist.
"""

import json
import os

CONFIG_FILE = "config.json"

# === Default Configuration Content ===
DEFAULT_CONFIG = {
    "default_style": "minimalist",
    "temperature_unit": "C",
    "language": "zh",
    "theme": "light",
    "last_city": "Sydney",
    "last_mode": "1",
    "version": "1.0"
}


def load_config():
    """Load config file, create default file if it does not exist"""
    if not os.path.exists(CONFIG_FILE):
        print("[i] Config file not found, creating default config.json ...")
        save_config(DEFAULT_CONFIG)
        return DEFAULT_CONFIG

    try:
        with open(CONFIG_FILE, "r", encoding="utf-8") as f:
            data = json.load(f)

        # Auto-populate missing fields if the file is incomplete
        updated = False
        for key, val in DEFAULT_CONFIG.items():
            if key not in data:
                data[key] = val
                updated = True

        if updated:
            save_config(data)
        return data

    except Exception as e:
        print(f"[!] Failed to read config file: {e}")
        print("[!] Continuing with default configuration.")
        return DEFAULT_CONFIG.copy()


def save_config(cfg):
    """Save configuration to config.json"""
    try:
        with open(CONFIG_FILE, "w", encoding="utf-8") as f:
            json.dump(cfg, f, indent=4, ensure_ascii=False)
        print("[✔] Configuration saved.")
    except Exception as e:
        print(f"[!] Failed to save configuration: {e}")

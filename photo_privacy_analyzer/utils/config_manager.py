import os
import json

from utils.logger import get_logger

log = get_logger()

CONFIG_PATH = os.path.join(
    os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "config.json"
)

DEFAULT_CONFIG = {
    "language": "en",
    "last_image_path": None,
}


def load_config():
    try:
        if os.path.isfile(CONFIG_PATH):
            with open(CONFIG_PATH, "r", encoding="utf-8") as f:
                cfg = json.load(f)
                if isinstance(cfg, dict):
                    merged = dict(DEFAULT_CONFIG)
                    merged.update(cfg)
                    return merged
                log.warning("config.json does not contain a JSON object; using defaults.")
        return dict(DEFAULT_CONFIG)
    except (OSError, json.JSONDecodeError) as exc:
        log.error("Failed to load config.json (%s); using defaults.", exc)
        return dict(DEFAULT_CONFIG)
    except Exception as exc:
        log.exception("Unexpected error loading config.json: %s", exc)
        return dict(DEFAULT_CONFIG)


def save_config(cfg):
    try:
        with open(CONFIG_PATH, "w", encoding="utf-8") as f:
            json.dump(cfg, f, ensure_ascii=False, indent=2)
        return True
    except OSError as exc:
        log.error("Failed to save config.json: %s", exc)
        return False
    except Exception as exc:
        log.exception("Unexpected error saving config.json: %s", exc)
        return False


def get_value(key, default=None):
    cfg = load_config()
    return cfg.get(key, default)


def set_value(key, value):
    cfg = load_config()
    cfg[key] = value
    return save_config(cfg)


def load_last_language(valid_codes):
    code = get_value("language", "en")
    return code if code in valid_codes else "en"


def save_last_language(code):
    set_value("language", code)


def load_last_image_path():
    """Return the path of the last opened image, or None if unset/invalid."""
    path = get_value("last_image_path", None)
    if path and isinstance(path, str) and os.path.isfile(path):
        return path
    return None


def save_last_image_path(path):
    set_value("last_image_path", path)


def clear_last_image_path():
    set_value("last_image_path", None)

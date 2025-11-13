import json
import os

CONFIG_PATH = os.path.join(os.path.dirname(__file__), 'camera_config.json')


def read_default_camera():
    try:
        if os.path.exists(CONFIG_PATH):
            with open(CONFIG_PATH, 'r', encoding='utf-8') as f:
                data = json.load(f)
                return int(data.get('default_camera')) if data.get('default_camera') is not None else None
    except Exception:
        return None


def write_default_camera(index):
    try:
        with open(CONFIG_PATH, 'w', encoding='utf-8') as f:
            json.dump({'default_camera': int(index)}, f)
            return True
    except Exception:
        return False

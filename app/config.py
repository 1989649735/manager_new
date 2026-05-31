import os
import sys
import json


def _get_base_dir():
    if getattr(sys, "frozen", False):
        return os.path.dirname(sys.executable)
    return os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


class Config:
    _instance = None
    _initialized = False

    _config_file = None
    enable_validation = False
    enable_topmost = False
    theme = "light"

    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
        return cls._instance

    @classmethod
    def init(cls):
        if cls._initialized:
            return

        appdata = cls.get_appdata_dir()
        os.makedirs(appdata, exist_ok=True)
        cls._config_file = os.path.join(appdata, "config.json")
        cls.load()

        cls._initialized = True

    @classmethod
    def get_appdata_dir(cls):
        base = os.environ.get("APPDATA", os.path.expanduser("~"))
        return os.path.join(base, "ClassViolationSystem")

    @classmethod
    def get_db_path(cls):
        data_dir = os.path.join(_get_base_dir(), "data")
        os.makedirs(data_dir, exist_ok=True)
        return os.path.join(data_dir, "class_violation.db")

    @classmethod
    def load(cls):
        if cls._config_file and os.path.exists(cls._config_file):
            try:
                with open(cls._config_file, "r", encoding="utf-8") as f:
                    data = json.load(f)
                cls.enable_validation = data.get("enable_validation", False)
                cls.enable_topmost = data.get("enable_topmost", False)
                cls.theme = data.get("theme", "light")
            except (json.JSONDecodeError, IOError):
                pass

    @classmethod
    def save(cls):
        if cls._config_file:
            data = {
                "enable_validation": cls.enable_validation,
                "enable_topmost": cls.enable_topmost,
                "theme": cls.theme,
            }
            try:
                with open(cls._config_file, "w", encoding="utf-8") as f:
                    json.dump(data, f, indent=2, ensure_ascii=False)
            except IOError:
                pass

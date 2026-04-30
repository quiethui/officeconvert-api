import os
from pathlib import Path

from dotenv import load_dotenv


ENV_CONFIG = {
    'LOG_DIR': ('FILE_CONVERTER_LOG_DIR', 'logs', str),
    'LOG_LEVEL': ('FILE_CONVERTER_LOG_LEVEL', 'INFO', lambda value: str(value).upper()),
    'DEFAULT_OUTPUT_DIR': ('FILE_CONVERTER_DEFAULT_OUTPUT_DIR', '/result', str),
    'WATERMARK_PATH': ('FILE_CONVERTER_WATERMARK_PATH', 'static/water.png', str),
    'SOFFICE_PATH': ('SOFFICE_PATH', None, lambda value: value),
    'PPT_TIMEOUT_SECONDS': ('FILE_CONVERTER_PPT_TIMEOUT', '1200', int),
    'UNOCONV_TIMEOUT_SECONDS': ('FILE_CONVERTER_UNOCONV_TIMEOUT', '300', int),
}


def int_env(name, default):
    try:
        return int(os.environ.get(name, default))
    except (TypeError, ValueError):
        return int(default)


class Config:
    JSON_AS_ASCII = False
    LOG_DIR = os.environ.get('FILE_CONVERTER_LOG_DIR', 'logs')
    LOG_LEVEL = os.environ.get('FILE_CONVERTER_LOG_LEVEL', 'INFO').upper()
    DEFAULT_OUTPUT_DIR = os.environ.get('FILE_CONVERTER_DEFAULT_OUTPUT_DIR', '/result')
    WATERMARK_PATH = os.environ.get('FILE_CONVERTER_WATERMARK_PATH', 'static/water.png')
    SOFFICE_PATH = os.environ.get('SOFFICE_PATH')
    PPT_TIMEOUT_SECONDS = int_env('FILE_CONVERTER_PPT_TIMEOUT', '1200')
    UNOCONV_TIMEOUT_SECONDS = int_env('FILE_CONVERTER_UNOCONV_TIMEOUT', '300')


def load_dotenv_file(dotenv_path=None, override=False):
    path = resolve_dotenv_path(dotenv_path)
    if not path:
        return

    load_dotenv(dotenv_path=path, override=override)


def resolve_dotenv_path(dotenv_path=None):
    if dotenv_path:
        path = Path(dotenv_path)
        return path if path.exists() else None

    candidates = [
        Path.cwd() / '.env',
        Path(__file__).resolve().parent.parent / '.env',
    ]
    for candidate in candidates:
        if candidate.exists():
            return candidate
    return None


def load_env_config(app):
    for config_key, (env_key, default, cast) in ENV_CONFIG.items():
        raw_value = os.environ.get(env_key, default)
        try:
            app.config[config_key] = cast(raw_value)
        except (TypeError, ValueError):
            app.config[config_key] = cast(default)

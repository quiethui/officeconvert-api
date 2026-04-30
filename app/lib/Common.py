import hashlib
import json
import os
import secrets
from pathlib import Path

from flask import Response, current_app, request


class ValidationError(ValueError):
    """Raised when request paths are outside the configured workspace."""


def check_param(params, check):
    if params is None:
        return '参数为空，请检查'
    if not isinstance(params, dict):
        return '参数格式错误，请使用JSON对象'

    for key in check:
        if key not in params:
            return check[key]
        if params[key] is None:
            return check[key]
        if isinstance(params[key], str) and params[key].strip() == '':
            return check[key]


def get_json_params():
    params = request.get_json(silent=True)
    if params is None:
        return None
    if not isinstance(params, dict):
        return params
    return params.copy()


def with_default_output_dir(params):
    if not isinstance(params, dict):
        return params
    normalized = params.copy()
    if not normalized.get('out_path'):
        default_output_dir = current_app.config.get('DEFAULT_OUTPUT_DIR', '/result')
        if normalized.get('path'):
            base_dir = get_base_dir(normalized)
            input_file = make_full_path(base_dir, normalized['path'])
            normalized['out_path'] = join_response_path(default_output_dir, file_md5(input_file))
        else:
            normalized['out_path'] = default_output_dir
    return normalized


def file_md5(path):
    digest = hashlib.md5()
    with open(path, 'rb') as file:
        for chunk in iter(lambda: file.read(1024 * 1024), b''):
            digest.update(chunk)
    return digest.hexdigest()


def response(info, data=None, status=0, outResponsePath=None):
    final_data = {
        'status': status,
        'info': info,
    }
    if data is not None:
        final_data['data'] = data

    response_data = json.dumps(final_data, ensure_ascii=False)

    if outResponsePath is not None:
        ensure_parent_dir(outResponsePath)
        with open(outResponsePath, 'w', encoding='utf-8') as file:
            file.write(response_data)

    return Response(response_data, content_type='application/json; charset=utf-8')


def md5_8bit(id=0):
    return secrets.token_hex(4)


def get_base_dir(params):
    if isinstance(params, dict):
        raw_dir = params.get('dir') or os.getcwd()
    else:
        raw_dir = os.getcwd()
    return os.path.abspath(raw_dir)


def clean_relative_path(path):
    return str(path or '').replace('\\', '/').lstrip('/')


def make_full_path(base_dir, path):
    base_path = Path(base_dir).resolve()
    target_path = (base_path / clean_relative_path(path)).resolve()
    try:
        target_path.relative_to(base_path)
    except ValueError as exc:
        raise ValidationError('路径不能超出工作目录') from exc
    return str(target_path)


def ensure_dir(path):
    Path(path).mkdir(parents=True, exist_ok=True)


def ensure_parent_dir(path):
    parent = Path(path).parent
    if str(parent):
        parent.mkdir(parents=True, exist_ok=True)


def join_response_path(base_path, filename):
    normalized_base = str(base_path).replace('\\', '/').rstrip('/')
    return f'{normalized_base}/{filename}' if normalized_base else filename


# Backward-compatible aliases for existing integrations.
checkParam = check_param
getJsonParams = get_json_params

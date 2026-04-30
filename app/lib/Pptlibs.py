import os
import shutil
import subprocess

from flask import current_app

from app.lib.Common import (
    ValidationError,
    check_param,
    ensure_dir,
    get_base_dir,
    make_full_path,
    response,
    with_default_output_dir,
)

DEFAULT_SOFFICE = '/opt/libreoffice7.5/program/soffice'


def ppt_to_pdf(params):
    if not params:
        return response('参数为空，请检查')

    try:
        params = with_default_output_dir(params)
        checkResult = check_param(params, {
            "path": "文件为空",
            "out_path": "输出目录为空",
        })
        if checkResult:
            return response(checkResult)

        base_dir = get_base_dir(params)
        input_file = make_full_path(base_dir, params['path'])
        output_dir = make_full_path(base_dir, params['out_path'])
        ensure_dir(output_dir)

        soffice = find_soffice()
        if not soffice:
            current_app.logger.error('未找到LibreOffice soffice命令')
            return response('未找到LibreOffice命令')

        cmd = [
            soffice,
            '--headless',
            '--invisible',
            '--convert-to',
            'pdf',
            input_file,
            '--outdir',
            output_dir,
        ]
        run_command(cmd, current_app.config.get('PPT_TIMEOUT_SECONDS', 1200))
        return response('转换成功', {}, 1)
    except ValidationError as exc:
        current_app.logger.warning('PPT转PDF参数错误: %s', exc)
        return response(str(exc))
    except FileNotFoundError as exc:
        current_app.logger.warning('PPT转PDF文件不存在: %s', exc)
        return response('文件不存在')
    except subprocess.TimeoutExpired:
        current_app.logger.exception('PPT转PDF超时')
        return response('转换超时')
    except Exception as exc:
        current_app.logger.exception('PPT转PDF失败: %s', exc)
        return response('转换失败')


def unoconv_to_pdf(params):
    if not params:
        return response('参数为空，请检查')

    try:
        params = with_default_output_dir(params)
        checkResult = check_param(params, {
            "path": "文件为空",
            "out_path": "输出目录为空",
        })
        if checkResult:
            return response(checkResult)

        base_dir = get_base_dir(params)
        input_file = make_full_path(base_dir, params['path'])
        output_dir = make_full_path(base_dir, params['out_path'])
        ensure_dir(output_dir)

        unoconv = shutil.which('unoconv')
        if not unoconv:
            current_app.logger.error('未找到unoconv命令')
            return response('未找到unoconv命令')

        cmd = [unoconv, '-f', 'pdf', '-o', output_dir, input_file]
        run_command(cmd, current_app.config.get('UNOCONV_TIMEOUT_SECONDS', 300))
        return response('转换成功', {}, 1)
    except ValidationError as exc:
        current_app.logger.warning('unoconv转PDF参数错误: %s', exc)
        return response(str(exc))
    except FileNotFoundError as exc:
        current_app.logger.warning('unoconv转PDF文件不存在: %s', exc)
        return response('文件不存在')
    except subprocess.TimeoutExpired:
        current_app.logger.exception('unoconv转PDF超时')
        return response('转换超时')
    except Exception as exc:
        current_app.logger.exception('unoconv转PDF失败: %s', exc)
        return response('转换失败')


def find_soffice():
    candidates = [
        current_app.config.get('SOFFICE_PATH'),
        DEFAULT_SOFFICE,
        shutil.which('soffice'),
        shutil.which('libreoffice'),
    ]
    for candidate in candidates:
        if candidate and (os.path.exists(candidate) or shutil.which(candidate)):
            return candidate
    return None


def run_command(cmd, timeout):
    current_app.logger.info('执行转换命令: %s', cmd)
    completed = subprocess.run(
        cmd,
        stderr=subprocess.PIPE,
        stdout=subprocess.PIPE,
        text=True,
        timeout=timeout,
        check=False,
    )
    if completed.stdout:
        current_app.logger.info('转换命令输出: %s', completed.stdout.strip())
    if completed.stderr:
        current_app.logger.warning('转换命令错误输出: %s', completed.stderr.strip())
    if completed.returncode != 0:
        raise subprocess.SubprocessError(
            '转换命令执行失败，返回码: %s' % completed.returncode
        )


pptToPdf = ppt_to_pdf
unoconvToPdf = unoconv_to_pdf

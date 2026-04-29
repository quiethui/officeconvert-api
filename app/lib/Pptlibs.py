from app.lib.Common import checkParam,response,md5_8bit
from PIL import Image
import json, os, subprocess, shutil, datetime, platform
from flask import Flask,current_app

#ppt转图片
def pptToPdf(params):
    if not params:
        return response('参数为空，请检查')

    checkResult =  checkParam(params, {
        "path": "文件为空",
        "out_path": "输出目录为空",
    })
    if checkResult:
        return response(checkResult)
    if 'dir' not in params:
        params['dir'] = os.getcwd()
    
    dir = params['dir']
    
    result = {}
    
    print(dir + params['path'])
    
    cmd = '/opt/libreoffice7.5/program/soffice --headless --invisible --convert-to pdf'.split() + [dir + params['path']] + ['--outdir'] + [dir + params['out_path']]
    current_app.logger.info(cmd)
    p = subprocess.Popen(cmd, stderr=subprocess.PIPE, stdout=subprocess.PIPE)
    p.wait(timeout=1200)
#    stdout, stderr = p.communicate()
#    if stderr:
#        raise subprocess.SubprocessError(stderr)
    
    return response('转换成功', {}, 1)

    
#pdf转图片
def unoconvToPdf(params):
    if not params:
        return response('参数为空，请检查')

    checkResult =  checkParam(params, {
        "path": "文件为空",
        "out_path": "输出目录为空",
    })
    if checkResult:
        return response(checkResult)
    if 'dir' not in params:
        params['dir'] = os.getcwd()
    
    dir = params['dir']
    
    result = {}
    
    print(dir + params['path'])
    
    cmd = 'unoconv -f pdf'.split() + [dir + params['path']]
    current_app.logger.info(cmd)
    p = subprocess.Popen(cmd, stderr=subprocess.PIPE, stdout=subprocess.PIPE)
    p.wait(timeout=300)
#    stdout, stderr = p.communicate()
#    if stderr:
#        raise subprocess.SubprocessError(stderr)
    
    return response('转换成功', {}, 1)
from app.lib.redprint import Redprint
from app.lib.Pdflibs import pdfToImg,pdfasd,imgtopdfs
from flask import Flask, request,jsonify
api = Redprint('pdf')

@api.route('/toimg', methods=['POST'])
def pdftoimg():
    params = request.json
    return pdfToImg(params)

@api.route('/topdf', methods=['POST'])
def imgtopdf():
    params = request.json
    return imgtopdfs(params)

@api.route('/test1', methods=['POST'])
def test1():
    return pdfasd('12323232323')
    return '111'

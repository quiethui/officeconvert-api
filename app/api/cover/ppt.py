from app.lib.redprint import Redprint
from app.lib.Pptlibs import pptToPdf,unoconvToPdf
from flask import Flask, request,jsonify
api = Redprint('ppt')

@api.route('/topdf', methods=['GET', 'POST'])
def ppttopdf():
    params = request.json
    return pptToPdf(params)
    
@api.route('/topdfs', methods=['GET', 'POST'])
def topdfs():
    params = request.json
    return unoconvToPdf(params)    
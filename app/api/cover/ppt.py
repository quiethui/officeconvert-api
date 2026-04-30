from app.lib.redprint import Redprint
from app.lib.Pptlibs import ppt_to_pdf, unoconv_to_pdf
from app.lib.Common import get_json_params

api = Redprint('ppt')


@api.route('/topdf', methods=['GET', 'POST'])
def ppttopdf():
    params = get_json_params()
    return ppt_to_pdf(params)


@api.route('/topdfs', methods=['GET', 'POST'])
def topdfs():
    params = get_json_params()
    return unoconv_to_pdf(params)

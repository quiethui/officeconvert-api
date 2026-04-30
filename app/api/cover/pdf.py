from app.lib.redprint import Redprint
from app.lib.Pdflibs import images_to_pdf, pdf_to_images
from app.lib.Common import get_json_params

api = Redprint('pdf')


@api.route('/toimg', methods=['POST'])
def pdftoimg():
    params = get_json_params()
    return pdf_to_images(params)


@api.route('/topdf', methods=['POST'])
def imgtopdf():
    params = get_json_params()
    return images_to_pdf(params)


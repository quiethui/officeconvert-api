from flask import Blueprint

from app.api.cover import pdf, ppt


def create_blueprint_cover():
    bp_cover = Blueprint('cover', __name__)
    pdf.api.register(bp_cover)
    ppt.api.register(bp_cover)
    return bp_cover

import os
import re
from pathlib import Path

import fitz
from flask import current_app
from PIL import Image

from app.lib.Common import (
    ValidationError,
    check_param,
    ensure_dir,
    ensure_parent_dir,
    get_base_dir,
    join_response_path,
    make_full_path,
    md5_8bit,
    response,
    with_default_output_dir,
)

DEFAULT_WATERMARK_RELATIVE_PATH = "static/water.png"
WATERMARK_OPACITY = 0.25
WATERMARK_MAX_RATIO = 0.3
WHITE_BACKGROUND_THRESHOLD = 245
PROJECT_ROOT = os.path.abspath(
    os.path.join(os.path.dirname(__file__), os.pardir, os.pardir)
)
DEFAULT_WATERMARK_PATH = os.path.join(PROJECT_ROOT, "static", "water.png")


def pdf_to_images(params):
    if not params:
        return response("参数为空，请检查")

    try:
        params = with_default_output_dir(params)
        checkResult = check_param(
            params,
            {
                "path": "文件为空",
                "out_path": "输出目录为空",
            },
        )
        if checkResult:
            return response(checkResult)

        result = {}
        base_dir = get_base_dir(params)
        images = render_pdf_to_images(params["path"], params["out_path"], base_dir)
    except ValidationError as exc:
        current_app.logger.warning("pdf转图片参数错误: %s", exc)
        return response(str(exc))
    except FileNotFoundError as exc:
        current_app.logger.warning("pdf转图片文件不存在: %s", exc)
        return response("文件不存在")
    except Exception as exc:
        current_app.logger.exception("pdf转图片失败: %s", exc)
        return response("转换失败")

    if images:
        result["images"] = images

    try:
        if "water_status" in params:
            output_dir = make_full_path(base_dir, params["out_path"])
            filenames = os.listdir(output_dir)
            watermark_path = resolve_watermark_path(base_dir)
            for filename in filenames:
                filepath = os.path.join(output_dir, filename)
                if os.path.isfile(filepath):
                    filetype = os.path.splitext(filepath)[1]
                    if filetype.lower() in (".jpg", ".jpeg", ".png"):
                        add_watermark_to_image(filepath, watermark_path, filepath)
            current_app.logger.info("批量添加水印完成")

        if "img_to_pdf" in params:
            outPdf = image_dir_to_pdf(
                params["out_path"], params["img_to_pdf"], base_dir
            )
            if outPdf:
                result["outPdf"] = outPdf
            current_app.logger.info("图片转pdf完成")
    except ValidationError as exc:
        current_app.logger.warning("后处理参数错误: %s", exc)
        return response(str(exc))
    except Exception as exc:
        current_app.logger.exception("后处理失败: %s", exc)
        return response("后处理失败")

    return response("转换成功", result, 1)


def images_to_pdf(params):
    checkResult = check_param(
        params,
        {
            "out_path": "图片目录为空",
            "img_to_pdf": "输出PDF路径为空",
        },
    )
    if checkResult:
        return response(checkResult)

    result = {}
    try:
        base_dir = get_base_dir(params)
        result["outPdf"] = image_dir_to_pdf(
            params["out_path"], params["img_to_pdf"], base_dir
        )
        return response("转换成功", result, 1)
    except ValidationError as exc:
        current_app.logger.warning("图片转pdf参数错误: %s", exc)
        return response(str(exc))
    except FileNotFoundError as exc:
        current_app.logger.warning("图片转pdf文件不存在: %s", exc)
        return response("文件不存在")
    except Exception as exc:
        current_app.logger.exception("图片转pdf失败: %s", exc)
        return response("转换失败")


def image_dir_to_pdf(input_path, output_path, base_dir):
    images = []
    input_dir = make_full_path(base_dir, input_path)
    output_file = make_full_path(base_dir, output_path)
    if not os.path.isdir(input_dir):
        raise FileNotFoundError(input_dir)
    ensure_parent_dir(output_file)

    filenames = [
        filename
        for filename in os.listdir(input_dir)
        if filename.lower().endswith((".png", ".jpg", ".jpeg"))
    ]
    filenames.sort(key=image_sort_key)
    for filename in filenames:
        image_path = os.path.join(input_dir, filename)
        with Image.open(image_path) as img:
            images.append(img.convert("RGB").copy())

    if not images:
        raise ValueError("图片目录为空或没有支持的图片文件")

    images[0].save(output_file, save_all=True, append_images=images[1:])
    return output_path


def render_pdf_to_images(pdf_path, image_path, base_dir):
    images = []
    pdf_file = make_full_path(base_dir, pdf_path)
    image_dir = make_full_path(base_dir, image_path)
    if not os.path.isfile(pdf_file):
        raise FileNotFoundError(pdf_file)
    ensure_dir(image_dir)
    with fitz.open(pdf_file) as pdf_doc:
        for pg in range(pdf_doc.page_count):
            page = pdf_doc[pg]
            zoom_x = 3
            zoom_y = 3
            mat = fitz.Matrix(zoom_x, zoom_y)
            pix = page.get_pixmap(matrix=mat, alpha=False)
            output_name = "%s.jpg" % (format(pg + 1) + "_" + md5_8bit())
            output_path = os.path.join(image_dir, output_name)
            pix.save(output_path)
            images.append(join_response_path(image_path, output_name))
    current_app.logger.info("pdf转图片完成")
    return images


def add_transparency(img, factor):
    img = img.convert("RGBA")
    img_blender = Image.new("RGBA", img.size, (0, 0, 0, 0))
    return Image.blend(img, img_blender, factor)


def add_watermark_to_image(image_path, watermark_image_path, output_path):
    with Image.open(image_path) as original, Image.open(watermark_image_path) as mark:
        base_image = original.convert("RGB")
        watermark = mark.convert("RGBA")

        watermark = resize_watermark_to_fit(base_image.size, watermark)
        watermark = prepare_watermark(watermark)
        position = center_position(base_image.size, watermark.size)

        base_image.paste(watermark, position, mask=watermark)
        base_image.save(output_path)


def resize_watermark_to_fit(base_size, watermark):
    base_width, base_height = base_size
    watermark_width, watermark_height = watermark.size
    max_width = max(1, int(base_width * WATERMARK_MAX_RATIO))
    max_height = max(1, int(base_height * WATERMARK_MAX_RATIO))
    ratio = min(max_width / watermark_width, max_height / watermark_height, 1)
    new_size = (
        max(1, int(watermark_width * ratio)),
        max(1, int(watermark_height * ratio)),
    )
    return watermark.resize(new_size)


def center_position(base_size, overlay_size):
    base_width, base_height = base_size
    overlay_width, overlay_height = overlay_size
    return (
        max(0, (base_width - overlay_width) // 2),
        max(0, (base_height - overlay_height) // 2),
    )


def prepare_watermark(watermark, opacity=WATERMARK_OPACITY):
    watermark = watermark.convert("RGBA")
    pixels = []
    pixel_data = (
        watermark.get_flattened_data()
        if hasattr(watermark, "get_flattened_data")
        else watermark.getdata()
    )
    for red, green, blue, alpha in pixel_data:
        if (
            red >= WHITE_BACKGROUND_THRESHOLD
            and green >= WHITE_BACKGROUND_THRESHOLD
            and blue >= WHITE_BACKGROUND_THRESHOLD
        ):
            pixels.append((red, green, blue, 0))
        else:
            pixels.append((red, green, blue, int(alpha * opacity)))
    watermark.putdata(pixels)
    return watermark


def image_sort_key(filename):
    match = re.match(r"(\d+)", filename)
    return (int(match.group(1)) if match else 10**9, filename)


def resolve_watermark_path(base_dir):
    configured_path = current_app.config.get(
        "WATERMARK_PATH",
        DEFAULT_WATERMARK_RELATIVE_PATH,
    )
    configured = Path(str(configured_path))

    if configured.is_absolute():
        return str(configured)

    workspace_watermark = make_full_path(base_dir, str(configured))
    if os.path.exists(workspace_watermark):
        return workspace_watermark

    project_watermark = os.path.join(PROJECT_ROOT, str(configured))
    if os.path.exists(project_watermark):
        return project_watermark

    return DEFAULT_WATERMARK_PATH


pdfToImg = pdf_to_images
imgtopdfs = images_to_pdf
imgtopdf = image_dir_to_pdf
pyMuPDF_fitz = render_pdf_to_images
addTransparency = add_transparency

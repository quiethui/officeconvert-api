from app.lib.Common import checkParam,response,md5_8bit
import fitz
from PIL import Image
import os
from flask import Flask,current_app

waterpath = './static/water.png'

#pdf转图片
def pdfToImg(params):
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
    try:
        images = pyMuPDF_fitz(params['path'], params['out_path'], dir)
    except ZeroDivisionError:
        return response('转换失败')

    if images:
        result['images'] = images

    try:
        if 'water_status' in params:
            list = os.listdir(dir + params['out_path'])  # 遍历选择的文件夹
            for i in range(0, len(list)):  # 遍历文件列表
                filepath = os.path.join(dir + params['out_path'], list[i])  # 记录遍历到的文件名
                if os.path.isfile(filepath):  # 判断是否为文件
                    filetype = os.path.splitext(filepath)[1]  # 获取扩展名
                    add_watermark_to_image(filepath, waterpath, filepath) # 批量添加图片水印
            current_app.logger.info('批量添加水印完成')

        if 'img_to_pdf' in params:
            outPdf = imgtopdf(params['out_path'], params['img_to_pdf'], dir)
            if outPdf:
                result['outPdf'] = outPdf
            current_app.logger.info('图片转pdf完成')
    except ZeroDivisionError:
        current_app.logger.info('水印处理失败')

    outResponsePath = './result/' + params['path'].replace('/', '_').replace('.', '_') + '.json'

    return response('转换成功', result, 1, outResponsePath)

def imgtopdfs(params):
    if 'dir' not in params:
        params['dir'] = os.getcwd()

    result = {}
    dir = params['dir']
    result['outPdf'] = imgtopdf(params['out_path'], params['img_to_pdf'], dir)
    return response('转换成功', result, 1)

 #图片转pdf
def imgtopdf(input_path,output_path, dir):

    images = []
    filenames = os.listdir(dir + input_path)
    filenames.sort(key=lambda x:int(x.split('_')[0]))
    for filename in filenames:
        if filename.endswith('.png') or filename.endswith('.jpg'):
            images.append(Image.open(os.path.join(dir + input_path,filename)))

        images[0].save(dir + output_path,save_all=True,append_images=images[1:])
    return output_path

#pyMuPDF转图片
def pyMuPDF_fitz(pdfPath, imagePath, dir):
    images = []
    pdfDoc = fitz.open(dir + pdfPath)
    for pg in range(pdfDoc.page_count):
        page = pdfDoc[pg]
        rotate = int(0)
        # 每个尺寸的缩放系数为1.3，这将为我们生成分辨率提高2.6的图像。
        # 此处若是不做设置，默认图片大小为：792X612, dpi=96
        zoom_x = 3  # (1.33333333-->1056x816)   (2-->1584x1224)
        zoom_y = 3
        mat = fitz.Matrix(zoom_x, zoom_y).prerotate(rotate)
        pix = page.get_pixmap(matrix=mat, alpha=False)
        if not os.path.exists(dir + imagePath):  # 判断存放图片的文件夹是否存在
            os.makedirs(dir + imagePath)  # 若图片文件夹不存在就创建
        filename = imagePath + '/' + '%s.jpg' % (format(pg+1) + '_' + md5_8bit())
        pix.save(dir + filename)  # 将图片写入指定的文件夹内
        images.append(filename)
    current_app.logger.info('pdf转图片完成')
    return images

#透明度调整
def addTransparency(img, factor):
    img = img.convert('RGBA')
    img_blender = Image.new('RGBA', img.size, (0, 0, 0, 0))
    img = Image.blend(img, img_blender, factor)
    img_temp = img
    return img_temp

#图片添加水印
def add_watermark_to_image(image_path, watermark_image_path, output_path, position=(0, 0)):
    # 打开原始图片
    base_image = Image.open(image_path)

    # 打开水印图片
    watermark = Image.open(watermark_image_path)


    imgwidth, imgheight = base_image.size # 获取原始图片尺寸
    nimgwidth, nimgheight = watermark.size # 获取水印图片尺寸
    # 缩放水印图片
    scale = 1
    markscale = max(imgwidth / (scale * nimgwidth), imgheight / (scale * nimgheight))
    newsize = (int(nimgwidth * markscale), int(nimgheight * markscale)) # 计算新的尺寸大小
    watermark = watermark.resize(newsize) # 重新设置水印图片大小
    nimgwidth, nimgheight = watermark.size # 获取水印图片缩放后的尺寸

    watermark = addTransparency(watermark, 0.9)

    # 将水印图片复制到原始图片上
    base_image.paste(watermark, position, mask=watermark)

    # 保存带有水印的图片
    base_image.save(output_path)



def pdfasd(str):
    return os.getcwd()

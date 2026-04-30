# OfficeConvert API

一个基于 Flask 的轻量级文件转换 API，提供 PDF、图片和演示文稿相关的转换接口。项目适合自托管部署，也可以作为文件转换能力的二次开发基础。

## 功能特性

- PDF 按页转换为 JPG 图片，底层使用 PyMuPDF。
- JPG/PNG 图片目录合成为 PDF，底层使用 Pillow。
- PDF 转图片后可自动添加水印。
- 水印图片路径支持通过 `.env` 或系统环境变量配置。
- 水印会按比例缩放到图片中间，默认最大占图片宽高的 30%。
- PPT/PPTX 可通过 LibreOffice `soffice` 转为 PDF。
- 支持通过 `unoconv` 将 Office 文档转换为 PDF。
- 默认输出目录可配置；未传 `out_path` 时，会按输入文件 MD5 自动生成子目录。
- 提供健康检查、请求响应日志、敏感请求头脱敏和路径越界保护。

## 环境要求

- Python 3.9 及以上版本
- pip
- 可选系统依赖：
  - LibreOffice `soffice`，用于 PPT/PPTX 转 PDF
  - `unoconv`，用于 Office 文档转 PDF

## 快速开始

Windows PowerShell：

```powershell
python -m venv .venv
.\.venv\Scripts\activate
pip install -r requirements.txt
python start.py
```

Linux 或 macOS：

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python start.py
```

默认访问地址：

```text
http://127.0.0.1:12345
```

## 配置说明

服务启动时会自动读取当前工作目录或项目根目录下的 `.env` 文件。真实系统环境变量优先级高于 `.env`。

可以从示例文件复制一份：

```bash
cp .env.example .env
```

Windows PowerShell：

```powershell
Copy-Item .env.example .env
```

支持的配置项：

| 变量 | 默认值 | 说明 |
| --- | --- | --- |
| `HOST` | `0.0.0.0` | 开发服务器监听地址。 |
| `PORT` | `12345` | 开发服务器监听端口。 |
| `FLASK_DEBUG` | `0` | 设置为 `1` 时开启 Flask debug 模式。 |
| `FILE_CONVERTER_LOG_DIR` | `logs` | 日志目录。 |
| `FILE_CONVERTER_LOG_LEVEL` | `INFO` | 日志等级。 |
| `FILE_CONVERTER_DEFAULT_OUTPUT_DIR` | `/result` | 默认输出根目录。未传 `out_path` 时，会输出到 `<默认输出根目录>/<输入文件MD5>/`。 |
| `FILE_CONVERTER_WATERMARK_PATH` | `static/water.png` | 水印图片路径。支持绝对路径；相对路径会先按请求 `dir` 查找，再按项目根目录查找。 |
| `FILE_CONVERTER_PPT_TIMEOUT` | `1200` | LibreOffice 转换超时时间，单位秒。 |
| `FILE_CONVERTER_UNOCONV_TIMEOUT` | `300` | unoconv 转换超时时间，单位秒。 |
| `SOFFICE_PATH` | 空 | LibreOffice `soffice` 的显式路径。 |

`.env` 示例：

```env
HOST=0.0.0.0
PORT=12345
FLASK_DEBUG=0
FILE_CONVERTER_LOG_DIR=logs
FILE_CONVERTER_LOG_LEVEL=INFO
FILE_CONVERTER_DEFAULT_OUTPUT_DIR=/result
FILE_CONVERTER_WATERMARK_PATH=static/water.png
FILE_CONVERTER_PPT_TIMEOUT=1200
FILE_CONVERTER_UNOCONV_TIMEOUT=300
SOFFICE_PATH=/opt/libreoffice7.5/program/soffice
```

修改 `.env` 后需要重启服务。

## API 约定

所有接口统一返回 JSON：

```json
{
  "status": 1,
  "info": "转换成功",
  "data": {}
}
```

字段说明：

| 字段 | 说明 |
| --- | --- |
| `status` | `1` 表示成功，`0` 表示失败。 |
| `info` | 结果说明。 |
| `data` | 成功时的结果数据，可能为空对象或不存在。 |

## 健康检查

```http
GET /health
```

返回示例：

```json
{
  "status": 1,
  "info": "ok",
  "data": {
    "service": "officeconvert-api",
    "status": "healthy"
  }
}
```

## PDF 转图片

```http
POST /cover/pdf/toimg
Content-Type: application/json
```

请求示例：

```json
{
  "dir": "E:/workspace/files",
  "path": "/upload/sample.pdf",
  "out_path": "/result/images"
}
```

参数说明：

| 参数 | 必填 | 说明 |
| --- | --- | --- |
| `dir` | 否 | 请求工作目录。默认使用服务当前运行目录。 |
| `path` | 是 | PDF 文件路径，相对于 `dir`。 |
| `out_path` | 否 | 图片输出目录。未传时使用 `FILE_CONVERTER_DEFAULT_OUTPUT_DIR/<输入文件MD5>/`。 |
| `water_status` | 否 | 传入该字段时，对生成图片添加水印。 |
| `img_to_pdf` | 否 | 传入 PDF 输出路径时，会在转图片后再把图片合成为 PDF。 |

成功返回示例：

```json
{
  "status": 1,
  "info": "转换成功",
  "data": {
    "images": [
      "/result/images/1_abcd1234.jpg"
    ]
  }
}
```

添加水印示例：

```json
{
  "dir": "E:/workspace/files",
  "path": "/upload/sample.pdf",
  "water_status": 1
}
```

水印说明：

- 水印图片由 `FILE_CONVERTER_WATERMARK_PATH` 配置。
- 水印会等比例缩放后放在图片中间。
- 默认最大宽高为目标图片宽高的 30%。
- 如果水印 PNG 是白底不透明图片，会自动把近白色背景当作透明背景处理。

## 图片合成 PDF

```http
POST /cover/pdf/topdf
Content-Type: application/json
```

请求示例：

```json
{
  "dir": "E:/workspace/files",
  "out_path": "/result/images",
  "img_to_pdf": "/result/output.pdf"
}
```

参数说明：

| 参数 | 必填 | 说明 |
| --- | --- | --- |
| `dir` | 否 | 请求工作目录。默认使用服务当前运行目录。 |
| `out_path` | 是 | 图片目录，相对于 `dir`。 |
| `img_to_pdf` | 是 | 输出 PDF 路径，相对于 `dir`。 |

图片会按文件名前缀数字排序，例如 `1_xxx.jpg`、`2_xxx.jpg`。

## PPT/PPTX 转 PDF

```http
POST /cover/ppt/topdf
Content-Type: application/json
```

请求示例：

```json
{
  "dir": "E:/workspace/files",
  "path": "/upload/demo.pptx",
  "out_path": "/result"
}
```

参数说明：

| 参数 | 必填 | 说明 |
| --- | --- | --- |
| `dir` | 否 | 请求工作目录。默认使用服务当前运行目录。 |
| `path` | 是 | PPT/PPTX 文件路径，相对于 `dir`。 |
| `out_path` | 否 | 输出目录。未传时使用 `FILE_CONVERTER_DEFAULT_OUTPUT_DIR/<输入文件MD5>/`。 |

该接口依赖 LibreOffice。服务会优先使用 `SOFFICE_PATH`，然后尝试默认路径和系统 PATH 中的 `soffice`、`libreoffice`。

## unoconv 转 PDF

```http
POST /cover/ppt/topdfs
Content-Type: application/json
```

请求示例：

```json
{
  "dir": "E:/workspace/files",
  "path": "/upload/demo.pptx",
  "out_path": "/result"
}
```

参数说明：

| 参数 | 必填 | 说明 |
| --- | --- | --- |
| `dir` | 否 | 请求工作目录。默认使用服务当前运行目录。 |
| `path` | 是 | 待转换文件路径，相对于 `dir`。 |
| `out_path` | 否 | 输出目录。未传时使用 `FILE_CONVERTER_DEFAULT_OUTPUT_DIR/<输入文件MD5>/`。 |

该接口依赖系统命令 `unoconv`。

## 路径规则

`dir` 是每次请求的工作目录。`path`、`out_path`、`img_to_pdf` 等路径都会基于 `dir` 解析。

示例：

```json
{
  "dir": "E:/workspace/files",
  "path": "/upload/demo.pdf",
  "out_path": "/result/demo_images"
}
```

实际路径：

```text
E:/workspace/files/upload/demo.pdf
E:/workspace/files/result/demo_images
```

出于安全考虑，服务会拒绝通过 `..` 跳出工作目录的路径。

## 测试

安装开发依赖：

```bash
pip install -r requirements-dev.txt
```

运行测试：

```bash
python -m unittest discover -s tests
```

当前自动化测试覆盖：

- 健康检查
- `.env` 和系统环境变量读取
- 默认输出目录和 MD5 子目录
- PDF 转图片
- 图片合成 PDF
- 路径越界保护
- 文件不存在错误
- 水印透明背景处理
- 水印等比例缩放和居中

## 生产部署

不要在生产环境使用 Flask 自带开发服务器。Linux 环境可使用 gunicorn：

```bash
pip install ".[server]"
gunicorn -w 2 -b 0.0.0.0:12345 wsgi:application
```

Windows 环境可以部署到支持 WSGI 的服务管理工具，入口为：

```text
wsgi:application
```

## 常见问题

### `.env` 修改后不生效

修改 `.env` 后需要重启服务。系统环境变量优先级高于 `.env`，如果系统里已经设置了同名变量，会覆盖 `.env`。

### 传了 `FILE_CONVERTER_DEFAULT_OUTPUT_DIR` 仍输出到请求目录

如果请求体中传了 `out_path`，会优先使用请求参数。只有不传 `out_path` 时才使用默认输出目录。

### 传了 `water_status` 但没有水印

请确认：

- 请求体中存在 `water_status` 字段。
- `FILE_CONVERTER_WATERMARK_PATH` 指向的图片存在。
- 修改 `.env` 后已重启服务。

### PPT 转 PDF 失败

请确认服务器已安装 LibreOffice，并且 `SOFFICE_PATH` 指向正确的 `soffice` 可执行文件。

## 许可证

本项目使用 MIT License。

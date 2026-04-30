# 贡献指南

感谢你愿意参与改进 OfficeConvert API。这个项目目标是保持轻量、清晰、可自托管，并尽量兼容现有接口。

## 开发环境

Windows PowerShell：

```powershell
python -m venv .venv
.\.venv\Scripts\activate
pip install -r requirements-dev.txt
python -m unittest discover -s tests
```

Linux 或 macOS：

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements-dev.txt
python -m unittest discover -s tests
```

## 提交前检查

请在提交 PR 前确认：

- 接口响应结构保持兼容，除非 README 已明确说明变更。
- 转换行为变更需要新增或更新测试。
- 不要提交 `logs/`、`upload/`、`result/` 等生成目录。
- 新增环境变量时，同步更新 `README.md` 和 `.env.example`。
- 不要在日志中输出密钥、完整文件内容或敏感请求头。
- 路径相关逻辑必须保留工作目录边界保护，避免通过 `..` 访问工作目录外的文件。

## 可选系统依赖

PDF 和图片相关测试不依赖 LibreOffice 或 unoconv。

PPT/PPTX 转 PDF 依赖 LibreOffice：

```bash
sudo apt install libreoffice
```

unoconv 转 PDF 依赖：

```bash
sudo apt install unoconv
```

Windows 环境请安装 LibreOffice，并通过 `SOFFICE_PATH` 指定 `soffice.exe` 路径。

## 文档约定

面向 GitHub 的主要项目文档使用中文，包括：

- `README.md`
- `CONTRIBUTING.md`
- `.env.example` 中的配置项命名保持英文，说明写在 README 中

代码中的接口字段暂时保持现有命名，以避免破坏调用方。

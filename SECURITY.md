# Security Policy

## Supported Versions

OfficeConvert API is currently in early development. Security fixes are provided for the latest version on the default branch.

## Reporting a Vulnerability

Please do not open a public issue for a suspected vulnerability. Report it privately to the repository owner, including:

- A short description of the issue.
- Steps to reproduce.
- Affected endpoints or configuration.
- Any known workaround.

## Security Notes

- Do not expose this service directly to the public internet without authentication, request size limits, and filesystem isolation.
- Do not commit `.env`, uploaded files, generated conversion output, logs, or private documents.
- Keep LibreOffice, unoconv, PyMuPDF, Pillow, and Flask updated in your deployment environment.

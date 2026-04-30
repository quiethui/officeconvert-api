#!/usr/bin/env python
# -*- coding:utf-8 -*-

import os

from app import create_app

app = create_app()

application = app


if __name__ == '__main__':
    app.run(
        debug=os.environ.get('FLASK_DEBUG', '0') == '1',
        host=os.environ.get('HOST', '0.0.0.0'),
        port=int(os.environ.get('PORT', '12345')),
    )

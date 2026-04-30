import logging

from flask import Flask, request

from app.config import Config, load_dotenv_file, load_env_config
from app.lib.Common import response
from app.lib.LogHandle import get_log_handler


SENSITIVE_HEADERS = {'authorization', 'cookie', 'set-cookie', 'x-api-key'}


def register_blueprints(app):
    from app.api.cover import create_blueprint_cover
    app.register_blueprint(create_blueprint_cover(), url_prefix='/cover')


def create_app(config_path=None, dotenv_path=None):
    load_dotenv_file(dotenv_path)

    app = Flask(__name__)
    app.config.from_object(Config)
    load_env_config(app)
    if config_path:
        app.config.from_pyfile(config_path)

    app.json.ensure_ascii = False

    register_blueprints(app)
    register_healthcheck(app)
    configure_logging(app)

    register_request_logging(app)

    return app


def configure_logging(app):
    log_level = getattr(logging, app.config.get('LOG_LEVEL', 'INFO'), logging.INFO)
    app.logger.setLevel(log_level)
    if not any(getattr(handler, 'name', None) == 'file_convert_service' for handler in app.logger.handlers):
        handler = get_log_handler(app.config.get('LOG_DIR'), log_level)
        handler.name = 'file_convert_service'
        app.logger.addHandler(handler)


def register_healthcheck(app):
    @app.get('/health')
    def healthcheck():
        return response('ok', {'service': 'officeconvert-api', 'status': 'healthy'}, 1)


def register_request_logging(app):
    @app.before_request
    def log_request_info():
        request_json = request.get_json(silent=True)
        app.logger.info(
            'Request: %s %s %s args=%s form=%s json=%s headers=%s',
            request.remote_addr,
            request.method,
            request.full_path,
            request.args.to_dict(flat=False),
            request.form.to_dict(flat=False),
            request_json,
            scrub_headers(request.headers),
        )

    @app.after_request
    def log_response_info(response):
        response_body = response.get_data(as_text=True)
        if len(response_body) > 2000:
            response_body = response_body[:2000] + '...'
        app.logger.info(
            'Response: %s headers=%s body=%s',
            response.status,
            scrub_headers(response.headers),
            response_body,
        )
        return response


def scrub_headers(headers):
    return {
        key: ('<redacted>' if key.lower() in SENSITIVE_HEADERS else value)
        for key, value in headers.items()
    }



from flask import Flask,request
from app.lib.LogHandle import getLogHandler

def register_blueprints(app):
    from app.api.cover import create_blueprint_cover
    app.register_blueprint(create_blueprint_cover(), url_prefix='/cover')

    
def create_app(config_path=None):
    app = Flask(__name__)

    # 识别配置文件
    app.config['JSON_AS_ASCII'] = False
    
    register_blueprints(app)
        
    app.logger.addHandler(getLogHandler())    
    @app.before_request
    def log_request_info():
        # 记录请求前的所有参数
        app.logger.info('Request: %s %s %s %s %s %s %s %s',
                    request.remote_addr,
                    request.method,
                    request.scheme,
                    request.full_path,
                    request.headers,
                    request.args,
                    request.form,
                    request.json)

    @app.after_request
    def log_response_info(response):
        # 记录返会的所有参数
        app.logger.info('Response: %s %s %s %s', 
                    response.status, 
                    response.headers,
                    response.get_data(),
                    response.get_json())
        
        return response

    return app



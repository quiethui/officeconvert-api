import os
import logging
from logging.handlers import TimedRotatingFileHandler


DEFAULT_LOG_FORMAT = '%(asctime)s - %(levelname)s - %(name)s - %(filename)s:%(lineno)s - %(message)s'


def make_dir(make_dir_path):
    os.makedirs(make_dir_path.strip(), exist_ok=True)


def get_log_handler(log_dir=None, level=logging.INFO):
    project_root = os.path.abspath(os.path.join(os.path.dirname(__file__), os.pardir, os.pardir))
    log_file_folder = os.path.abspath(log_dir or os.path.join(project_root, 'logs'))
    make_dir(log_file_folder)

    log_file_str = os.path.join(log_file_folder, 'officeconvert-api.log')
    handler = TimedRotatingFileHandler(
        filename=log_file_str,
        when='midnight',
        backupCount=30,
        encoding='utf-8',
    )
    handler.setFormatter(logging.Formatter(DEFAULT_LOG_FORMAT))
    handler.setLevel(level)
    return handler


getLogHandler = get_log_handler


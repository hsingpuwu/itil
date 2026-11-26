import logging
import os
from .conf import settings

class Logger():

    def __init__(self, name, log_file, level=logging.DEBUG):
        # 全新检出的代码里没有 log 目录（*.log 不进版本库），不先建目录 FileHandler 会直接报错
        os.makedirs(os.path.dirname(log_file), exist_ok=True)
        file_handler = logging.FileHandler(log_file, 'a', encoding='utf-8')
        fmt = logging.Formatter(fmt="%(asctime)s - %(name)s - %(levelname)s -%(module)s:  %(message)s")
        file_handler.setFormatter(fmt)

        self.logger = logging.Logger(name, level=level)
        self.logger.addHandler(file_handler)

    def info(self, msg):
        self.logger.info(msg)

    def debug(self, msg):
        self.logger.debug(msg)

    def error(self, msg):
        self.logger.error(msg)


logger = Logger(settings.LOG_NAME, settings.LOG_FILE_PATH)

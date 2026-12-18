"""Ghi nhật ký cho ứng dụng mà không đổi cấu hình ghi nhật ký gốc của Python."""
import logging


def get_logger(name):
    return logging.getLogger("tsp." + name)


def configure_logging():
    logger = logging.getLogger("tsp")
    if not logger.handlers:
        handler = logging.StreamHandler()
        handler.setFormatter(logging.Formatter("%(levelname)s: %(message)s"))
        logger.addHandler(handler)
    logger.setLevel(logging.INFO)
    logger.propagate = False

from enum import Enum


"""
Уровни сообщений
"""
class log_type_enum(str, Enum):
    DEBUG = "DEBUG"
    INFO = "INFO"
    ERROR = "ERROR"

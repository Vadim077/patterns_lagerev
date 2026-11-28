from enum import Enum


"""
Подсистемы приложения
"""
class log_subsystem(str, Enum):
    SETTINGS = "Settings"
    STORAGE = "Storage"
    CRUD = "CRUD"
    WEB = "Web"
    SYSTEM = "System"

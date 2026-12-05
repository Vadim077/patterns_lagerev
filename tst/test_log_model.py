from datetime import datetime
from src.core.event_type import event_type
from src.core.log_subsystem import log_subsystem
from src.dtos.log_type_enum import log_type_enum
from src.models.log_model import log_model


"""
Проверить создание модели лога
"""
def test_log_model_creation():
    log = log_model(
        subsystem=log_subsystem.SETTINGS,
        level=log_type_enum.INFO,
        event=event_type.load_settings(),
        message="Тестовое сообщение"
    )

    assert log.subsystem == log_subsystem.SETTINGS
    assert log.level == log_type_enum.INFO
    assert log.event == event_type.load_settings()
    assert log.message == "Тестовое сообщение"
    assert isinstance(log.period, datetime)


"""
Проверить строковое представление модели лога
"""
def test_log_model_str():
    log = log_model(
        subsystem=log_subsystem.WEB,
        level=log_type_enum.DEBUG,
        event=event_type.api_request(),
        message="GET /api/test -> 200"
    )

    result = str(log)
    assert "[DEBUG]" in result
    assert "[WEB]" in result
    assert "[API_REQUEST]" in result
    assert "GET /api/test -> 200" in result
    assert "GET /api/test" in log

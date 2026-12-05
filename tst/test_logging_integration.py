import os
import pytest
from src.core.abstract_observer import abstract_observer
from src.core.event_type import event_type
from src.logic.observer import observer
from src.logic.log_observer import log_observer
from src.logic.settings_manager import settings_manager
from src.logic.storage_manager import storage_manager
from src.logic.entity_service import entity_service
from src.models.settings_model import settings_model
from src.models.transaction_model import transaction_model
from main import api


class capturing_observer(abstract_observer):
    def __init__(self):
        self.events = []

    def handler(self, event_types: str, params: object = None) -> None:
        self.events.append((event_types, params))


@pytest.fixture
def capture():
    obs = capturing_observer()
    observer.add(obs)
    yield obs
    observer.delete(obs)


"""
Проверить логирование загрузки и изменения настроек
"""
def test_logging_settings_load_and_change(capture):
    sm = settings_manager()
    sm.load()

    load_events = [e for e in capture.events if e[0] == event_type.load_settings()]
    assert len(load_events) >= 1

    new_s = settings_model()
    sm.update_settings(new_s)

    change_events = [e for e in capture.events if e[0] == event_type.change_settings()]
    assert len(change_events) >= 1
    assert "Настройки обновлены" in str(change_events[0][1])


"""
Проверить логирование CRUD операций над сущностями
"""
def test_logging_crud_operations(capture):
    sm = storage_manager()
    svc = entity_service(sm)

    data = {"name": "Временный склад лог"}
    created = svc.create("storage_model", "test_storage_logger_1", data)

    create_events = [e for e in capture.events if e[0] == event_type.create_entity()]
    assert len(create_events) >= 1

    updated = svc.update("storage_model", "test_storage_logger_1", {"name": "Обновленный склад лог"})
    update_events = [e for e in capture.events if e[0] == event_type.update_entity()]
    assert len(update_events) >= 1

    svc.delete("storage_model", "test_storage_logger_1")
    delete_events = [e for e in capture.events if e[0] == event_type.delete_entity()]
    assert len(delete_events) >= 1


"""
Проверить логирование складских операций
"""
def test_logging_warehouse_transaction(capture):
    sm = storage_manager()
    t = transaction_model(name="Приход товара лог")
    t.value = 100.0
    sm.add_transaction(t)

    wh_events = [e for e in capture.events if e[0] == event_type.warehouse_transaction()]
    assert len(wh_events) >= 1
    assert "Складская операция" in str(wh_events[0][1])


"""
Проверить логирование Web-запросов API
"""
def test_logging_web_request(capture):
    client = api.app.test_client()
    response = client.get("/api/entities")

    assert response.status_code == 200
    web_events = [e for e in capture.events if e[0] == event_type.api_request()]
    assert len(web_events) >= 1
    assert "GET /api/entities -> 200" in str(web_events[0][1])


"""
Проверить сохранение логов в файл
"""
def test_log_observer_file_output(tmp_path):
    test_file = str(tmp_path / "test.log")
    logger = log_observer(log_file=test_file)
    observer.add(logger)

    try:
        observer.create(event_type.create_entity(), "Тестовое событие в файл")
        assert os.path.exists(test_file)
        with open(test_file, "r", encoding="utf-8") as f:
            content = f.read()
        assert "CREATE_ENTITY" in content
        assert "Тестовое событие в файл" in content
    finally:
        observer.delete(logger)

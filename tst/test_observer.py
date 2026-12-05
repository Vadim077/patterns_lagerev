import pytest
from src.core.abstract_observer import abstract_observer
from src.core.event_type import event_type
from src.logic.observer import observer


class dummy_observer(abstract_observer):
    def __init__(self):
        self.events = []

    def handler(self, event_types: str, params: object = None) -> None:
        self.events.append((event_types, params))


@pytest.fixture(autouse=True)
def clean_observer():
    observer.clear()
    yield
    observer.clear()


"""
Проверить добавление наблюдателя
"""
def test_observer_add():
    handler = dummy_observer()
    observer.add(handler)
    assert handler in observer.handlers


"""
Проверить удаление наблюдателя
"""
def test_observer_delete():
    handler = dummy_observer()
    observer.add(handler)
    observer.delete(handler)
    assert handler not in observer.handlers


"""
Проверить уведомление наблюдателей
"""
def test_observer_notify():
    handler1 = dummy_observer()
    handler2 = dummy_observer()
    observer.add(handler1)
    observer.add(handler2)

    observer.create(event_type.change_settings(), "test_param")

    assert len(handler1.events) == 1
    assert handler1.events[0] == (event_type.change_settings(), "test_param")
    assert len(handler2.events) == 1


"""
Проверить валидацию типа наблюдателя
"""
def test_observer_validate_type():
    with pytest.raises(Exception):
        observer.add("not_an_observer")

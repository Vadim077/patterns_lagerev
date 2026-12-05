from typing import List
from src.core.abstract_observer import abstract_observer
from src.core.validator import validator


"""
Диспетчер событий
"""
class observer:

    handlers: List[abstract_observer] = []

    """
    Добавить объект под наблюдение
    """
    @staticmethod
    def add(source: abstract_observer) -> None:
        validator.validate(source, abstract_observer)

        for handler in observer.handlers:
            if handler == source:
                return

        observer.handlers.append(source)

    """
    Удалить объект из под наблюдения
    """
    @staticmethod
    def delete(source: abstract_observer) -> None:
        validator.validate(source, abstract_observer)

        observer.handlers = [h for h in observer.handlers if h != source]

    """
    Оповестить всех наблюдателей о событии
    """
    @staticmethod
    def create(event_types: str, params: object = None) -> None:
        for handler in list(observer.handlers):
            if handler is not None:
                handler.handler(event_types, params)

    """
    Очистить список наблюдателей
    """
    @staticmethod
    def clear() -> None:
        observer.handlers.clear()

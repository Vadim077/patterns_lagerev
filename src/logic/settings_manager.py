from src.core.abstract_manager import abstract_manager
from src.core.abstract_observer import abstract_observer
from src.core.event_type import event_type
from src.core.log_subsystem import log_subsystem
from src.core.validator import operation_exception, validator
from src.dtos.log_type_enum import log_type_enum
from src.logic.deserializer import deserializer
from src.logic.observer import observer
from src.models.log_model import log_model
from src.models.settings_model import settings_model


"""
Менеджер настроек Singleton
"""
class settings_manager(abstract_manager, abstract_observer):

    __default_file_name: str = "settings.json"
    __settings: settings_model = None
    __is_loaded: bool = False

    def __init__(self):
        super().__init__()
        observer.add(self)

    """
    Singleton паттерн
    """
    def __new__(cls):
        if not hasattr(cls, "instance"):
            cls.instance = super(settings_manager, cls).__new__(cls)

        return cls.instance

    """
    Загрузка настроек через общий механизм десериализации
    """
    def load(self, file_name: str = "") -> None:
        inner_file_name = (
            file_name.strip()
            if file_name and file_name.strip()
            else self.__default_file_name
        )

        validator.validate(inner_file_name, str)

        try:
            service = deserializer()

            loaded_settings = service.deserialize_file(
                inner_file_name,
                settings_model,
            )

            if not isinstance(loaded_settings, settings_model):
                raise operation_exception(
                    "Десериализатор вернул некорректную модель настроек"
                )

            self.__settings = loaded_settings
            self.__is_loaded = True

            observer.create(
                event_type.load_settings(),
                log_model(
                    subsystem=log_subsystem.SETTINGS,
                    level=log_type_enum.INFO,
                    event=event_type.load_settings(),
                    message=f"Настройки успешно загружены из файла {inner_file_name}",
                ),
            )

        except Exception as exception:
            self.__is_loaded = False

            raise operation_exception(
                "Ошибка при загрузке и обработке файла "
                f"{inner_file_name}. Детали: {exception}"
            ) from exception

    """
    Обновить настройки приложения
    """
    def update_settings(self, new_settings: settings_model) -> None:
        validator.validate(new_settings, settings_model)
        self.__settings = new_settings
        self.__is_loaded = True

        observer.create(
            event_type.change_settings(),
            log_model(
                subsystem=log_subsystem.SETTINGS,
                level=log_type_enum.INFO,
                event=event_type.change_settings(),
                message="Настройки обновлены",
            ),
        )

    """
    Обработка настроек
    """
    def convert(self) -> bool:
        return self.__is_loaded

    """
    Получить модель настроек
    """
    @property
    def settings(self) -> settings_model:
        return self.__settings

    @settings.setter
    def settings(self, value: settings_model) -> None:
        self.update_settings(value)

    """
    Получить статус загрузки настроек
    """
    @property
    def is_loaded(self) -> bool:
        return self.__is_loaded

    """
    Обработка сообщений
    """
    def handler(self, event_types: str, params: object = None) -> None:
        if event_types == event_type.load_settings():
            print(f"Настройки {event_types}")

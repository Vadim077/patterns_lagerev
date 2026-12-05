from enum import Enum


"""
Типы сообщений
"""
class event_type(str, Enum):

    CHANGE_SETTINGS = "change_settings"
    LOAD_SETTINGS = "load_settings"
    CREATE_ENTITY = "create_entity"
    UPDATE_ENTITY = "update_entity"
    DELETE_ENTITY = "delete_entity"
    DELETE_NOMENCLATURE = "delete_nomenclature"
    RECIPE_CLEANUP = "recipe_cleanup"
    WAREHOUSE_TRANSACTION = "warehouse_transaction"
    API_REQUEST = "api_request"

    """
    Изменены настройки
    """
    @classmethod
    def change_settings(cls) -> "event_type":
        return cls.CHANGE_SETTINGS

    """
    Загружены настройки
    """
    @classmethod
    def load_settings(cls) -> "event_type":
        return cls.LOAD_SETTINGS

    """
    Создана сущность
    """
    @classmethod
    def create_entity(cls) -> "event_type":
        return cls.CREATE_ENTITY

    """
    Обновлена сущность
    """
    @classmethod
    def update_entity(cls) -> "event_type":
        return cls.UPDATE_ENTITY

    """
    Удалена сущность
    """
    @classmethod
    def delete_entity(cls) -> "event_type":
        return cls.DELETE_ENTITY

    """
    Удаление номенклатуры (пост-процессор)
    """
    @classmethod
    def delete_nomenclature(cls) -> "event_type":
        return cls.DELETE_NOMENCLATURE

    """
    Очистка состава рецепта
    """
    @classmethod
    def recipe_cleanup(cls) -> "event_type":
        return cls.RECIPE_CLEANUP

    """
    Складская операция
    """
    @classmethod
    def warehouse_transaction(cls) -> "event_type":
        return cls.WAREHOUSE_TRANSACTION

    """
    Вызов Web метода
    """
    @classmethod
    def api_request(cls) -> "event_type":
        return cls.API_REQUEST

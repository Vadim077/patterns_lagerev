from src.core.abstract_observer import abstract_observer
from src.core.event_type import event_type
from src.core.log_subsystem import log_subsystem
from src.core.validator import validator
from src.dtos.log_type_enum import log_type_enum
from src.logic.observer import observer
from src.logic.storage_manager import storage_manager
from src.models.log_model import log_model
from src.models.nomenclature_model import nomenclature_model


"""
Пост-процессор для очистки состава рецептов при удалении номенклатуры
"""
class recipe_post_processor(abstract_observer):

    def __init__(self, storage: storage_manager) -> None:
        validator.validate(storage, storage_manager)
        self.__storage = storage

    def __eq__(self, other: object) -> bool:
        if isinstance(other, recipe_post_processor):
            return self.__storage is other.__storage
        return False

    """
    Обработка события удаления номенклатуры
    """
    def handler(self, event_types: str, params: object = None) -> None:
        if event_types != event_type.delete_nomenclature():
            return

        if not isinstance(params, nomenclature_model):
            return

        for recipe in self.__storage.recipes:
            removed = recipe.remove_nomenclature(params)
            if removed > 0:
                observer.create(
                    event_type.recipe_cleanup(),
                    log_model(
                        subsystem=log_subsystem.CRUD,
                        level=log_type_enum.INFO,
                        event=event_type.recipe_cleanup(),
                        message=(
                            f"Пост-процессор: из рецепта '{recipe.name}' (id={recipe.id}) "
                            f"удалена номенклатура '{params.name}' (id={params.id}), "
                            f"удалено позиций: {removed}"
                        ),
                    ),
                )

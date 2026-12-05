from src.core.event_type import event_type
from src.logic.entity_service import entity_service
from src.logic.log_observer import log_observer
from src.logic.observer import observer
from src.logic.recipe_post_processor import recipe_post_processor
from src.logic.storage_manager import storage_manager
from src.models.nomenclature_group_model import nomenclature_group_model
from src.models.nomenclature_model import nomenclature_model
from src.models.range_model import range_model
from src.models.recipe_model import recipe_model
from src.models.recipe_row_model import recipe_row_model
from src.models.settings_model import settings_model


def test_recipe_model_remove_nomenclature():
    gramm = range_model.create_gram()
    group = nomenclature_group_model.create_ingredients()
    dish = nomenclature_model(name="Тестовое блюдо", full_name="Тестовое блюдо", group=group, range_unit=gramm)
    flour = nomenclature_model(name="Мука", full_name="Мука", group=group, range_unit=gramm)
    sugar = nomenclature_model(name="Сахар", full_name="Сахар", group=group, range_unit=gramm)

    recipe = recipe_model(name="Тестовый рецепт", dish=dish)
    recipe.add_row(recipe_row_model.create_ingredient(flour, brutto=100.0, netto=100.0))
    recipe.add_row(recipe_row_model.create_ingredient(sugar, brutto=50.0, netto=50.0))

    removed = recipe.remove_nomenclature(flour)

    assert removed == 1
    assert len(recipe.rows) == 1
    assert recipe.rows[0].nomenclature.id == sugar.id


def test_post_processor_cleans_recipes_and_logs_on_nomenclature_delete(tmp_path):
    saved_handlers = list(observer.handlers)
    observer.clear()

    log_file = tmp_path / "postprocessor.log"
    logger = log_observer(str(log_file))
    storage = storage_manager(settings_model())
    post_proc = recipe_post_processor(storage)
    service = entity_service(storage)

    observer.add(logger)
    observer.add(post_proc)

    try:
        gramm = storage.ranges[0]
        group = storage.groups[0]
        extra_item = nomenclature_model(name="Корица", full_name="Корица молотая", group=group, range_unit=gramm)
        storage.nomenclatures.append(extra_item)

        target_recipe = storage.recipes[0]
        initial_rows_count = len(target_recipe.rows)
        target_recipe.add_row(recipe_row_model.create_ingredient(extra_item, brutto=5.0, netto=5.0))
        storage.repository.rebuild(storage)

        result = service.delete("nomenclature_model", extra_item.id)

        assert result["deleted"] is True
        assert storage.find_by_id("nomenclature_model", extra_item.id) is None
        assert len(target_recipe.rows) == initial_rows_count
        assert all(
            row.nomenclature is None or row.nomenclature.id != extra_item.id
            for row in target_recipe.rows
        )

        log_content = log_file.read_text(encoding="utf-8")
        assert "[RECIPE_CLEANUP]" in log_content
        assert "Пост-процессор" in log_content
        assert extra_item.name in log_content
        assert target_recipe.name in log_content
        assert "[DELETE_ENTITY]" in log_content
    finally:
        observer.clear()
        for h in saved_handlers:
            observer.add(h)


def test_delete_nomenclature_used_in_transactions_is_blocked():
    import main

    flour = next(n for n in main.storage_mgr.nomenclatures if n.name == "Мука")
    recipe_rows_before = sum(len(r.rows) for r in main.storage_mgr.recipes)

    try:
        main.crud_service.delete("nomenclature_model", flour.id)
        assert False
    except PermissionError:
        assert True

    assert sum(len(r.rows) for r in main.storage_mgr.recipes) == recipe_rows_before


def test_api_post_processor_delete_nomenclature_cleans_recipe():
    import main

    observer.add(main.post_processor)
    client = main.api.app.test_client()
    gramm = main.storage_mgr.ranges[0]
    group = main.storage_mgr.groups[0]
    temp_item = nomenclature_model(name="Ванилин", full_name="Ванилин кристаллический", group=group, range_unit=gramm)
    main.storage_mgr.nomenclatures.append(temp_item)

    target_recipe = main.storage_mgr.recipes[0]
    target_recipe.add_row(recipe_row_model.create_ingredient(temp_item, brutto=2.0, netto=2.0))
    main.storage_mgr.repository.rebuild(main.storage_mgr)

    before_resp = client.get(f"/api/entities/recipe_model/{target_recipe.id}")
    assert before_resp.status_code == 200
    before_rows = before_resp.get_json()["rows"]
    assert any(r["nomenclature"]["id"] == temp_item.id for r in before_rows)

    del_resp = client.delete(f"/api/entities/nomenclature_model/{temp_item.id}")
    assert del_resp.status_code == 200
    assert del_resp.get_json()["deleted"] is True

    after_resp = client.get(f"/api/entities/recipe_model/{target_recipe.id}")
    assert after_resp.status_code == 200
    after_rows = after_resp.get_json()["rows"]
    assert all(r["nomenclature"]["id"] != temp_item.id for r in after_rows)

import os
from datetime import datetime
from src.core.abstract_observer import abstract_observer
from src.core.constants import LOG_DATETIME_FORMAT, LOG_ENCODING, DEFAULT_LOG_PATH
from src.models.log_model import log_model


"""
Наблюдатель для логирования событий в файл
"""
class log_observer(abstract_observer):

    def __init__(self, log_file: str = DEFAULT_LOG_PATH):
        self.__log_file: str = log_file
        self.__ensure_directory()

    def __ensure_directory(self) -> None:
        directory = os.path.dirname(self.__log_file)
        if directory and not os.path.exists(directory):
            os.makedirs(directory, exist_ok=True)

    @property
    def log_file(self) -> str:
        return self.__log_file

    def __eq__(self, other: object) -> bool:
        if isinstance(other, log_observer):
            return self.__log_file == other.log_file
        return False

    """
    Обработка события и запись в файл
    """
    def handler(self, event_types: str, params: object = None) -> None:
        if isinstance(params, log_model):
            log_entry = f"{params}\n"
        else:
            time_str = datetime.now().strftime(LOG_DATETIME_FORMAT)
            param_str = f" | {params}" if params is not None else ""
            ev = getattr(event_types, "value", str(event_types)).upper()
            log_entry = f"[{time_str}] [INFO] [SYSTEM] [{ev}]{param_str}\n"

        self.__ensure_directory()
        with open(self.__log_file, "a", encoding=LOG_ENCODING) as file:
            file.write(log_entry)

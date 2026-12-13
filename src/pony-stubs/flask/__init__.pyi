from types import ModuleType
from typing import Any

from flask import Flask

flask_lib: ModuleType
request: Any

def _enter_session() -> None: ...
def _exit_session(exception: BaseException | None) -> None: ...

class Pony:
    app: Flask | None

    def __init__(self, app: Flask | None = None) -> None: ...
    def init_app(self, app: Flask) -> None: ...

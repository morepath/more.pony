from collections.abc import Callable
from typing import ParamSpec, TypeVar

from bottle import Route

_P = ParamSpec("_P")
_T = TypeVar("_T")

def is_allowed_exception(e: BaseException) -> bool: ...

class PonyPlugin:
    name: str
    api: int

    def apply(self, callback: Callable[_P, _T], route: Route) -> Callable[_P, _T]: ...

import builtins
from collections.abc import Callable
from types import FunctionType
from typing import Any, TypeVar, overload

from _typeshed import Incomplete

__version__: str
__all__ = ["FunctionMaker", "contextmanager", "decorator"]

def get_init(cls: type) -> Callable[..., None]: ...

_F = TypeVar("_F", bound=Callable[..., Any])
DEF: Incomplete

class FunctionMaker:
    name: str
    doc: str | None
    module: str
    signature: str
    shortsignature: str | None
    args: list[str]
    varargs: str | None
    varkw: str | None
    defaults: tuple[Any, ...] | None
    kwonlyargs: list[str]
    kwonlydefaults: builtins.dict[str, Any] | None
    annotations: builtins.dict[str, Any]
    dict: builtins.dict[str, Any]

    def __init__(
        self,
        func: Callable[..., Any] | None = None,
        name: str | None = None,
        signature: str | None = None,
        defaults: tuple[Any, ...] | None = None,
        doc: str | None = None,
        module: str | None = None,
        funcdict: builtins.dict[str, object] | None = None,
    ) -> None: ...
    def update(self, func: FunctionType, **kw: Any) -> None: ...
    def make(
        self,
        src_templ: str,
        evaldict: builtins.dict[str, Any] | None = None,
        addsource: bool = False,
        **attrs: Any,
    ) -> FunctionType: ...
    @classmethod
    def create(
        cls,
        obj: str | Callable[..., Any],
        body: str,
        evaldict: builtins.dict[str, Any] | None,
        defaults: tuple[Any, ...] | None = None,
        doc: str | None = None,
        module: str | None = None,
        addsource: bool = True,
        **attrs: Any,
    ) -> FunctionType: ...

@overload
def decorator(
    caller: Callable[..., Any], func: None = None
) -> Callable[[Callable[..., Any]], Callable[..., Any]]: ...
@overload
def decorator(caller: Callable[..., Any], func: _F) -> _F: ...
def __call__(self: Any, func: Callable[..., Any]) -> FunctionType: ...

ContextManager: type
contextmanager: Callable[[Callable[..., Any]], Callable[..., Any]]

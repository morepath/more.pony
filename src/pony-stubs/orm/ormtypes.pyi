import types
import weakref
from collections.abc import Callable, Iterable, Mapping
from datetime import datetime
from decimal import Decimal
from types import CodeType
from typing import Any, ClassVar, Self, SupportsIndex, TypeAlias, TypeVar, overload

from _typeshed import Incomplete

from pony.orm.core import (
    Attribute,
    Comparable,
    Entity,
    EntityIter,
    EntityMeta,
    ExprType,
    Numeric,
    OptAttrValue,
    PyType,
    Query,
    QueryKey,
    QueryResult,
    QueryResultIterator,
    SetIterator,
)
from pony.orm.sqltranslation import SQLTranslator

_FuncType: TypeAlias = types.FunctionType | types.BuiltinFunctionType
_RawSQLItems: TypeAlias = tuple[str | tuple[str, CodeType], ...]
_T = TypeVar("_T")
_FT = TypeVar("_FT", bound=_FuncType)
_QT = TypeVar("_QT", bound=Query | QueryResult | QueryResultIterator | SetIterator)
_OACT = TypeVar("_OACT", bound=OptAttrValue | types.EllipsisType)
_TT = TypeVar(
    "_TT", bound=PyType | EntityMeta | type[None] | slice | types.EllipsisType
)
NoneType: Incomplete

class LongStr(str):
    lazy: ClassVar[bool]

LongUnicode: type[LongStr]

class SetType:
    item_type: type

    def __deepcopy__(self, memo: dict[int, object]) -> Self: ...
    def __init__(self, item_type: type) -> None: ...
    def __eq__(self, other: object) -> bool: ...
    def __ne__(self, other): ...
    def __hash__(self) -> int: ...

class FuncType:
    func: Callable

    def __deepcopy__(self, memo: dict[int, object]) -> Self: ...
    def __init__(self, func: Callable) -> None: ...
    def __eq__(self, other: object) -> bool: ...
    def __ne__(self, other): ...
    def __hash__(self) -> int: ...
    def __repr__(self): ...

class MethodType:
    obj: object
    func: Callable

    def __deepcopy__(self, memo): ...
    def __init__(self, method: types.MethodType) -> None: ...
    def __eq__(self, other): ...
    def __ne__(self, other): ...
    def __hash__(self) -> int: ...

raw_sql_cache: dict[str, tuple[_RawSQLItems, tuple[CodeType, ...]]]

def parse_raw_sql(sql: str) -> tuple[_RawSQLItems, tuple[CodeType, ...]]: ...
def raw_sql(sql: str, result_type: PyType | None = None) -> RawSQL: ...

class RawSQL:
    sql: str
    items: _RawSQLItems
    codes: tuple[CodeType, ...]
    types: tuple[type, ...]
    values: tuple[Any, ...]
    result_type: PyType | None

    def __deepcopy__(self, memo): ...
    def __init__(
        self,
        sql: str,
        globals: dict[str, Any] | None = None,
        locals: Mapping[str, object] | None = None,
        result_type: PyType | None = None,
    ) -> None: ...
    def _get_type_(self) -> RawSQLType: ...
    def __lt__(self, other: object) -> bool: ...
    def __gt__(self, other: object) -> bool: ...

class RawSQLType:
    sql: str
    items: _RawSQLItems
    types: tuple[type, ...]
    result_type: PyType | None

    def __deepcopy__(self, memo: Any) -> Self: ...
    def __init__(
        self,
        sql: str,
        items: _RawSQLItems,
        types: tuple[type, ...],
        result_type: PyType | None,
    ) -> None: ...
    def __hash__(self) -> int: ...
    def __eq__(self, other: object) -> bool: ...
    def __ne__(self, other): ...

class QueryType:
    query_key: QueryKey
    translator: SQLTranslator
    limit: int | None
    offset: int | None

    def __init__(
        self, query: Query, limit: int | None = None, offset: int | None = None
    ) -> None: ...
    def __hash__(self) -> int: ...
    def __eq__(self, other): ...
    def __ne__(self, other): ...

@overload
def normalize(value: tuple) -> tuple[tuple, tuple]: ...
@overload
def normalize(value: EntityMeta | EntityIter) -> tuple[SetType, Entity]: ...
@overload
def normalize(value: types.MethodType) -> tuple[MethodType, types.MethodType]: ...
@overload
def normalize(value: _FT) -> tuple[FuncType, _FT]: ...
@overload
def normalize(value: _QT) -> tuple[QueryType, _QT]: ...
@overload
def normalize(value: RawSQL) -> tuple[RawSQLType, RawSQL]: ...
@overload
def normalize(value: _OACT) -> tuple[type[_OACT], _OACT]: ...
@overload
def normalize_type(t: _TT) -> _TT: ...
@overload
def normalize_type(t: tuple[_TT, ...]) -> tuple[_TT, ...]: ...

coercions: dict[tuple[type, type], type[int | float | Decimal | datetime]]

def coerce_types(t1: type | SetType, t2: type | SetType) -> type | SetType | None: ...
def are_comparable_types(t1: ExprType, t2: ExprType, op: str | None = "==") -> bool: ...

class TrackedValue:
    obj_ref: weakref.ReferenceType[Entity]

    def __init__(self, obj: Entity, attr: Attribute) -> None: ...
    @classmethod
    def make(cls, obj: Entity | Any, attr: Attribute | Any, value: Any) -> Any: ...
    def _changed_(self) -> None: ...
    def get_untracked(self) -> Any: ...
    attr: Incomplete

def tracked_method(func: Callable[..., _T]) -> Callable[..., _T]: ...

class TrackedDict(TrackedValue, dict):
    def __init__(self, obj: Entity, attr: Attribute, value: dict[str, Any]) -> None: ...
    def __reduce__(self) -> tuple[type[dict], tuple[dict[str, Any]]]: ...
    __setitem__: Incomplete
    __delitem__: Incomplete
    _update: Incomplete

    def update(self, *args, **kwargs) -> None: ...
    setdefault: Incomplete
    pop: Incomplete
    popitem: Incomplete
    clear: Incomplete

    def get_untracked(self) -> dict: ...

class TrackedList(TrackedValue, list):
    def __init__(self, obj: Entity, attr: Attribute, value: list) -> None: ...
    def __reduce__(self) -> tuple[type[list], tuple[list]]: ...
    __setitem__: Incomplete
    __delitem__: Incomplete
    extend: Incomplete
    append: Incomplete
    pop: Incomplete
    remove: Incomplete
    insert: Incomplete
    reverse: Incomplete
    sort: Incomplete
    clear: Incomplete

    def get_untracked(self) -> list: ...

def validate_item(
    item_type: type[str | float], item: str | int | SupportsIndex
) -> str | int | float: ...

class TrackedArray(TrackedList):
    item_type: type[str | int | float]

    def __init__(self, obj: Entity, attr: Attribute, value: list) -> None: ...
    def extend(self, items: Iterable[Any]) -> None: ...
    def append(self, item: Any) -> None: ...
    def insert(self, index, item): ...
    def __setitem__(self, index, item): ...
    def __contains__(self, item: Any) -> bool: ...

class Json:
    wrapped: dict[str, str] | list[str]

    @classmethod
    def default_empty_value(cls) -> dict[Any, Any]: ...
    def __init__(self, wrapped: dict[str, str] | list[str]) -> None: ...
    def __repr__(self): ...

class Array:
    item_type: ClassVar[Any]

    @classmethod
    def default_empty_value(cls) -> list[Any]: ...

class IntArray(Array):
    item_type: ClassVar[type[int]]

class StrArray(Array):
    item_type: ClassVar[type[str]]

class FloatArray(Array):
    item_type: ClassVar[type[float]]

numeric_types: set[type[Numeric]]
comparable_types: set[type[Comparable | Array]]
primitive_types: set[type[Comparable | Array | bytes]]
function_types: set[_FuncType | type]
type_normalization_dict: dict[type, type]
array_types: dict[type[int | str | float], type[Array]]

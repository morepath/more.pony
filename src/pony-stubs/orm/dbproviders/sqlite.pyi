import datetime
import re
from collections.abc import Callable, Iterable, Sequence
from decimal import Decimal
from types import ModuleType
from typing import Any, ClassVar, Literal, NoReturn, TypeVar

from _typeshed import Incomplete

from pony.orm import dbapiprovider, dbschema
from pony.orm.core import (
    Database,
    DbConnection,
    Entity,
    OptAttrValue,
    ParamKey,
    PyType,
    SessionCache,
    TableName,
)
from pony.orm.dbapiprovider import (
    ArrayConverter,
    Converter,
    DBAPIProvider,
    IntConverter,
    Pool,
    wrap_dbapi_exceptions,
)
from pony.orm.ormtypes import TrackedArray, TrackedValue
from pony.orm.sqlbuilding import Param, SqlAst, SQLBuilder, Value
from pony.orm.sqltranslation import SQLTranslator
from pony.utils import localbase

_T = TypeVar("_T")

class SqliteExtensionUnavailable(Exception): ...

NoneType: Incomplete

class SQLiteForeignKey(dbschema.ForeignKey):
    def get_create_command(self) -> NoReturn: ...

class SQLiteSchema(dbschema.DBSchema):
    dialect: ClassVar[str]

def make_overriden_string_func(sqlop: str) -> Callable: ...

class SQLiteTranslator(SQLTranslator):
    dialect: ClassVar[str]
    sqlite_version: ClassVar[tuple[int, int, int]]
    row_value_syntax: ClassVar[bool]
    rowid_support: ClassVar[bool]
    StringMixin_UPPER: ClassVar[Callable[[str], str]]
    StringMixin_LOWER: ClassVar[Callable[[str], str]]

class SQLiteValue(Value):
    def __str__(self): ...

class SQLiteBuilder(SQLBuilder):
    dialect: ClassVar[str]
    value_class: type[Value]

    def __init__(
        self, provider: SQLiteProvider, ast: list[str | list | None]
    ) -> None: ...
    def SELECT_FOR_UPDATE(
        self, nowait: bool, skip_locked: bool, *sections: SqlAst
    ) -> SqlAst: ...
    def INSERT(
        self,
        table_name: str,
        columns: Iterable[str | Iterable],
        values: Iterable[Sequence[str | tuple[int, None, None] | Converter]],
        returning: str | None = None,
    ) -> SqlAst: ...
    def STRING_SLICE(
        self,
        expr: Sequence[str],
        start: Sequence[str | int | Sequence | None] | None,
        stop: Sequence[str | int | Sequence | None] | None,
    ) -> tuple[
        str,
        list[str],
        str,
        Value | list[str] | tuple,
        str,
        Value | list[str] | tuple,
        str,
    ]: ...
    def IN(
        self, expr1: list[str | int | ParamKey | Converter | list[str] | None], x: list
    ) -> str | tuple[Any, str, Any] | tuple[Any, str, list, str]: ...
    def NOT_IN(
        self, expr1: list[str | int | ParamKey | Converter | list[str]], x: list
    ) -> str | tuple[Any, str, Any] | tuple[Any, str, list, str]: ...
    def TODAY(self) -> str: ...
    def NOW(self) -> str: ...
    def YEAR(self, expr: list[str]) -> tuple[str, Any, str]: ...
    def MONTH(self, expr: list[str]) -> tuple[str, Any, str]: ...
    def DAY(self, expr: list[str]) -> tuple[str, Any, str]: ...
    def HOUR(self, expr: list[str]) -> tuple[str, Any, str]: ...
    def MINUTE(self, expr: list[str]) -> tuple[str, Any, str]: ...
    def SECOND(self, expr: list[str]) -> tuple[str, Any, str]: ...
    def datetime_add(
        self, funcname: str, expr: list[str], td: datetime.timedelta
    ) -> tuple[str, str, Any, list[str], str]: ...
    def DATE_ADD(
        self,
        expr: list[str],
        delta: list[str | datetime.timedelta | ParamKey | SQLiteTimedeltaConverter],
    ) -> tuple[str, Any, str, Any, str]: ...
    def DATE_SUB(
        self,
        expr: list[str],
        delta: list[str | datetime.timedelta | ParamKey | SQLiteTimedeltaConverter],
    ) -> tuple[str, Any, str, Any, str]: ...
    def DATE_DIFF(
        self, expr1: list[str | ParamKey | SQLiteDateConverter], expr2: list[str]
    ) -> tuple[str, Any, str, Any, str]: ...
    def DATETIME_ADD(
        self,
        expr: list[str],
        delta: list[str | datetime.timedelta | ParamKey | SQLiteTimedeltaConverter],
    ) -> tuple[str, Any, str, Any, str]: ...
    def DATETIME_SUB(
        self,
        expr: list[str],
        delta: list[str | datetime.timedelta | ParamKey | SQLiteTimedeltaConverter],
    ) -> tuple[str, Any, str, Any, str]: ...
    def DATETIME_DIFF(
        self, expr1: list[str | ParamKey | SQLiteDatetimeConverter], expr2: list[str]
    ) -> tuple[str, Any, str, Any, str]: ...
    def RANDOM(self) -> str: ...
    PY_UPPER: Callable
    PY_LOWER: Callable

    def FLOAT_EQ(self, a, b): ...
    def FLOAT_NE(self, a, b): ...
    def JSON_QUERY(
        self,
        expr: Sequence[str],
        path: Sequence[Sequence[str | int | ParamKey | Converter]],
    ) -> tuple[str, str, str, Any, str, Param | Value, str]: ...
    json_value_type_mapping: dict[type[str | bool | float], str]

    def JSON_VALUE(
        self,
        expr: Sequence[str],
        path: Sequence[Sequence[str | int | ParamKey | Converter]],
        type: type[OptAttrValue] | None = None,
    ) -> (
        tuple[str, str, list[str], str, Value | Param, str]
        | tuple[str, tuple[str, str, list[str], str, Value | Param, str], str, str, str]
    ): ...
    def JSON_NONZERO(
        self, expr: SqlAst
    ) -> tuple[tuple[str, str, str, list[str], str, Value, str], str]: ...
    def JSON_ARRAY_LENGTH(
        self, value: SqlAst
    ) -> (
        tuple[str, str, tuple[str, str, str, list[str], str, Value, str], str]
        | tuple[str, str, list[str], str]
    ): ...
    def JSON_CONTAINS(
        self,
        expr: Sequence[str],
        path: Sequence[Sequence[str]],
        key: Sequence[str | ParamKey | Converter],
    ) -> tuple[str, list[str], str, Param | Value, str, Param | Value, str]: ...
    def ARRAY_INDEX(
        self,
        col: Sequence[str],
        index: Sequence[
            str
            | int
            | Sequence[
                str | int | Sequence[str | int | ParamKey | IntConverter | Sequence]
            ]
            | None
        ],
    ) -> tuple[str, Any, str, Any, str]: ...
    def ARRAY_CONTAINS(
        self, key: Sequence[str | float], not_in: bool, col: Sequence[str]
    ) -> tuple[str, str, Any, str, Any, str]: ...
    def ARRAY_SUBSET(
        self,
        array1: Sequence[str | ParamKey | ArrayConverter | Sequence[str | int]],
        not_in: bool,
        array2: Sequence[str],
    ) -> tuple[str, str, Any, str, Any, str]: ...
    def ARRAY_LENGTH(self, array: Sequence[str]) -> tuple[str, Any, str]: ...
    def ARRAY_SLICE(
        self,
        array: Sequence[str],
        start: Sequence[str | int | Sequence | None] | None,
        stop: Sequence[str | int | Sequence | None] | None,
    ) -> tuple[
        str, Any, str, Any | Literal["null"], str, Any | Literal["null"], str
    ]: ...
    def MAKE_ARRAY(self, *items) -> tuple[str, list, str]: ...
    json1_available: Incomplete

class SQLiteIntConverter(dbapiprovider.IntConverter):
    def sql_type(self) -> str: ...

class SQLiteDecimalConverter(dbapiprovider.DecimalConverter):
    inf: Incomplete
    neg_inf: Incomplete
    NaN: Incomplete

    def sql2py(self, val: Decimal | float | str) -> Decimal: ...
    def py2sql(self, val: Decimal) -> str: ...

class SQLiteDateConverter(dbapiprovider.DateConverter):
    def sql2py(self, val: str | datetime.date) -> datetime.date: ...
    def py2sql(self, val: datetime.date) -> str: ...

class SQLiteTimeConverter(dbapiprovider.TimeConverter):
    def sql2py(self, val): ...
    def py2sql(self, val): ...

class SQLiteTimedeltaConverter(dbapiprovider.TimedeltaConverter):
    def sql2py(self, val): ...
    def py2sql(self, val: datetime.timedelta) -> float: ...

class SQLiteDatetimeConverter(dbapiprovider.DatetimeConverter):
    def sql2py(self, val: str | datetime.datetime) -> datetime.datetime: ...
    def py2sql(self, val: datetime.datetime) -> str: ...

class SQLiteJsonConverter(dbapiprovider.JsonConverter): ...

def dumps(items: object) -> str: ...

class SQLiteArrayConverter(dbapiprovider.ArrayConverter):
    array_types: ClassVar[dict[type[str | float], tuple[str, type[Converter]]]]

    def dbval2val(
        self, dbval: OptAttrValue | Entity, obj: Entity | None = None
    ) -> TrackedArray | list[str | int | float] | None: ...
    def val2dbval(
        self, val: TrackedValue | OptAttrValue, obj: Entity | None = None
    ) -> str: ...

class LocalExceptions(localbase):
    exc_info: tuple | None
    keep_traceback: bool

    def __init__(self) -> None: ...

local_exceptions: LocalExceptions

def keep_exception(func: Callable[..., _T]) -> Callable[..., _T]: ...

class SQLiteProvider(DBAPIProvider):
    dialect: str
    local_exceptions: LocalExceptions
    max_name_len: int
    dbapi_module: ModuleType
    dbschema_cls: type[SQLiteSchema]
    translator_cls: type[SQLiteTranslator]
    sqlbuilder_cls: type[SQLiteBuilder]
    array_converter_cls: type[SQLiteArrayConverter]
    name_before_table: str
    server_version: int | tuple[int, ...] | None
    converter_classes: list[
        tuple[PyType | type[None] | tuple[type[int]], type[Converter]]
    ]

    def __init__(self, database: Database, filename: str, **kwargs) -> None: ...
    @wrap_dbapi_exceptions
    def inspect_connection(self, connection: DbConnection) -> None: ...
    def restore_exception(self) -> None: ...
    def acquire_lock(self) -> None: ...
    def release_lock(self) -> None: ...
    @wrap_dbapi_exceptions
    def set_transaction_mode(
        self, connection: DbConnection, cache: SessionCache
    ) -> None: ...
    def commit(
        self, connection: DbConnection, cache: SessionCache | None = None
    ) -> None: ...
    def rollback(
        self, connection: DbConnection, cache: SessionCache | None = None
    ) -> None: ...
    def drop(
        self, connection: DbConnection, cache: SessionCache | None = None
    ) -> None: ...
    @wrap_dbapi_exceptions
    def release(
        self, connection: DbConnection, cache: SessionCache | None = None
    ) -> None: ...
    def get_pool(
        self,
        is_shared_memory_db: bool,
        filename: str,
        create_db: bool = False,
        **kwargs,
    ) -> SQLitePool: ...
    def table_exists(
        self,
        connection: DbConnection,
        table_name: TableName,
        case_sensitive: bool = True,
    ) -> str | None: ...
    def index_exists(
        self,
        connection: DbConnection,
        table_name: TableName,
        index_name: str,
        case_sensitive: bool = True,
    ) -> str | None: ...
    def _exists(
        self,
        connection: DbConnection,
        table_name: str,
        index_name: str | None = None,
        case_sensitive: bool = True,
    ) -> str | None: ...
    def fk_exists(
        self, connection, table_name, fk_name, case_sensitive: bool = True
    ): ...
    def check_json1(self, connection: DbConnection) -> bool: ...
    pre_transaction_lock: Incomplete
    transaction_lock: Incomplete
    json1_available: Incomplete

provider_cls = SQLiteProvider

def _text_factory(s: bytes) -> str: ...
def make_string_function(
    name: str, base_func: Callable[[object], _T]
) -> Callable[[str], _T | None]: ...

py_upper: Callable[[str], Any]
py_lower: Callable[[str], Any]

def py_json_unwrap(value: str) -> str | None: ...

path_cache: dict[str, tuple[int | str, ...] | None]
json_path_re: re.Pattern[str]

def _parse_path(path: str) -> tuple[int | str, ...] | None: ...
def _traverse(obj: object, keys: Iterable[str | int] | None) -> Any: ...
def _extract(expr, *paths): ...
def py_json_extract(expr, *paths): ...
def py_json_query(expr, path, with_wrapper): ...
def py_json_value(expr, path): ...
def py_json_contains(expr: str, path: str, key: str) -> bool: ...
def py_json_nonzero(expr, path): ...
def py_json_array_length(expr, path=None): ...
def wrap_array_func(func: Callable[..., _T]) -> Callable[..., _T | None]: ...
@wrap_array_func
def py_array_index(array: list, index: int) -> float | None: ...
@wrap_array_func
def py_array_contains(array: list, item: object) -> bool: ...
@wrap_array_func
def py_array_subset(array: list, items: str) -> bool: ...
@wrap_array_func
def py_array_length(array: list) -> int: ...
@wrap_array_func
def py_array_slice(array: list, start: int | None, stop: int | None) -> str: ...
def py_make_array(*items) -> str: ...
def py_string_slice(s: str, start: int | None, end: int | None) -> str: ...

class SQLitePool(Pool):
    def __init__(
        self, is_shared_memory_db: bool, filename: str, create_db: bool, **kwargs
    ) -> None: ...
    def _connect(self) -> None: ...
    def disconnect(self) -> None: ...
    def drop(self, con: DbConnection) -> None: ...
    is_shared_memory_db: Incomplete
    filename: Incomplete
    create_db: Incomplete

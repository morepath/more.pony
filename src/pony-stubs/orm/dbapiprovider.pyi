import json
from collections.abc import Callable, Iterable, Sequence
from datetime import date, datetime, time, timedelta
from decimal import Decimal
from types import ModuleType
from typing import (
    Any,
    ClassVar,
    Concatenate,
    Generic,
    LiteralString,
    ParamSpec,
    Self,
    SupportsFloat,
    SupportsIndex,
    SupportsInt,
    TypeAlias,
    TypeVar,
)
from uuid import UUID

import _typeshed
from _typeshed import Incomplete

from pony.orm.core import (
    Attribute,
    CachedSqlSimple,
    Database,
    DbConnection,
    DbCursor,
    Entity,
    EntityMeta,
    OptAttrValue,
    PyType,
    QueryVars,
    SessionCache,
    Set,
    TableName,
    VarTypes,
)
from pony.orm.dbschema import DBSchema
from pony.orm.ormtypes import Array, Json, LongStr, RawSQLType, TrackedValue
from pony.orm.sqlbuilding import SQLBuilder
from pony.orm.sqltranslation import SQLTranslator
from pony.utils import decorator, localbase

_ExtPyType: TypeAlias = PyType | RawSQLType | type[None]
_T = TypeVar("_T")
_P = ParamSpec("_P")
_OAT_co = TypeVar("_OAT_co", bound=OptAttrValue, covariant=True)

class DBException(Exception):
    def __init__(self, original_exc: Exception, *args) -> None: ...
    original_exc: Incomplete

class Warning(DBException): ...
class Error(DBException): ...
class InterfaceError(Error): ...
class DatabaseError(Error): ...
class DataError(DatabaseError): ...
class OperationalError(DatabaseError): ...
class IntegrityError(DatabaseError): ...
class InternalError(DatabaseError): ...
class ProgrammingError(DatabaseError): ...
class NotSupportedError(DatabaseError): ...

@decorator
def wrap_dbapi_exceptions(
    func: Callable[Concatenate[DBAPIProvider, _P], _T],
    provider: DBAPIProvider,
    /,
    *args: _P.args,
    **kwargs: _P.kwargs,
) -> _T: ...
def unexpected_args(attr, args): ...

version_re: Incomplete

def get_version_tuple(s: str) -> tuple[int, ...] | None: ...

class DBAPIProvider:
    database: Database | None
    pool: Pool
    server_version: int | tuple[int, ...] | None
    paramstyle: str
    quote_char: str
    max_params_count: int
    max_name_len: int
    table_if_not_exists_syntax: bool
    index_if_not_exists_syntax: bool
    max_time_precision: int
    default_time_precision: int
    uint64_support: bool
    varchar_default_max_len: int | None
    dialect: str | _typeshed.MaybeNone
    dbapi_module: ModuleType | _typeshed.MaybeNone
    dbschema_cls: type[DBSchema] | _typeshed.MaybeNone
    translator_cls: type[SQLTranslator] | _typeshed.MaybeNone
    sqlbuilder_cls: type[SQLBuilder] | _typeshed.MaybeNone
    array_converter_cls: type[ArrayConverter] | _typeshed.MaybeNone
    name_before_table: str
    default_schema_name: str | _typeshed.MaybeNone
    fk_types: dict[str, str]

    def __init__(self, _database: Database | None, *args, **kwargs) -> None: ...
    @wrap_dbapi_exceptions
    def inspect_connection(self, connection: DbConnection) -> None: ...
    def normalize_name(self, name: str) -> str: ...
    def get_default_entity_table_name(self, entity: EntityMeta) -> str: ...
    def get_default_m2m_table_name(self, attr: Set, reverse: Set) -> str: ...
    def get_default_column_names(
        self, attr: Attribute, reverse_pk_columns: list[str] | None = None
    ) -> list[str]: ...
    def get_default_m2m_column_names(self, entity: EntityMeta) -> list[str]: ...
    def get_default_index_name(
        self,
        table_name: TableName,
        column_names: Iterable[str],
        is_pk: bool = False,
        is_unique: bool | None = False,
        m2m: bool = False,
    ) -> str: ...
    def get_default_fk_name(
        self,
        child_table_name: TableName,
        parent_table_name: TableName,
        child_column_names: Iterable[str],
    ) -> str: ...
    def split_table_name(self, table_name: TableName) -> tuple[str, str]: ...
    def base_name(self, name: TableName) -> str: ...
    def quote_name(self, name: str | Iterable[str]) -> str: ...
    def format_table_name(self, name: TableName) -> str: ...
    def normalize_vars(self, vars: QueryVars, vartypes: VarTypes) -> None: ...
    def ast2sql(self, ast: list) -> CachedSqlSimple: ...
    def should_reconnect(self, exc: Exception) -> bool: ...
    @wrap_dbapi_exceptions
    def connect(self) -> tuple[DbConnection, bool]: ...
    @wrap_dbapi_exceptions
    def set_transaction_mode(self, connection, cache): ...
    @wrap_dbapi_exceptions
    def commit(
        self, connection: DbConnection, cache: SessionCache | None = None
    ) -> None: ...
    @wrap_dbapi_exceptions
    def rollback(
        self, connection: DbConnection, cache: SessionCache | None = None
    ) -> None: ...
    @wrap_dbapi_exceptions
    def release(
        self, connection: DbConnection, cache: SessionCache | None = None
    ) -> None: ...
    @wrap_dbapi_exceptions
    def drop(
        self, connection: DbConnection, cache: SessionCache | None = None
    ) -> None: ...
    @wrap_dbapi_exceptions
    def disconnect(self) -> None: ...
    @wrap_dbapi_exceptions
    def execute(
        self,
        cursor: DbCursor,
        sql: str,
        arguments: Sequence | None = None,
        returning_id: bool = False,
    ) -> int | _typeshed.MaybeNone: ...
    converter_classes: list[
        tuple[PyType | type[None] | tuple[type[int]], type[Converter]]
    ]

    def _get_converter_type_by_py_type(
        self, py_type: _ExtPyType
    ) -> type[Converter]: ...
    def get_converter_by_py_type(self, py_type: _ExtPyType) -> Converter: ...
    def get_converter_by_attr(self, attr: Attribute) -> Converter: ...
    def get_pool(self, *args, **kwargs) -> Pool: ...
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
    def fk_exists(
        self,
        connection: DbConnection,
        table_name: TableName,
        fk_name: str,
        case_sensitive: bool = True,
    ) -> str | None: ...
    def table_has_data(
        self, connection: DbConnection, table_name: TableName
    ) -> bool: ...
    def disable_fk_checks(self, connection): ...
    def enable_fk_checks(self, connection, prev_state): ...
    def drop_table(self, connection: DbConnection, table_name: TableName) -> None: ...

class Pool(localbase):
    args: tuple
    con: DbConnection | _typeshed.MaybeNone
    dbapi_module: ModuleType
    kwargs: dict[str, Any]
    pid: int | _typeshed.MaybeNone
    forked_connections: ClassVar[list[tuple[DbConnection, int]]]

    def __init__(self, dbapi_module: ModuleType, *args, **kwargs) -> None: ...
    def connect(self) -> tuple[DbConnection, bool]: ...
    def _connect(self): ...
    def release(self, con: DbConnection) -> None: ...
    def drop(self, con: DbConnection) -> None: ...
    def disconnect(self) -> None: ...

class Converter(Generic[_OAT_co]):
    provider: DBAPIProvider
    py_type: type
    EQ: ClassVar[LiteralString]
    NE: ClassVar[LiteralString]
    optimistic: ClassVar[bool]

    def __deepcopy__(self, memo: dict[int, object]) -> Self: ...
    def __init__(
        self,
        provider: DBAPIProvider,
        py_type: type,
        attr: Attribute[_OAT_co] | None = None,
    ) -> None: ...
    def init(self, kwargs: dict[str, Any]) -> None: ...
    def validate(
        self, val: Any, obj: Any | None = None
    ) -> OptAttrValue | TrackedValue | list: ...
    def py2sql(self, val: Any) -> OptAttrValue: ...
    def sql2py(self, val: str | Any, /) -> OptAttrValue: ...
    def val2dbval(
        self, val: OptAttrValue | TrackedValue, obj: Entity | None = None
    ) -> Any: ...
    def dbval2val(
        self, dbval: OptAttrValue | Entity, obj: Entity | _typeshed.MaybeNone = None
    ) -> Any: ...
    def dbvals_equal(self, x: Any, y: Any) -> bool: ...
    def get_sql_type(self, attr: Attribute | None = None) -> str: ...
    def sql_type(self) -> Any: ...
    def get_fk_type(self, sql_type: str) -> str: ...
    attr: Incomplete

class NoneConverter(Converter):
    py_type: type[None]

    def __init__(
        self, provider: DBAPIProvider, py_type: type[None], attr: None = None
    ) -> None: ...
    def get_sql_type(self, attr=None): ...
    def get_fk_type(self, sql_type): ...

class BoolConverter(Converter):
    py_type: type[bool]

    def validate(self, val: bool | int, obj: Entity | None = None) -> bool: ...
    def sql2py(self, val: object) -> bool: ...
    def sql_type(self) -> str: ...

class StrConverter(Converter):
    autostrip: bool
    db_encoding: str | None
    max_len: int | None
    py_type: type[str | LongStr]

    def __init__(
        self,
        provider: DBAPIProvider,
        py_type: type[str | LongStr],
        attr: Attribute | None = None,
    ) -> None: ...
    def init(self, kwargs: dict[str, Any]) -> None: ...
    def validate(
        self, val: str, obj: Entity | None = None
    ) -> str | _typeshed.MaybeNone: ...
    def sql_type(self) -> str: ...

class IntConverter(Converter):
    signed_types: dict[int | None, str]
    unsigned_types: dict[int | None, str] | None
    py_type: type[int]

    def init(self, kwargs: dict[str, Any]) -> None: ...
    def validate(
        self, val: int | SupportsIndex | str, obj: Entity | None = None
    ) -> int: ...
    def sql2py(self, val: int | str | SupportsInt | SupportsIndex) -> int: ...
    def sql_type(self) -> str: ...
    min_val: Incomplete
    max_val: Incomplete
    size: Incomplete
    unsigned: Incomplete

class RealConverter(Converter):
    py_type: type[float]
    default_tolerance: ClassVar[float]

    def init(self, kwargs: dict[str, Any]) -> None: ...
    def validate(
        self,
        val: float | str | SupportsFloat | SupportsIndex,
        obj: Entity | None = None,
    ) -> float: ...
    def dbvals_equal(self, x, y): ...
    def sql2py(self, val: float | str | SupportsFloat | SupportsIndex) -> float: ...
    def sql_type(self) -> str: ...
    min_val: Incomplete
    max_val: Incomplete
    tolerance: Incomplete

class DecimalConverter(Converter):
    py_type: type[Decimal]

    def __init__(
        self,
        provider: DBAPIProvider,
        py_type: type[Decimal],
        attr: Attribute | None = None,
    ) -> None: ...
    def init(self, kwargs: dict[str, Any]) -> None: ...
    def validate(
        self, val: Decimal | float | str, obj: Entity | None = None
    ) -> Decimal: ...
    def sql2py(self, val: Decimal | float | str) -> Decimal: ...
    def sql_type(self) -> str: ...
    exp: Decimal | None
    precision: Incomplete
    scale: Incomplete
    min_val: Incomplete
    max_val: Incomplete

class BlobConverter(Converter):
    py_type: type[bytes]

    def validate(self, val: bytes | str, obj: Entity | None = None) -> bytes: ...
    def sql2py(self, val: bytes | str | Any) -> bytes: ...
    def sql_type(self) -> str: ...

class DateConverter(Converter):
    py_type: type[date]

    def validate(self, val: date | str, obj: Entity | None = None) -> date: ...
    def sql2py(self, val: date | str) -> date: ...
    def sql_type(self) -> str: ...

class ConverterWithMicroseconds(Converter):
    precision: int | None
    sql_type_name: LiteralString

    def __init__(
        self,
        provider: DBAPIProvider,
        py_type: type[datetime | time | timedelta],
        attr: Attribute | None = None,
    ) -> None: ...
    def init(self, kwargs: dict[str, Any]) -> None: ...
    def round_microseconds_to_precision(
        self, microseconds: int, precision: int
    ) -> int | None: ...
    def sql_type(self) -> str: ...

class TimeConverter(ConverterWithMicroseconds):
    py_type: type[time]
    sql_type_name: LiteralString

    def validate(self, val: time | str, obj: Entity | None = None) -> time: ...
    def sql2py(self, val: time | str) -> time: ...

class TimedeltaConverter(ConverterWithMicroseconds):
    py_type: type[timedelta]
    sql_type_name: LiteralString

    def validate(
        self, val: timedelta | str, obj: Entity | None = None
    ) -> timedelta: ...
    def sql2py(self, val: timedelta | str) -> timedelta: ...

class DatetimeConverter(ConverterWithMicroseconds):
    py_type: type[datetime]
    sql_type_name: LiteralString

    def validate(self, val: datetime | str, obj: Entity | None = None) -> datetime: ...
    def sql2py(self, val: datetime | str) -> datetime: ...

class UuidConverter(Converter):
    py_type: type[UUID]

    def __init__(self, provider, py_type, attr=None): ...
    def validate(
        self, val: UUID | bytes | str | int, obj: Entity | None = None
    ) -> UUID: ...
    def py2sql(self, val): ...
    def sql_type(self) -> str: ...

class JsonConverter(Converter):
    py_type: type[Json]
    json_kwargs: ClassVar[dict[str, Any]]

    class JsonEncoder(json.JSONEncoder):
        def default(self, o: Any) -> dict[str, str] | list[str]: ...

    def validate(self, val: Any, obj: Entity | None = None) -> TrackedValue: ...
    def val2dbval(self, val: Any, obj: Entity | None = None) -> str: ...
    def dbval2val(
        self, dbval: OptAttrValue | Entity, obj: Entity | None = None
    ) -> Any: ...
    def dbvals_equal(self, x, y): ...
    def sql_type(self) -> str: ...

class ArrayConverter(Converter):
    array_types: ClassVar[dict[type[str | float], tuple[str, type[Converter]]]]
    py_type: type[Array]

    def __init__(
        self,
        provider: DBAPIProvider,
        py_type: type[Array],
        attr: Attribute | None = None,
    ) -> None: ...
    def validate(
        self, val: object, obj: Entity | None = None
    ) -> TrackedValue | list: ...
    def dbval2val(
        self, dbval: OptAttrValue | Entity, obj: Entity | None = None
    ) -> Any: ...
    def val2dbval(
        self, val: TrackedValue | OptAttrValue, obj: Entity | None = None
    ) -> str | list[OptAttrValue] | None: ...
    def sql_type(self) -> str: ...
    item_converter: Incomplete

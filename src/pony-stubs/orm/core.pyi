import ast
import datetime
import logging
import types
from collections import defaultdict
from collections.abc import (
    Callable,
    Coroutine,
    Generator,
    Iterable,
    Iterator,
    Mapping,
    Sequence,
)
from contextlib import contextmanager
from decimal import Decimal
from io import StringIO
from threading import RLock
from typing import (
    Any,
    ClassVar,
    Generic,
    Literal,
    LiteralString,
    ParamSpec,
    Protocol,
    Self,
    TextIO,
    TypeAlias,
    TypeVar,
    overload,
)
from typing_extensions import TypeVar as _TypeVarWithDefault
from uuid import UUID

import _typeshed
from _typeshed import Incomplete

import pony
from pony.orm.asttranslation import TranslationError as TranslationError
from pony.orm.dbapiprovider import (
    Converter,
    DatabaseError,
    DataError,
    DBAPIProvider,
    DBException,
    Error,
    IntegrityError,
    InterfaceError,
    InternalError,
    NotSupportedError,
    OperationalError,
    ProgrammingError,
    Warning,
)
from pony.orm.dbschema import DBSchema, Table
from pony.orm.ormtypes import (
    Array,
    FloatArray,
    FuncType,
    IntArray,
    Json,
    LongStr,
    LongUnicode,
    MethodType,
    QueryType,
    RawSQL,
    RawSQLType,
    SetType,
    StrArray,
    TrackedValue,
    raw_sql,
)
from pony.orm.sqlbuilding import SqlAst
from pony.orm.sqltranslation import SQLTranslator
from pony.py23compat import buffer as buffer
from pony.py23compat import unicode
from pony.utils import (
    HashableDict,
    between,
    coalesce,
    concat,
    cut_traceback,
    decorator,
    localbase,
)

Numeric: TypeAlias = bool | int | float | Decimal
_DateTime: TypeAlias = (
    datetime.datetime | datetime.date | datetime.time | datetime.timedelta
)
Comparable: TypeAlias = str | Numeric | _DateTime | UUID | Array
SingleAttrValue: TypeAlias = str | Numeric | _DateTime | UUID | Json | bytes
AttrValue: TypeAlias = SingleAttrValue | Array
OptAttrValue: TypeAlias = AttrValue | None
_UniqueAttrValue: TypeAlias = (
    str | bool | int | Decimal | _DateTime | UUID | Json | bytes | Array
)
_PkValue: TypeAlias = _UniqueAttrValue | Entity | tuple[_UniqueAttrValue | Entity, ...]
_KeyValue: TypeAlias = OptAttrValue | Entity | Sequence[OptAttrValue | Entity]
PyType: TypeAlias = type[AttrValue]
ConstType: TypeAlias = type[bytes | Decimal | _DateTime]
Constant: TypeAlias = (
    str | Numeric | _DateTime | Json | bytes | types.EllipsisType | None
)
CodeKey: TypeAlias = str | int
VarKey: TypeAlias = tuple[int, str, CodeKey] | int
VarType: TypeAlias = (
    EntityMeta
    | PyType
    | SetType
    | FuncType
    | MethodType
    | QueryType
    | RawSQLType
    | type[None]
)
ExprType: TypeAlias = VarType | tuple[VarType, ...]
VarTypes: TypeAlias = HashableDict[VarKey, ExprType] | dict[VarKey, ExprType]
QueryVars: TypeAlias = dict[
    VarKey, Query | QueryResult | QueryResultIterator | SetIterator | EntityMeta
]
_AvDict: TypeAlias = dict[Attribute, OptAttrValue | Entity]
AttrOffsets: TypeAlias = dict[Attribute, list[int]]
AdapterValue: TypeAlias = bool | int | float | bytes | str | None
AdapterResult: TypeAlias = tuple[AdapterValue, ...] | dict[str, AdapterValue]
Adapter: TypeAlias = Callable[[Any], AdapterResult]
CachedSqlSimple: TypeAlias = tuple[str, Adapter]
_CachedSql: TypeAlias = tuple[str, Adapter, AttrOffsets | None]
DbRow: TypeAlias = Sequence[OptAttrValue]
_DbTypeCode: TypeAlias = Any
_DbCursorDescription: TypeAlias = tuple[
    str, _DbTypeCode, int | None, int | None, int | None, int | None, bool | None
]
ParamKey: TypeAlias = tuple[VarKey | int, int | None, int | None]
QueryKey: TypeAlias = HashableDict[str, Any]
TableName: TypeAlias = str | tuple[str, str]
_OAET_co = _TypeVarWithDefault(
    "_OAET_co", bound=OptAttrValue | Entity, covariant=True, default=Any
)
_AET_co = _TypeVarWithDefault(
    "_AET_co", bound=AttrValue | Entity, covariant=True, default=Any
)
_ET_co = _TypeVarWithDefault("_ET_co", bound=Entity, covariant=True, default=Any)
_OAT_co = TypeVar("_OAT_co", bound=OptAttrValue, covariant=True)
_AT_co = TypeVar("_AT_co", bound=AttrValue, covariant=True)
_ET = TypeVar("_ET", bound=Entity)
_AT = TypeVar("_AT", bound=AttrValue)
_CT = TypeVar("_CT", bound=Coroutine)
_GT = TypeVar("_GT", bound=Generator)
_P = ParamSpec("_P")
_T = TypeVar("_T")
_QueryT = TypeVar("_QueryT")
_QueryArgs: TypeAlias = (
    tuple[_QueryT]
    | tuple[_QueryT, dict[str, Any]]
    | tuple[_QueryT, dict[str, Any], Mapping[str, object] | None]
)

class DbCursor(Protocol):
    arraysize: int

    @property
    def description(self) -> Sequence[_DbCursorDescription]: ...
    @property
    def rowcount(self) -> int: ...
    @property
    def lastrowid(self) -> int | None: ...
    def execute(
        self, sql: str, arguments: Sequence | Mapping[str, Any] = ..., /
    ) -> object: ...
    def executemany(self, sql: str, arguments: Sequence[Sequence], /) -> object: ...
    def fetchone(self) -> DbRow | None: ...
    def fetchmany(self, size: int = ..., /) -> Sequence[DbRow]: ...
    def fetchall(self) -> Sequence[DbRow]: ...
    def var(
        self, typ: type, size: int, arrazsize: int, /, outconverter: Callable
    ) -> Any: ...

class DbConnection(Protocol):
    autocommit: bool
    server_version: int | tuple[int, ...] | _typeshed.MaybeNone

    def close(self) -> object: ...
    def commit(self) -> object: ...
    def rollback(self): ...
    def cursor(self) -> DbCursor: ...
    def executescript(self, sql: str, /) -> None: ...

__all__ = [
    "JOIN",
    "BindingError",
    "CacheIndexError",
    "CommitException",
    "ConnectionClosedError",
    "ConstraintError",
    "DBException",
    "DBSchemaError",
    "DataError",
    "Database",
    "DatabaseContainsIncorrectEmptyValue",
    "DatabaseContainsIncorrectValue",
    "DatabaseError",
    "DatabaseSessionIsOver",
    "Discriminator",
    "ERDiagramError",
    "Error",
    "ExprEvalError",
    "FloatArray",
    "IntArray",
    "IntegrityError",
    "InterfaceError",
    "InternalError",
    "IsolationError",
    "Json",
    "LongStr",
    "LongUnicode",
    "MappingError",
    "MultipleObjectsFoundError",
    "MultipleRowsFound",
    "NotSupportedError",
    "ObjectNotFound",
    "OperationWithDeletedObjectError",
    "OperationalError",
    "OptimisticCheckError",
    "Optional",
    "OrmError",
    "PermissionError",
    "PonyRuntimeWarning",
    "PrimaryKey",
    "ProgrammingError",
    "Required",
    "RollbackException",
    "RowNotFound",
    "Set",
    "StrArray",
    "TableDoesNotExist",
    "TableIsNotEmpty",
    "TooManyObjectsFoundError",
    "TooManyRowsFound",
    "TransactionError",
    "TransactionIntegrityError",
    "TranslationError",
    "UnexpectedError",
    "UnrepeatableReadError",
    "UnresolvableCyclicDependency",
    "Warning",
    "avg",
    "between",
    "buffer",
    "coalesce",
    "commit",
    "composite_index",
    "composite_key",
    "concat",
    "count",
    "db_session",
    "delete",
    "desc",
    "distinct",
    "exists",
    "flush",
    "get",
    "get_current_user",
    "get_object_labels",
    "get_user_groups",
    "get_user_roles",
    "group_concat",
    "has_perm",
    "left_join",
    "make_proxy",
    "max",
    "min",
    "obj_labels_getter",
    "perm",
    "pony",
    "raw_sql",
    "rollback",
    "select",
    "set_current_user",
    "set_sql_debug",
    "show",
    "sql_debug",
    "sql_debugging",
    "sum",
    "unicode",
    "user_groups_getter",
    "user_roles_getter",
    "with_transaction",
]
suppress_debug_change: bool

def sql_debug(value: bool) -> None: ...
def set_sql_debug(debug: bool = True, show_values: bool | None = None) -> None: ...

orm_logger: Incomplete
sql_logger: Incomplete
orm_log_level = logging.INFO

def log_orm(msg: str) -> None: ...
def log_sql(sql: str, arguments: tuple | list | dict | None = None) -> None: ...
def format_arguments(arguments: tuple | list | dict) -> str: ...
def args2str(args: tuple | list | dict) -> str: ...

adapted_sql_cache: dict[tuple[str, str], tuple[str, types.CodeType]]
string2ast_cache: dict[str, ast.expr]

class OrmError(Exception): ...
class ERDiagramError(OrmError): ...
class DBSchemaError(OrmError): ...
class MappingError(OrmError): ...
class BindingError(OrmError): ...
class TableDoesNotExist(OrmError): ...
class TableIsNotEmpty(OrmError): ...
class ConstraintError(OrmError): ...
class CacheIndexError(OrmError): ...
class RowNotFound(OrmError): ...
class MultipleRowsFound(OrmError): ...
class TooManyRowsFound(OrmError): ...
class PermissionError(OrmError): ...

class ObjectNotFound(OrmError):
    entity: EntityMeta
    pkval: _PkValue | None

    def __init__(self, entity: EntityMeta, pkval: _PkValue | None = None) -> None: ...

class MultipleObjectsFoundError(OrmError): ...
class TooManyObjectsFoundError(OrmError): ...
class OperationWithDeletedObjectError(OrmError): ...
class TransactionError(OrmError): ...
class ConnectionClosedError(TransactionError): ...

class TransactionIntegrityError(TransactionError):
    original_exc: Exception | None

    def __init__(self, msg: str, original_exc: Exception | None = None) -> None: ...

class CommitException(TransactionError):
    exceptions: Iterable[Exception]

    def __init__(self, msg: str, exceptions: Iterable[Exception]) -> None: ...

class PartialCommitException(TransactionError):
    exceptions: Iterable[Exception]

    def __init__(self, msg: str, exceptions: Iterable[Exception]) -> None: ...

class RollbackException(TransactionError):
    exceptions: Iterable[Exception]

    def __init__(self, msg: str, exceptions: Iterable[Exception]) -> None: ...

class DatabaseSessionIsOver(TransactionError): ...

TransactionRolledBack = DatabaseSessionIsOver

class IsolationError(TransactionError): ...
class UnrepeatableReadError(IsolationError): ...
class OptimisticCheckError(IsolationError): ...
class UnresolvableCyclicDependency(TransactionError): ...

class UnexpectedError(TransactionError):
    original_exc: Exception

    def __init__(self, msg: str, original_exc: Exception) -> None: ...

class ExprEvalError(TranslationError):
    cause: Exception

    def __init__(self, src: str, cause: Exception) -> None: ...

class PonyInternalException(Exception): ...
class OptimizationFailed(PonyInternalException): ...

class UseAnotherTranslator(PonyInternalException):
    translator: SQLTranslator

    def __init__(self, translator: SQLTranslator) -> None: ...

class PonyRuntimeWarning(RuntimeWarning): ...
class DatabaseContainsIncorrectValue(PonyRuntimeWarning): ...
class DatabaseContainsIncorrectEmptyValue(DatabaseContainsIncorrectValue): ...

def adapt_sql(sql, paramstyle): ...

class PrefetchContext:
    database: Database | None
    attrs_to_prefetch_dict: dict[EntityMeta, set[Attribute] | frozenset[Attribute]]
    entities_to_prefetch: set[EntityMeta]
    relations_to_prefetch_cache: dict[EntityMeta, tuple[Attribute, ...]]

    def __init__(self, database: Database | None = None) -> None: ...
    def copy(self) -> PrefetchContext: ...
    def __enter__(self) -> None: ...
    def __exit__(
        self,
        exc_type: type[BaseException] | None,
        exc_val: BaseException | None,
        exc_tb: types.TracebackType | None,
    ) -> None: ...
    def get_frozen_attrs_to_prefetch(
        self, entity: EntityMeta
    ) -> frozenset[Attribute]: ...
    def get_relations_to_prefetch(
        self, entity: EntityMeta
    ) -> tuple[Attribute, ...]: ...

class Local(localbase):
    db2cache: dict[Database, SessionCache]
    db_context_counter: int
    db_session: DBSessionContextManager | None
    debug: bool
    debug_stack: list[tuple[bool, bool | None]]
    perms_context: tuple[Database, set[Attribute | EntityMeta]] | None
    prefetch_context_stack: list[PrefetchContext]
    show_values: bool | None

    def __init__(self) -> None: ...
    @property
    def prefetch_context(self) -> PrefetchContext | None: ...
    def push_debug_state(self, debug, show_values): ...
    def pop_debug_state(self): ...
    user_groups_cache: dict[Any, frozenset[str]]
    user_roles_cache: defaultdict[Any, dict[Any, frozenset[str]]]
    current_user: Incomplete

local: Local

def _get_caches() -> list[SessionCache]: ...
@cut_traceback
def flush() -> None: ...
def transact_reraise(exc_class, exceptions): ...
def rollback_and_reraise(exc_info): ...
@cut_traceback
def commit() -> None: ...
@cut_traceback
def rollback() -> None: ...

class DBSessionContextManager:
    allowed_exceptions: Iterable[type[Exception]] | Callable
    ddl: bool
    immediate: bool
    optimistic: bool
    retry: int
    retry_exceptions: Iterable[type[Exception]] | Callable
    serializable: bool
    show_values: bool | None
    sql_debug: bool | None
    strict: bool

    def __init__(
        self,
        retry: int = 0,
        immediate: bool = False,
        ddl: bool = False,
        serializable: bool = False,
        strict: bool = False,
        optimistic: bool = True,
        retry_exceptions: Iterable[type[Exception]] | Callable = ...,
        allowed_exceptions: Iterable[type[Exception]] | Callable = ...,
        sql_debug: bool | None = None,
        show_values: bool | None = None,
    ) -> None: ...
    @overload
    def __call__(self, /, **kwargs) -> Self: ...
    @overload
    def __call__(self, func: Callable[_P, _T], /) -> Callable[_P, _T]: ...
    def __enter__(self) -> None: ...
    def _enter(self) -> None: ...
    def __exit__(
        self,
        exc_type: type[BaseException] | None = None,
        exc: BaseException | None = None,
        tb: types.TracebackType | None = None,
    ) -> None: ...
    def _commit_or_rollback(
        self,
        exc_type: type[BaseException] | None,
        exc: BaseException | None,
        tb: types.TracebackType | None,
    ) -> None: ...
    def _wrap_function(self, func: Callable[_P, _T]) -> Callable[_P, _T]: ...
    @overload
    def _wrap_coroutine_or_generator_function(
        self, gen_func: Callable[_P, _CT]
    ) -> Callable[_P, _CT]: ...
    @overload
    def _wrap_coroutine_or_generator_function(
        self, gen_func: Callable[_P, _GT]
    ) -> Callable[_P, _GT]: ...

db_session: DBSessionContextManager

class SQLDebuggingContextManager:
    def __init__(self, debug: bool = True, show_values: bool | None = None) -> None: ...
    @overload
    def __call__(self, debug: bool = True, show_values: bool | None = None) -> Self: ...
    @overload
    def __call__(self, func: Callable[_P, _T], /) -> Callable[_P, _T]: ...
    def __enter__(self) -> None: ...
    def __exit__(
        self,
        exc_type: type[BaseException] | None = None,
        exc: BaseException | None = None,
        tb: types.TracebackType | None = None,
    ) -> None: ...
    def _wrap_function(self, func: Callable[_P, _T]) -> Callable[_P, _T]: ...
    def _wrap_generator_function(
        self, gen_func: Callable[_P, _T]
    ) -> Callable[_P, _T]: ...
    debug: Incomplete
    show_values: Incomplete

sql_debugging: SQLDebuggingContextManager

def throw_db_session_is_over(
    action: str, obj: Entity, attr: Attribute | None = None
): ...
def with_transaction(*args, **kwargs): ...
@decorator
def db_decorator(func: Callable[_P, _T], *args, **kwargs) -> _T: ...

known_providers: Incomplete

class OnConnectDecorator:
    provider: str | None
    database: Database

    @staticmethod
    def check_provider(provider: str | None) -> None: ...
    def __init__(self, database: Database, provider: str | None) -> None: ...
    @overload
    def __call__(self, func: str, provider: None = None) -> Self: ...
    @overload
    def __call__(
        self, func: Callable | None = None, provider: str | None = None
    ) -> Self: ...

db_id_counter: Incomplete

class Database:
    _Entity: TypeAlias = Entity
    _constructed_sql_cache: dict[HashableDict, _CachedSql | CachedSqlSimple]
    _dblocal: DbLocal
    _global_stats: dict[str | None, QueryStat]
    _global_stats_lock: RLock
    _insert_cache: dict[tuple[TableName, ...], CachedSqlSimple]
    _on_connect_funcs: list[tuple[Callable, str | None]]
    _translator_cache: dict[QueryKey, SQLTranslator]
    entities: dict[str, EntityMeta]
    id: int
    on_connect: OnConnectDecorator
    priority: int
    provider: DBAPIProvider | _typeshed.MaybeNone
    provider_name: str | None
    schema: DBSchema | _typeshed.MaybeNone
    Entity: type[_Entity]

    def __deepcopy__(self, memo: dict[int, object]) -> Self: ...
    def __getattr__(self, name: str) -> EntityMeta: ...
    @cut_traceback
    def __init__(self, *args, **kwargs) -> None: ...
    def call_on_connect(self, con: DbConnection) -> None: ...
    @cut_traceback
    def bind(self, *args: Any, **kwargs: Any) -> None: ...
    def _bind(self, *args: Any, **kwargs: Any) -> None: ...
    @property
    def last_sql(self) -> str | _typeshed.MaybeNone: ...
    @property
    def local_stats(self) -> dict[str | None, QueryStat]: ...
    def _update_local_stat(self, sql: str, query_start_time: float) -> None: ...
    def merge_local_stats(self) -> None: ...
    @property
    def global_stats(self) -> dict[str | None, QueryStat]: ...
    @property
    def global_stats_lock(self): ...
    @cut_traceback
    def get_connection(self) -> DbConnection: ...
    @cut_traceback
    def disconnect(self) -> None: ...
    def _get_cache(self) -> SessionCache: ...
    @cut_traceback
    def flush(self) -> None: ...
    @cut_traceback
    def commit(self) -> None: ...
    @cut_traceback
    def rollback(self) -> None: ...
    @cut_traceback
    def execute(
        self,
        sql: str,
        globals: dict[str, Any] | None = None,
        locals: Mapping[str, object] | None = None,
    ) -> DbCursor: ...
    def _exec_raw_sql(
        self,
        sql: str,
        globals: dict[str, Any] | None,
        locals: Mapping[str, object] | None,
        frame_depth: int,
        start_transaction: bool = False,
    ) -> DbCursor: ...
    @cut_traceback
    def select(
        self,
        sql: str,
        globals: dict[str, Any] | None = None,
        locals: Mapping[str, object] | None = None,
        frame_depth: int = 0,
    ) -> list[tuple[OptAttrValue, ...]] | list[OptAttrValue]: ...
    @cut_traceback
    def get(
        self,
        sql: str,
        globals: dict[str, Any] | None = None,
        locals: Mapping[str, object] | None = None,
    ) -> OptAttrValue | tuple[OptAttrValue, ...]: ...
    @cut_traceback
    def exists(
        self,
        sql: str,
        globals: dict[str, Any] | None = None,
        locals: Mapping[str, object] | None = None,
    ) -> bool: ...
    @cut_traceback
    def insert(
        self,
        table_name: TableName | EntityMeta | type[Collection] | Set,
        returning: str | None = None,
        **kwargs,
    ) -> int | None: ...
    def _ast2sql(self, sql_ast: list) -> tuple[str, Callable]: ...
    @overload
    def _exec_sql(
        self,
        sql: str,
        arguments: Any | None = None,
        *,
        returning_id: Literal[False] = False,
        start_transaction: bool = False,
    ) -> DbCursor: ...
    @overload
    def _exec_sql(
        self,
        sql: str,
        arguments: Any | None = None,
        *,
        returning_id: Literal[True],
        start_transaction: bool = False,
    ) -> int: ...
    @cut_traceback
    def generate_mapping(
        self,
        filename: str | None = None,
        check_tables: bool = True,
        create_tables: bool = False,
    ) -> None: ...
    @cut_traceback
    @db_session(ddl=True)
    def drop_table(
        self,
        table_name: TableName,
        if_exists: bool = False,
        with_all_data: bool = False,
    ) -> None: ...
    def _get_table_name(
        self, table_name: TableName | EntityMeta | Set
    ) -> TableName: ...
    @cut_traceback
    @db_session(ddl=True)
    def drop_all_tables(self, with_all_data: bool = False) -> None: ...
    def _drop_tables(
        self,
        table_names: Iterable[TableName],
        if_exists: bool,
        with_all_data: bool,
        try_normalized: bool = False,
    ) -> None: ...
    @cut_traceback
    @db_session(ddl=True)
    def create_tables(self, check_tables: bool = False) -> None: ...
    @cut_traceback
    @db_session()
    def check_tables(self) -> None: ...
    @contextmanager
    def set_perms_for(self, *entities): ...
    def _get_schema_dict(self): ...
    def _get_schema_json(self): ...
    @cut_traceback
    def to_json(
        self,
        data: _Entity | QueryResult,
        include: Iterable[Attribute] = ...,
        exclude: Iterable[Attribute] = ...,
        converter: Callable | None = None,
        with_schema: bool = True,
        schema_hash: str | None = None,
    ) -> str: ...
    @cut_traceback
    @db_session
    def from_json(self, changes, observer: Callable[..., Any] | None = None): ...

def basic_converter(x): ...
@cut_traceback
def perm(*args, **kwargs): ...
def _split_names(typename, names): ...
def pop_names_from_kwargs(typename, kwargs, *kwnames): ...

class AccessRule:
    def __init__(self, database, entities, permissions, groups, roles, labels): ...
    def exclude(self, *args): ...
    database: Incomplete
    entities: Incomplete
    permissions: Incomplete
    groups: Incomplete
    roles: Incomplete
    labels: Incomplete
    entities_to_exclude: Incomplete
    attrs_to_exclude: Incomplete

@cut_traceback
def has_perm(user, perm, x): ...
def can_view(user, x): ...
def can_edit(user, x): ...
def can_create(user, x): ...
def can_delete(user, x): ...
def get_current_user(): ...
def set_current_user(user): ...

anybody_frozenset: Incomplete

def get_user_groups(user): ...
def get_user_roles(user, obj): ...
def get_object_labels(obj): ...

usergroup_functions: list[tuple[Any, Callable[..., Any]]]

def user_groups_getter(cls=None): ...

userrole_functions: list[tuple[Any, Any, Callable[..., Any]]]

def user_roles_getter(user_cls=None, obj_cls=None): ...

objlabel_functions: list[tuple[Any, Callable[..., Any]]]

def obj_labels_getter(cls=None): ...

class DbLocal(localbase):
    stats: dict[str | None, QueryStat]
    last_sql: str | None

    def __init__(self) -> None: ...

class QueryStat:
    cache_count: int
    db_count: int
    max_time: float | _typeshed.MaybeNone
    min_time: float | _typeshed.MaybeNone
    sql: str | None
    sum_time: float | _typeshed.MaybeNone

    def __init__(self, sql: str | None, duration: float | None = None) -> None: ...
    def copy(self): ...
    def query_executed(self, duration: float) -> None: ...
    def merge(self, stat2: QueryStat) -> None: ...
    @property
    def avg_time(self) -> float | None: ...

num_counter: Incomplete

class SessionCache:
    collection_statistics: dict[Set, int] | _typeshed.MaybeNone
    connection: DbConnection | _typeshed.MaybeNone
    database: Database
    db_session: DBSessionContextManager | None
    dbvals_deduplication_cache: (
        dict[
            type[OptAttrValue | Entity],
            dict[OptAttrValue | Entity, OptAttrValue | Entity],
        ]
        | _typeshed.MaybeNone
    )
    for_update: set[Entity] | _typeshed.MaybeNone
    immediate: bool
    in_transaction: bool
    indexes: (
        dict[Attribute | tuple[Attribute, ...], dict[_KeyValue, Entity]]
        | _typeshed.MaybeNone
    )
    is_alive: bool
    max_id_cache: dict[Attribute, int] | _typeshed.MaybeNone
    modified: bool
    modified_collections: dict[Set, set[Entity]] | _typeshed.MaybeNone
    noflush_counter: int
    num: int
    objects: set[Entity] | _typeshed.MaybeNone
    objects_to_save: list[Entity | None] | _typeshed.MaybeNone
    perm_cache: dict[Any, dict[Any, dict[Any, bool]]] | None
    query_results: dict[QueryKey, list[Any]] | _typeshed.MaybeNone
    saved_fk_state: bool | None
    saved_objects: list[tuple[Entity, LiteralString]] | _typeshed.MaybeNone
    seeds: dict[tuple[Attribute, ...], set[Entity]] | _typeshed.MaybeNone

    def __init__(self, database: Database) -> None: ...
    def connect(self) -> DbConnection: ...
    def reconnect(self, exc: Exception): ...
    def prepare_connection_for_query_execution(self) -> DbConnection: ...
    def flush_and_commit(self): ...
    def commit(self) -> None: ...
    def rollback(self) -> None: ...
    def release(self) -> None: ...
    def close(self, rollback: bool = True) -> None: ...
    @contextmanager
    def flush_disabled(self) -> Iterator[None]: ...
    def flush(self) -> None: ...
    def call_after_save_hooks(self) -> None: ...
    def _calc_modified_m2m(self) -> dict[Collection, tuple[set[Any], set[Any]]]: ...
    def update_simple_index(
        self,
        obj: Entity,
        attr: Attribute,
        old_val: OptAttrValue | NotLoadedValueType,
        new_val: OptAttrValue,
        undo: list[Any],
    ) -> None: ...
    def db_update_simple_index(
        self,
        obj: Entity,
        attr: Attribute,
        old_dbval: OptAttrValue | Entity,
        new_dbval: OptAttrValue | Entity,
    ) -> None: ...
    def update_composite_index(
        self,
        obj: Entity,
        attrs: tuple[Attribute, ...],
        prev_vals: tuple[OptAttrValue, ...] | _typeshed.MaybeNone,
        new_vals: tuple[OptAttrValue, ...] | _typeshed.MaybeNone,
        undo: list[Any],
    ) -> None: ...
    def db_update_composite_index(
        self,
        obj: Entity,
        attrs: tuple[Attribute, ...],
        prev_vals: tuple[OptAttrValue, ...],
        new_vals: tuple[OptAttrValue, ...],
    ) -> None: ...
    user_roles_cache: defaultdict[Any, dict[Any, frozenset[str]]]
    obj_labels_cache: dict[Any, frozenset[str]]

class NotLoadedValueType:
    def __repr__(self): ...

NOT_LOADED: NotLoadedValueType

class DefaultValueType:
    def __repr__(self): ...

DEFAULT: DefaultValueType

class DescWrapper(Generic[_OAT_co]):
    attr: Attribute[_OAT_co]

    def __init__(self, attr: Attribute[_OAT_co]) -> None: ...
    def __call__(self) -> Self: ...
    def __eq__(self, other: object) -> bool: ...
    def __ne__(self, other: object) -> bool: ...
    def __hash__(self) -> int: ...

attr_id_counter: Incomplete

class Attribute(Generic[_OAET_co]):
    args: tuple[int, ...]
    auto: bool
    cascade_delete: bool | None
    col_paths: list[str]
    column: str | None
    columns: list[str]
    composite_keys: list[tuple[tuple[Attribute, ...], int]]
    converters: list[Converter]
    default: OptAttrValue | dict[Any, Any] | list[Any] | Callable[..., OptAttrValue]
    entity: EntityMeta | _typeshed.MaybeNone
    fk_name: str | None
    hidden: bool
    id: int
    index: str | None
    interleave: bool | None
    is_basic: bool
    is_collection: bool
    is_discriminator: bool
    is_implicit: bool
    is_part_of_unique_index: bool | None
    is_pk: bool
    is_relation: bool
    is_required: bool
    is_string: bool
    is_unique: bool | None
    is_volatile: bool
    kwargs: dict[str, Any]
    lazy: bool
    lazy_sql_cache: tuple[str, Callable, tuple[int, ...]] | None
    name: str | _typeshed.MaybeNone
    nullable: bool
    optimistic: bool | None
    original_default: OptAttrValue | Callable
    pk_columns_offset: int
    pk_offset: int | None
    py_check: Callable[[object], bool] | None
    py_type: type[_OAET_co]
    reverse: Attribute
    reverse_index: str | None
    sql_default: str | bool | None
    sql_type: str | None
    type_has_empty_value: bool

    def __deepcopy__(self, memo: dict[int, object]) -> Self: ...
    @overload
    def __init__(self, py_type: type[_OAET_co], *args, **kwargs) -> None: ...
    @overload
    def __init__(
        self, py_type: Callable[..., type[_OAET_co]], *args, **kwargs
    ) -> None: ...
    @overload
    def __init__(
        self,
        py_type: LiteralString | Callable[..., EntityMeta | LiteralString],
        *args,
        **kwargs,
    ) -> None: ...
    def _init_(self, entity: EntityMeta, name: str) -> None: ...
    def linked(self) -> None: ...
    @cut_traceback
    def __repr__(self): ...
    def __lt__(self, other: Any) -> bool: ...
    def _get_entity(
        self, obj: Entity | None, entity: EntityMeta | None
    ) -> EntityMeta: ...
    def validate(
        self,
        val: Any,
        obj: Entity | None = None,
        entity: EntityMeta | None = None,
        from_db: bool = False,
    ) -> OptAttrValue | Entity | Any: ...
    def parse_value(
        self,
        row: DbRow,
        offsets: Sequence[int],
        dbvals_deduplication_cache: dict[
            type[OptAttrValue | Entity],
            dict[OptAttrValue | Entity, OptAttrValue | Entity],
        ],
    ) -> OptAttrValue | Entity: ...
    def load(self, obj: Entity) -> Any: ...
    @overload
    def __get__(self, obj: EntityMeta | None, cls: Any | None = None) -> Self: ...
    @overload
    def __get__(self, obj: Entity, cls: Any | None = None) -> _OAET_co: ...
    @overload
    def __get__(
        self, obj: SetInstance[_ET_co], cls: Any | None = None
    ) -> Set[_ET_co]: ...
    @overload
    def __get__(self, obj: Attribute | TrackedValue, cls: Any | None) -> Attribute: ...
    @overload
    def __get__(
        self, obj: DescWrapper[_OAT_co] | Converter[_OAT_co], cls: Any | None = None
    ) -> Attribute[_OAT_co]: ...
    def get(self, obj: Entity) -> _OAET_co: ...
    @overload
    def __set__(
        self,
        obj: Entity,
        new_val: OptAttrValue
        | Entity
        | EntityProxy
        | TrackedValue
        | Table
        | Iterable[OptAttrValue | Entity],
        undo_funcs: list[Callable] | None = None,
    ) -> None: ...
    @overload
    def __set__(
        self,
        obj: SetInstance[_ET_co],
        new_val: Set[_ET_co],
        undo_funcs: list[Callable] | None = None,
    ) -> None: ...
    @overload
    def __set__(
        self,
        obj: Attribute | TrackedValue,
        new_val: Attribute,
        undo_funcs: list[Callable] | None = None,
    ) -> None: ...
    @overload
    def __set__(
        self,
        obj: DescWrapper[_OAT_co] | Converter[_OAT_co],
        new_val: Attribute[_OAT_co],
        undo_funcs: list[Callable] | None = None,
    ) -> None: ...
    def db_set(
        self,
        obj: Entity,
        new_dbval: OptAttrValue | Entity | NotLoadedValueType,
        is_reverse_call: bool = False,
    ) -> None: ...
    def update_reverse(
        self,
        obj: Entity,
        old_val: Entity | NotLoadedValueType | None,
        new_val: Entity | None,
        undo_funcs: list[Callable],
    ) -> None: ...
    def db_update_reverse(
        self,
        obj: Entity,
        old_dbval: Entity | NotLoadedValueType | None,
        new_dbval: Entity | None,
    ) -> None: ...
    def __delete__(self, obj) -> None: ...
    def get_raw_values(
        self, val: Entity | OptAttrValue
    ) -> tuple[OptAttrValue | _PkValue, ...]: ...
    def get_columns(self) -> list[str]: ...
    @property
    def asc(self) -> Self: ...
    @property
    def desc(self) -> DescWrapper: ...
    def describe(self) -> str: ...
    _columns_checked: Incomplete

class Optional(Attribute[_OAET_co]):
    @overload
    def __get__(self, obj: EntityMeta | None, cls: Any | None = None) -> Self: ...
    @overload
    def __get__(self, obj: Entity, cls: Any | None = None) -> _OAET_co: ...
    @overload
    def __get__(
        self, obj: SetInstance[_ET_co], cls: Any | None = None
    ) -> Set[_ET_co]: ...
    @overload
    def __get__(
        self, obj: Attribute | TrackedValue, cls: Any | None = None
    ) -> Attribute: ...
    @overload
    def __get__(
        self, obj: DescWrapper[_OAT_co] | Converter[_OAT_co], cls: Any | None = None
    ) -> Attribute[_OAT_co]: ...

class Required(Attribute[_AET_co]):
    @overload
    def __get__(self, obj: EntityMeta | None, cls: Any | None = None) -> Self: ...
    @overload
    def __get__(self, obj: Entity, cls: Any | None = None) -> _AET_co: ...
    @overload
    def __get__(
        self, obj: SetInstance[_ET_co], cls: Any | None = None
    ) -> Set[_ET_co]: ...
    @overload
    def __get__(
        self, obj: Attribute | TrackedValue, cls: Any | None = None
    ) -> Attribute: ...
    @overload
    def __get__(
        self, obj: DescWrapper[_OAT_co] | Converter[_OAT_co], cls: Any | None = None
    ) -> Attribute[_OAT_co]: ...
    def validate(
        self,
        val: Any,
        obj: Entity | None = None,
        entity: EntityMeta | None = None,
        from_db: bool = False,
    ) -> AttrValue | Entity: ...

class Discriminator(Required[_AT_co]):
    code2cls: dict[AttrValue, EntityMeta]

    def __init__(self, py_type: type[_AT_co], *args, **kwargs) -> None: ...
    def _init_(self, entity: EntityMeta, name: str) -> None: ...
    @staticmethod
    def create_default_attr(entity: EntityMeta) -> None: ...
    def process_entity_inheritance(self, entity: EntityMeta) -> None: ...
    def validate(
        self,
        val: Any,
        obj: Entity | None = None,
        entity: EntityMeta | None = None,
        from_db: bool = False,
    ) -> AttrValue: ...
    def load(self, obj): ...
    @overload
    def __get__(self, obj: EntityMeta | None, cls: Any | None = None) -> Self: ...
    @overload
    def __get__(self, obj: Entity, cls: Any | None = None) -> _AT_co: ...
    @overload
    def __get__(
        self, obj: SetInstance[_ET_co], cls: Any | None = None
    ) -> Set[_ET_co]: ...
    @overload
    def __get__(
        self, obj: Attribute | TrackedValue, cls: Any | None = None
    ) -> Attribute: ...
    @overload
    def __get__(
        self, obj: DescWrapper[_OAT_co] | Converter[_OAT_co], cls: Any | None = None
    ) -> Attribute[_OAT_co]: ...
    def __set__(self, obj, new_val, undo_funcs=None): ...
    def db_set(self, obj, new_dbval, is_reverse_call=False): ...
    def update_reverse(self, obj, old_val, new_val, undo_funcs): ...

class Index:
    attrs: tuple[Attribute, ...]
    entity: EntityMeta | None
    is_pk: bool
    is_unique: bool

    def __init__(self, *attrs, **options) -> None: ...
    def _init_(self, entity: EntityMeta) -> None: ...

def _define_index(
    func_name: str, attrs: tuple[Attribute, ...], is_unique: bool = False
) -> None: ...
def composite_index(*attrs) -> None: ...
def composite_key(*attrs) -> None: ...

class PrimaryKey(Required[_AET_co]):
    @overload
    def __new__(cls, py_type: type[_AET_co], *args: int, **kwargs) -> Self: ...
    @overload
    def __new__(
        cls, py_type: Callable[..., type[_AET_co]], *args: int, **kwargs
    ) -> Self: ...
    @overload
    def __new__(
        cls,
        py_type: LiteralString | Callable[..., EntityMeta | LiteralString],
        *args: int,
        **kwargs,
    ) -> Self: ...
    @overload
    def __new__(cls, *args: Attribute) -> None: ...

class Collection(Attribute[_ET_co]):
    cached_add_m2m_sql: tuple[str, Callable] | None
    cached_count_sql: tuple[str, Callable] | None
    cached_empty_sql: _CachedSql | None
    cached_load_sql: dict[int, tuple[str, Callable]]
    cached_remove_m2m_sql: tuple[str, Callable] | None
    nplus1_threshold: int
    reverse_column: str | None
    reverse_columns: list[str]
    reverse_fk_name: str | None
    symmetric: bool
    table: TableName | None
    wrapper_class: type[SetInstance]

    @overload
    def __init__(self, py_type: type[_ET_co], *args, **kwargs) -> None: ...
    @overload
    def __init__(
        self, py_type: Callable[..., type[_ET_co]], *args, **kwargs
    ) -> None: ...
    @overload
    def __init__(
        self,
        py_type: LiteralString | Callable[..., EntityMeta | LiteralString],
        *args,
        **kwargs,
    ) -> None: ...
    def _init_(self, entity: EntityMeta, name: str) -> None: ...
    def load(self, obj, items=None) -> Any: ...
    def __get__(self, obj: Any, cls: Any | None = None) -> Any: ...
    def __set__(self, obj, val, undo_funcs=None): ...
    def __delete__(self, obj) -> None: ...
    def prepare(self, obj, val, fromdb=False): ...
    def set(self, obj, val, fromdb=False): ...

class SetData(set):
    absent: set[Entity] | None
    added: set[Entity] | None
    count: int | None
    is_fully_loaded: bool
    removed: set[Entity] | None

    def __init__(self) -> None: ...

def construct_batchload_criteria_list(
    alias: str | None,
    columns: Sequence[str],
    converters: Sequence[Converter],
    batch_size: int,
    row_value_syntax: bool,
    start: int = 0,
    from_seeds: bool = True,
) -> list[list]: ...

class Set(Collection[_ET_co]):
    def validate(
        self,
        val: Entity | Iterable[Entity] | DefaultValueType,
        obj: Entity | None = None,
        entity: EntityMeta | None = None,
        from_db: bool = False,
    ) -> set[Entity]: ...
    def prefetch_load_all(self, objects: Iterable[Entity]) -> set[Entity]: ...
    def load(self, obj: Entity, items: Iterable[Entity] | None = None) -> SetData: ...
    def construct_sql_m2m(
        self, batch_size: int = 1, items_count: int = 0
    ) -> tuple[str, Callable]: ...
    def copy(self, obj: Entity) -> set[_ET_co]: ...
    @overload
    def __get__(self, obj: EntityMeta | None, cls: Any | None = None) -> Self: ...
    @overload
    def __get__(self, obj: Entity, cls: Any | None = None) -> SetInstance[_ET_co]: ...
    @cut_traceback
    def __set__(self, obj, new_items, undo_funcs=None): ...
    def __delete__(self, obj) -> None: ...
    def reverse_add(
        self, objects: Iterable[Entity], item: Entity, undo_funcs: list[Callable]
    ) -> None: ...
    def db_reverse_add(self, objects: Iterable[Entity], item: Entity) -> None: ...
    def reverse_remove(
        self, objects: Iterable[Entity], item: Entity, undo_funcs: list[Callable]
    ) -> None: ...
    def db_reverse_remove(self, objects, item): ...
    def get_m2m_columns(self, is_reverse: bool = False) -> list[str]: ...
    def remove_m2m(self, removed: set[tuple[Entity, Entity]]) -> None: ...
    def add_m2m(self, added: set[tuple[Entity, Entity]]) -> None: ...
    @cut_traceback
    @db_session(ddl=True)
    def drop_table(self, with_all_data: bool = False) -> None: ...

def unpickle_setwrapper(obj, attrname, items): ...

class SetIterator(Generic[_ET_co]):
    _iter: Iterator[_ET_co] | None
    _query: Query | None
    _wrapper: SetInstance[_ET_co]

    def __init__(self, wrapper: SetInstance[_ET_co]) -> None: ...
    def __iter__(self) -> Self: ...
    def next(self) -> _ET_co: ...
    __next__ = next

    def _get_query(self) -> Query: ...
    def _get_type_(self) -> QueryType: ...
    def _normalize_var(self, query_type: QueryType) -> tuple[QueryType, Query]: ...

class SetInstance(Generic[_ET_co]):
    _attrnames_: tuple[str, ...]
    _obj_: _ET_co
    _parent_: ClassVar

    def __init__(self, obj: _ET_co, attr: Set[_ET_co]) -> None: ...
    def __getattr__(self, name: str) -> Any: ...
    def __reduce__(self): ...
    @cut_traceback
    def copy(self) -> set[_ET_co]: ...
    @cut_traceback
    def __repr__(self): ...
    @cut_traceback
    def __str__(self): ...
    @cut_traceback
    def __nonzero__(self) -> bool: ...
    @cut_traceback
    def is_empty(self) -> bool: ...
    @cut_traceback
    def __len__(self) -> int: ...
    @cut_traceback
    def count(self) -> int: ...
    @cut_traceback
    def __iter__(self) -> SetIterator[_ET_co]: ...
    @cut_traceback
    def __eq__(self, other: object) -> bool: ...
    @cut_traceback
    def __ne__(self, other: object) -> bool: ...
    @cut_traceback
    def __add__(self, new_items: Iterable[Entity]) -> set[Entity]: ...
    @cut_traceback
    def __sub__(self, items: Iterable[Entity]) -> set[_ET_co]: ...
    @cut_traceback
    def __contains__(self, item: Entity) -> bool: ...
    @cut_traceback
    def create(self, **kwargs) -> _ET_co: ...
    @cut_traceback
    def add(self, new_items: Entity | Iterable[Entity]) -> None: ...
    @cut_traceback
    def __iadd__(self, items: Entity | Iterable[Entity]) -> Self: ...
    @cut_traceback
    def remove(self, items: Entity | Iterable[Entity]) -> None: ...
    @cut_traceback
    def __isub__(self, items: Entity | Iterable[Entity]) -> Self: ...
    @cut_traceback
    def clear(self) -> None: ...
    @cut_traceback
    def load(self) -> None: ...
    @cut_traceback
    def select(self, *args, **kwargs) -> Query: ...
    filter = select

    def limit(
        self, limit: int | None = None, offset: int | None = None
    ) -> QueryResult: ...
    def page(self, pagenum: int, pagesize: int = 10) -> QueryResult: ...
    def order_by(self, *args) -> Query: ...
    def sort_by(self, *args) -> Query: ...
    def random(self, limit: int) -> QueryResult: ...
    _attr_: Set[_ET_co]

def unpickle_multiset(obj, attrnames, items): ...

class Multiset:
    _attrnames_: tuple[str, ...]
    _items_: dict[AttrValue, int]
    _obj_: Entity

    @cut_traceback
    def __init__(
        self,
        obj: Entity,
        attrnames: tuple[str, ...],
        items: list[AttrValue] | dict[AttrValue, int],
    ) -> None: ...
    def __reduce__(self): ...
    @cut_traceback
    def distinct(self): ...
    @cut_traceback
    def __repr__(self): ...
    @cut_traceback
    def __str__(self): ...
    @cut_traceback
    def __nonzero__(self): ...
    @cut_traceback
    def __len__(self) -> int: ...
    @cut_traceback
    def __iter__(self) -> Iterator[AttrValue]: ...
    @cut_traceback
    def __eq__(self, other: object) -> bool: ...
    @cut_traceback
    def __ne__(self, other: object) -> bool: ...
    @cut_traceback
    def __contains__(self, item): ...

class EntityIter:
    def __init__(self, entity: EntityMeta) -> None: ...
    def next(self) -> Any: ...
    __next__ = next
    entity: Incomplete

entity_id_counter: Incomplete
new_instance_id_counter: Incomplete
select_re: Incomplete
lambda_re: Incomplete

class EntityMeta(type):
    _adict_: dict[str, Attribute]
    _all_bases_: set[EntityMeta]
    _all_bits_: int
    _all_bits_except_volatile_: int
    _attrnames_cache_: dict[
        tuple[
            tuple[str, ...] | Iterable[str] | str | None,
            tuple[str, ...] | Iterable[str] | str | None,
            bool,
            bool,
        ],
        tuple[Attribute, ...],
    ]
    _attrs_: list[Attribute]
    _attrs_with_columns_: Sequence[Attribute]
    _batchload_sql_cache_: dict[
        tuple[int, Attribute | None, bool, frozenset[Attribute] | tuple[()]], _CachedSql
    ]
    _base_attrs_: list[Attribute]
    _bits_: dict[Attribute, int]
    _bits_except_volatile_: dict[Attribute, int]
    _cached_max_id_sql_: str | None
    _columns_: list[str]
    _columns_without_pk_: list[str]
    _composite_keys_: list[tuple[Attribute, ...]]
    _converters_: list[Converter]
    _converters_without_pk_: list[Converter]
    _database_: Database | _typeshed.MaybeNone
    _default_genexpr_: ast.GeneratorExp
    _delete_sql_cache_: dict[tuple[()], tuple[str, Callable]]
    _direct_bases_: list[EntityMeta]
    _discriminator_: AttrValue | _typeshed.MaybeNone
    _discriminator_attr_: Discriminator | None
    _find_sql_cache_: dict[
        tuple[tuple[tuple[Attribute, bool], ...], bool, int | None, bool, bool, bool],
        _CachedSql,
    ]
    _id_: int
    _indexes_: list[Index]
    _insert_sql_cache_: dict[tuple[Attribute, ...], tuple[str, Callable]]
    _interleave_: Attribute[Entity] | None
    _keys_: list[tuple[Attribute, ...]]
    _load_sql_cache_: dict[tuple[Attribute, ...], _CachedSql]
    _multiset_subclass_: type[Multiset] | None
    _new_attrs_: list[Attribute]
    _pk_: PrimaryKey | tuple[Attribute, ...]
    _pk_attrs_: tuple[Attribute, ...]
    _pk_columns_: list[str] | _typeshed.MaybeNone
    _pk_converters_: list[Converter]
    _pk_is_composite_: bool
    _pk_nones_: tuple[None, ...]
    _pk_paths_: list[str]
    _propagation_mixin_: type | None
    _root_: EntityMeta
    _set_wrapper_subclass_: type[SetInstance] | None
    _simple_keys_: list[Attribute]
    _subclass_adict_: dict[str, Attribute]
    _subclass_attrs_: list[Attribute]
    _subclasses_: set[EntityMeta]
    _access_rules_: defaultdict[str, set[Any]]
    _table_: TableName | _typeshed.MaybeNone
    _table_options_: dict[str, object]
    _update_sql_cache_: dict[
        tuple[tuple[str, ...], tuple[str, ...], tuple[str, ...]], tuple[str, Callable]
    ]
    classtype: Discriminator
    id: PrimaryKey[int] | Any

    def __new__(
        mcs: type[_typeshed.Self],
        name: str,
        bases: tuple[type, ...],
        cls_dict: dict[str, object],
    ) -> _typeshed.Self: ...
    @cut_traceback
    def __init__(
        cls, name: str, bases: tuple[type, ...], cls_dict: dict[str, object]
    ) -> None: ...
    def _initialize_bits_(cls) -> None: ...
    def _resolve_attr_types_(cls) -> None: ...
    def _link_reverse_attrs_(cls) -> None: ...
    def _check_table_options_(cls) -> None: ...
    def _get_pk_columns_(cls) -> list[str]: ...
    def __iter__(cls) -> EntityIter: ...
    @overload
    def __getitem__(cls: type[_ET], key: _PkValue) -> _ET: ...
    @overload
    def __getitem__(cls, key: _PkValue) -> Entity: ...
    @cut_traceback
    def exists(cls, *args, **kwargs) -> bool: ...
    @overload
    def get(cls: type[_ET], *args, **kwargs) -> _ET | None: ...
    @overload
    def get(cls, *args, **kwargs) -> Entity | None: ...
    @overload
    def get_for_update(cls: type[_ET], *args, **kwargs) -> _ET | None: ...
    @overload
    def get_for_update(cls, *args, **kwargs) -> Entity | None: ...
    @overload
    def get_by_sql(
        cls: type[_ET],
        sql: str,
        globals: dict[str, Any] | None = None,
        locals: Mapping[str, object] | None = None,
    ) -> _ET | None: ...
    @overload
    def get_by_sql(
        cls,
        sql: str,
        globals: dict[str, Any] | None = None,
        locals: Mapping[str, object] | None = None,
    ) -> Entity | None: ...
    @cut_traceback
    def select(cls, *args, **kwargs) -> Query: ...
    @overload
    def select_by_sql(
        cls: type[_ET],
        sql: str,
        globals: dict[str, Any] | None = None,
        locals: Mapping[str, object] | None = None,
    ) -> list[_ET]: ...
    @overload
    def select_by_sql(
        cls,
        sql: str,
        globals: dict[str, Any] | None = None,
        locals: Mapping[str, object] | None = None,
    ) -> list[Entity]: ...
    @overload
    def select_random(cls: type[_ET], limit: int) -> list[_ET] | QueryResult: ...
    @overload
    def select_random(cls, limit: int) -> list[Entity] | QueryResult: ...
    def _find_one_(
        cls,
        kwargs: dict[str, Any],
        for_update: bool = False,
        nowait: bool = False,
        skip_locked: bool = False,
    ) -> Entity: ...
    def _find_in_cache_(
        cls, pkval: _KeyValue, avdict: _AvDict, for_update: bool = False
    ) -> tuple[Entity | None, bool]: ...
    def _find_in_db_(
        cls,
        avdict: _AvDict,
        unique: bool = False,
        for_update: bool = False,
        nowait: bool = False,
        skip_locked: bool = False,
    ) -> Entity | None: ...
    def _find_by_sql_(
        cls,
        max_fetch_count: int | None,
        sql: str,
        globals: dict[str, Any] | None,
        locals: Mapping[str, object] | None,
        frame_depth: int,
    ) -> list[Entity]: ...
    def _construct_select_clause_(
        cls,
        alias: str | None = None,
        distinct: bool = False,
        query_attrs: dict[Attribute, bool] | tuple[()] = ...,
        all_attributes: bool = False,
    ) -> tuple[SqlAst, AttrOffsets]: ...
    def _construct_discriminator_criteria_(
        cls, alias: str | None = None
    ) -> list[Any] | None: ...
    def _construct_batchload_sql_(
        cls, batch_size: int, attr: Attribute | None = None, from_seeds: bool = True
    ) -> _CachedSql: ...
    def _construct_sql_(
        cls,
        query_attrs: dict[Attribute, bool],
        order_by_pk: bool = False,
        limit: int | None = None,
        for_update: bool = False,
        nowait: bool = False,
        skip_locked: bool = False,
    ) -> _CachedSql: ...
    def _fetch_objects(
        cls,
        cursor: DbCursor,
        attr_offsets: AttrOffsets | None,
        max_fetch_count: int | None = None,
        for_update: bool = False,
        used_attrs: set[Attribute] | tuple[()] = ...,
    ) -> list[Entity]: ...
    def _set_rbits(cls, objects: Iterable[Entity], attrs: set[Attribute]) -> None: ...
    def _parse_row_(
        cls, row: DbRow, attr_offsets: AttrOffsets
    ) -> tuple[EntityMeta, _PkValue, _AvDict]: ...
    def _load_many_(cls, objects: Iterable[Entity]) -> None: ...
    def _select_all(cls) -> Query: ...
    def _query_from_args_(
        cls,
        args: _QueryArgs[str | types.FunctionType],
        kwargs: dict[Any, Any],
        frame_depth: int,
    ) -> Query: ...
    def _get_from_identity_map_(
        cls,
        pkval: _PkValue | None,
        status: str,
        for_update: bool = False,
        undo_funcs: list[Callable] | None = None,
        obj_to_init: Entity | None = None,
    ) -> Entity: ...
    def _get_by_raw_pkval_(
        cls,
        raw_pkval: Sequence[OptAttrValue],
        for_update: bool = False,
        from_db: bool = True,
        seed: bool = True,
    ) -> Entity: ...
    def _get_propagation_mixin_(cls) -> type: ...
    def _get_multiset_subclass_(cls) -> type[Multiset]: ...
    def _get_set_wrapper_subclass_(cls) -> type[SetInstance]: ...
    @cut_traceback
    def describe(cls) -> str: ...
    @cut_traceback
    @db_session(ddl=True)
    def drop_table(cls, with_all_data: bool = False) -> None: ...
    def _get_attrs_(
        cls,
        only: Iterable[str] | str | None = None,
        exclude: Iterable[str] | str | None = None,
        with_collections: bool = False,
        with_lazy: bool = False,
    ) -> tuple[Attribute, ...]: ...
    _default_iter_name_: Incomplete

def populate_criteria_list(
    criteria_list: list[Any],
    columns: Iterable[str],
    converters: Iterable[Converter],
    operations: Iterable[str],
    params_count: int = 0,
    table_alias: str | None = None,
    optimistic: bool = False,
) -> int: ...

statuses: Incomplete
del_statuses: Incomplete
created_or_deleted_statuses: Incomplete
saved_statuses: Incomplete

def throw_object_was_deleted(obj): ...
def unpickle_entity(d: dict[str, Any]) -> Entity: ...
def safe_repr(obj: Entity) -> str: ...
def make_proxy(obj: Entity) -> EntityProxy: ...

class EntityProxy:
    _entity_: type[Entity]
    _obj_pk_: tuple[AttrValue, ...] | AttrValue

    def __init__(self, obj: Entity) -> None: ...
    def __repr__(self): ...
    def _get_object(self) -> Entity: ...
    def __getattr__(self, name: str) -> Any: ...
    def __setattr__(self, name: str, value: Any) -> None: ...
    def __eq__(self, other: object) -> bool: ...
    def __ne__(self, other: object) -> bool: ...

class Entity(metaclass=EntityMeta):
    _attrs_with_columns_: Sequence[Attribute]
    _dbvals_: dict[Attribute, OptAttrValue | Entity] | _typeshed.MaybeNone
    _newid_: int | None
    _pkval_: _PkValue | _typeshed.MaybeNone
    _rbits_: int | _typeshed.MaybeNone
    _save_pos_: int | None
    _session_cache_: SessionCache | _typeshed.MaybeNone
    _status_: str | None
    _vals_: dict[Attribute, Any] | _typeshed.MaybeNone
    _wbits_: int | _typeshed.MaybeNone

    def __getattr__(self, name: str) -> Any: ...
    def __setattr__(self, name: str, value: Any) -> None: ...
    def __reduce__(self): ...
    @cut_traceback
    def __init__(self, *args, **kwargs) -> None: ...
    @cut_traceback
    def get_pk(self) -> _PkValue | tuple[_PkValue, ...]: ...
    def _get_raw_pkval_(self) -> tuple[_PkValue, ...]: ...
    @cut_traceback
    def __lt__(self, other: Any) -> bool: ...
    @cut_traceback
    def __le__(self, other: Any) -> bool: ...
    @cut_traceback
    def __gt__(self, other: Any) -> bool: ...
    @cut_traceback
    def __ge__(self, other: Any) -> bool: ...
    def _cmp_(self, other: Self) -> int: ...
    @cut_traceback
    def __repr__(self): ...
    @classmethod
    def _prefetch_load_all_(cls, objects: Iterable[Self]) -> None: ...
    def _load_(self) -> None: ...
    @cut_traceback
    def load(self, *attrs) -> None: ...
    def _attr_changed_(self, attr: Attribute) -> None: ...
    def _db_set_(self, avdict: _AvDict, unpickling: bool = False) -> None: ...
    def _delete_(self, undo_funcs: list[Callable] | None = None) -> None: ...
    @cut_traceback
    def delete(self) -> None: ...
    @cut_traceback
    def set(self, **kwargs: Any) -> None: ...
    def _keyargs_to_avdicts_(
        self, kwargs: dict[str, list[Self] | str | int | None]
    ) -> tuple[_AvDict, dict[Collection, object]]: ...
    @classmethod
    def _attrs_with_bit_(
        cls, attrs: Sequence[Attribute], mask: int = -1
    ) -> Iterator[Attribute]: ...
    def _construct_optimistic_criteria_(
        self,
    ) -> tuple[list[str], list[str], list[Converter], list[OptAttrValue]]: ...
    def _save_principal_objects_(
        self, dependent_objects: list[Self] | None
    ) -> None: ...
    def _update_dbvals_(
        self, after_create: bool, new_dbvals: dict[Attribute, AttrValue | Self]
    ) -> None: ...
    def _save_created_(self) -> None: ...
    def _save_updated_(self) -> None: ...
    def _save_deleted_(self) -> None: ...
    def find_updated_attributes(self) -> str: ...
    def _save_(self, dependent_objects: Iterable[Self] | None = None) -> None: ...
    def flush(self) -> None: ...
    def _before_save_(self) -> None: ...
    def before_insert(self) -> None: ...
    def before_update(self) -> None: ...
    def before_delete(self) -> None: ...
    def _after_save_(self, status: str) -> None: ...
    def after_insert(self) -> None: ...
    def after_update(self) -> None: ...
    def after_delete(self) -> None: ...
    @cut_traceback
    def to_dict(
        self,
        only: Iterable[str] | str | None = None,
        exclude: Iterable[str] | str | None = None,
        with_collections: bool = False,
        with_lazy: bool = False,
        related_objects: bool = False,
    ) -> dict[str, object]: ...
    def to_json(
        self,
        include: Iterable[Attribute] = ...,
        exclude: Iterable[Attribute] = ...,
        converter: Callable | None = None,
        with_schema: bool = True,
        schema_hash: str | None = None,
    ) -> str: ...

def string2ast(s: str) -> ast.expr: ...
@overload
def get_globals_and_locals(
    args: _QueryArgs[str | types.FunctionType],
    /,
    kwargs: dict[str, object] | None,
    frame_depth: int | None,
    from_generator: Literal[False] = False,
) -> tuple[str | types.FunctionType, dict[str, Any], Mapping[str, object]]: ...
@overload
def get_globals_and_locals(
    args: _QueryArgs[str | Iterator],
    /,
    kwargs: dict[str, object] | None,
    frame_depth: int | None,
    from_generator: Literal[True],
) -> tuple[str | types.GeneratorType, dict[str, Any], Mapping[str, object]]: ...
def make_query(
    args: _QueryArgs[str | Iterator], frame_depth: int | None, left_join: bool = False
) -> Query: ...
@overload
def select(query: str | Iterator, /) -> Query: ...
@overload
def select(
    query: str | Iterator,
    globals: dict[str, Any],
    locals: Mapping[str, object] | None = None,
    /,
) -> Query: ...
@overload
def left_join(query: str | Iterator, /) -> Query: ...
@overload
def left_join(
    query: str | Iterator,
    globals: dict[str, Any],
    locals: Mapping[str, object] | None = None,
    /,
) -> Query: ...
@overload
def get(query: str | Iterator, /) -> Any: ...
@overload
def get(
    query: str | Iterator,
    globals: dict[str, Any],
    locals: Mapping[str, object] | None = None,
    /,
) -> Any: ...
@overload
def exists(query: str | Iterator, /) -> bool: ...
@overload
def exists(
    query: str | Iterator,
    globals: dict[str, Any],
    locals: Mapping[str, object] | None = None,
    /,
) -> bool: ...
@overload
def delete(query: str | Iterator, /) -> int: ...
@overload
def delete(
    query: str | Iterator,
    globals: dict[str, Any],
    locals: Mapping[str, object] | None = None,
    /,
) -> int: ...
def make_aggrfunc(std_func: Callable) -> Callable: ...

count: Callable[..., int]
sum: Callable[..., Numeric]
min: Callable
max: Callable
avg: Callable[..., float]
group_concat: Callable[..., str | None]
distinct: Callable

def JOIN(expr: _T) -> _T: ...
@overload
def desc(expr: Attribute) -> DescWrapper: ...
@overload
def desc(expr: DescWrapper) -> Attribute: ...
@overload
def desc(expr: _AT) -> _AT: ...
def extract_vars(
    code_key: CodeKey,
    filter_num: int,
    extractors: dict[str, Callable],
    globals: dict[str, Any],
    locals: Mapping[str, object],
    cells: dict[str, types.CellType] | None = None,
) -> tuple[QueryVars, VarTypes]: ...
def unpickle_query(query_result: QueryResult) -> QueryResult: ...

class Query:
    _code_key: CodeKey
    _database: Database
    _distinct: bool | None
    _filter_num: int
    _filters: tuple[tuple[str, *tuple], ...]
    _for_update: bool
    _key: QueryKey
    _next_kwarg_id: int
    _nowait: bool
    _prefetch: bool
    _prefetch_context: PrefetchContext
    _skip_locked: bool
    _translator: SQLTranslator
    _vars: QueryVars

    def __init__(
        self,
        code_key: CodeKey,
        tree: ast.GeneratorExp,
        globals: dict[str, Any],
        locals: Mapping[str, object],
        cells: dict[str, types.CellType] | None = None,
        left_join: bool = False,
    ) -> None: ...
    def _get_query(self) -> Self: ...
    def _get_type_(self) -> QueryType: ...
    def _normalize_var(self, query_type: QueryType) -> tuple[QueryType, Self]: ...
    def _clone(self, **kwargs) -> Query: ...
    def __reduce__(self) -> tuple[Callable, tuple[QueryResult]]: ...
    def _get_translator(
        self, query_key: QueryKey, vars: QueryVars
    ) -> tuple[SQLTranslator | None, QueryVars]: ...
    def _construct_sql_and_arguments(
        self,
        limit: int | None = None,
        offset: int | None = None,
        range: None = None,
        aggr_func_name: str | None = None,
        aggr_func_distinct: bool | None = None,
        sep: str | None = None,
    ) -> tuple[str, AdapterResult, AttrOffsets | None, QueryKey | None]: ...
    def get_sql(self) -> str: ...
    def _actual_fetch(
        self, limit: int | None = None, offset: int | None = None
    ) -> list[Any]: ...
    @cut_traceback
    def prefetch(self, *args: EntityMeta | Attribute) -> Query: ...
    def _do_prefetch(
        self, query_result: Iterable[Entity | tuple[str, Entity]]
    ) -> None: ...
    @cut_traceback
    def show(
        self, width: int | None = None, stream: StringIO | None = None
    ) -> None: ...
    @cut_traceback
    def get(self) -> Any: ...
    @cut_traceback
    def first(self) -> Any: ...
    @cut_traceback
    def without_distinct(self) -> Query: ...
    @cut_traceback
    def distinct(self) -> Query: ...
    @cut_traceback
    def exists(self) -> bool: ...
    @cut_traceback
    def delete(self, bulk: bool | None = None) -> int: ...
    @cut_traceback
    def __len__(self) -> int: ...
    @cut_traceback
    def __iter__(self) -> QueryResultIterator: ...
    @overload
    def order_by(self, *attrs: Attribute | DescWrapper) -> Query: ...
    @overload
    def order_by(self, *pos: int) -> Query: ...
    @overload
    def order_by(
        self,
        func: Callable | str,
        globals: dict[str, Any] | None = None,
        locals: Mapping[str, object] | None = None,
        /,
    ) -> Query: ...
    @overload
    def order_by(self, raw: RawSQL | None, /) -> Query: ...
    @overload
    def sort_by(self, *attrs: Attribute | DescWrapper) -> Query: ...
    @overload
    def sort_by(self, *pos: int) -> Query: ...
    @overload
    def sort_by(
        self,
        func: Callable | str,
        globals: dict[str, Any] | None = None,
        locals: Mapping[str, object] | None = None,
        /,
    ) -> Query: ...
    @overload
    def sort_by(self, raw: RawSQL | None, /) -> Query: ...
    def _order_by(self, method_name: str, *args) -> Query: ...
    def _process_lambda(
        self,
        func: str | Callable,
        globals: dict[str, Any],
        locals: Mapping[str, object],
        order_by: bool = False,
        original_names: bool = False,
    ) -> Query: ...
    def _reapply_filters(self, translator: SQLTranslator) -> SQLTranslator: ...
    @overload
    def filter(
        self,
        func: Callable | str | RawSQL,
        globals: dict[str, Any] | None = None,
        locals: Mapping[str, object] | None = None,
        /,
    ) -> Self: ...
    @overload
    def filter(self, **kwargs) -> Self: ...
    @overload
    def where(
        self,
        func: Callable | str | RawSQL,
        globals: dict[str, Any] | None = None,
        locals: Mapping[str, object] | None = None,
        /,
    ) -> Self: ...
    @overload
    def where(self, **kwargs) -> Self: ...
    def _apply_kwargs(
        self, kwargs: dict[str, object], original_names: bool = False
    ) -> Query: ...
    @cut_traceback
    def __getitem__(self, key: slice) -> QueryResult: ...
    def _fetch(
        self, limit: int | None = None, offset: int | None = None, lazy: bool = False
    ) -> QueryResult: ...
    @cut_traceback
    def fetch(
        self, limit: int | None = None, offset: int | None = None
    ) -> QueryResult: ...
    @cut_traceback
    def limit(
        self, limit: int | None = None, offset: int | None = None
    ) -> QueryResult: ...
    @cut_traceback
    def page(self, pagenum: int, pagesize: int = 10) -> QueryResult: ...
    def _aggregate(
        self, aggr_func_name: str, distinct: bool | None = None, sep: str | None = None
    ) -> Any: ...
    @cut_traceback
    def sum(self, distinct: bool | None = None) -> int: ...
    @cut_traceback
    def avg(self, distinct: bool | None = None) -> float: ...
    @cut_traceback
    def group_concat(
        self, sep: str | None = None, distinct: bool | None = None
    ) -> str: ...
    @cut_traceback
    def min(self) -> int: ...
    @cut_traceback
    def max(self) -> int: ...
    @cut_traceback
    def count(self, distinct: bool | None = None) -> int: ...
    @cut_traceback
    def for_update(self, nowait: bool = False, skip_locked: bool = False) -> Query: ...
    def random(self, limit: int) -> QueryResult: ...
    def to_json(
        self,
        include: Iterable[Attribute] = ...,
        exclude: Iterable[Attribute] = ...,
        converter: Callable | None = None,
        with_schema: bool = True,
        schema_hash: str | None = None,
    ) -> str: ...

class QueryResultIterator:
    _position: int
    _query_result: QueryResult

    def __init__(self, query_result: QueryResult) -> None: ...
    def _get_type_(self): ...
    def _normalize_var(self, query_type): ...
    def next(self) -> Any: ...
    __next__ = next

    def __iter__(self) -> QueryResultIterator: ...
    def __length_hint__(self) -> int: ...

def make_query_result_method_error_stub(
    name: str, title: str | None = None
) -> Callable: ...

class QueryResult:
    _col_names: list[str]
    _expr_type: ExprType
    _items: list[Any] | None
    _limit: int | None
    _offset: int | None
    _query: Query

    def __init__(
        self, query: Query, limit: int | None, offset: int | None, lazy: bool
    ) -> None: ...
    def _get_query(self) -> Query: ...
    def _get_type_(self) -> QueryType | tuple[ExprType, ...]: ...
    def _normalize_var(
        self, query_type: QueryType
    ) -> (
        tuple[QueryType, Query]
        | tuple[
            tuple[ExprType, ...], tuple[tuple[type[OptAttrValue], OptAttrValue], ...]
        ]
    ): ...
    def _get_items(self) -> list: ...
    def __getstate__(
        self,
    ) -> tuple[list[Entity], int | None, int | None, ExprType, list[str]]: ...
    def __setstate__(
        self, state: tuple[list[Entity], int | None, int | None, EntityMeta, list[str]]
    ) -> None: ...
    def __repr__(self): ...
    def __str__(self): ...
    def __iter__(self) -> QueryResultIterator: ...
    def __len__(self) -> int: ...
    @overload
    def __getitem__(self, key: int) -> Any: ...
    @overload
    def __getitem__(self, key: slice) -> list[Any]: ...
    def __contains__(self, item: object) -> bool: ...
    def index(self, item: object) -> int: ...
    def _other_items(self, other: list[Entity] | list[OptAttrValue]) -> list: ...
    def __eq__(self, other: object) -> bool: ...
    def __ne__(self, other: object) -> bool: ...
    def __lt__(self, other: Any) -> bool: ...
    def __le__(self, other: Any) -> bool: ...
    def __gt__(self, other: Any) -> bool: ...
    def __ge__(self, other: Any) -> bool: ...
    def __reversed__(self) -> Iterator: ...
    def reverse(self) -> None: ...
    def sort(self, *args, **kwargs) -> None: ...
    def shuffle(self) -> None: ...
    @cut_traceback
    def show(
        self, width: int | None = None, stream: StringIO | TextIO | None = None
    ) -> None: ...
    def to_json(
        self,
        include: Iterable[Attribute] = ...,
        exclude: Iterable[Attribute] = ...,
        converter: Callable | None = None,
        with_schema: bool = True,
        schema_hash: str | None = None,
    ) -> str: ...
    def __add__(self, other: Iterable) -> list[Entity]: ...
    def __radd__(self, other: Iterable) -> list[Entity]: ...
    def to_list(self) -> list[Entity]: ...
    __setitem__: Callable
    __delitem__: Callable
    __iadd__: Callable
    __imul__: Callable
    __mul__: Callable
    __rmul__: Callable
    append: Callable
    clear: Callable
    extend: Callable
    insert: Callable
    pop: Callable
    remove: Callable

def strcut(s: str, width: int) -> str: ...
@cut_traceback
def show(entity: Entity | EntityMeta) -> None: ...

special_functions: set[Callable]
const_functions: set[ConstType]

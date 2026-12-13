from collections.abc import Iterable, Sequence
from datetime import timedelta
from typing import Any, ClassVar, LiteralString

from _typeshed import Incomplete

from pony.orm import dbapiprovider, dbschema
from pony.orm.core import DbConnection, DbCursor, ParamKey, SessionCache, TableName
from pony.orm.dbapiprovider import Converter, DBAPIProvider, Pool, wrap_dbapi_exceptions
from pony.orm.sqlbuilding import Param, SqlAst, SQLBuilder, Value
from pony.orm.sqltranslation import SQLTranslator

NoneType: Incomplete

class PGColumn(dbschema.Column):
    auto_template: ClassVar[str | None]

class PGSchema(dbschema.DBSchema):
    dialect: ClassVar[str]

class PGTranslator(SQLTranslator):
    dialect: ClassVar[str]

class PGValue(Value):
    def __str__(self): ...

class PGSQLBuilder(SQLBuilder):
    dialect: ClassVar[str]
    value_class: type[Value]

    def INSERT(
        self,
        table_name: str,
        columns: Iterable[str | Iterable],
        values: Iterable[Sequence[str | tuple[int, None, None] | Converter]],
        returning: str | None = None,
    ) -> SqlAst: ...
    def TO_INT(self, expr): ...
    def TO_STR(self, expr): ...
    def TO_REAL(self, expr): ...
    def DATE(self, expr: SqlAst) -> tuple[str, Any, str]: ...
    def RANDOM(self): ...
    def DATE_ADD(
        self,
        expr: list[str],
        delta: list[str | timedelta | ParamKey | PGTimedeltaConverter],
    ) -> tuple[str, Any, str, Any, str]: ...
    def DATE_SUB(self, expr, delta) -> tuple[str, Any, str, Any, str]: ...
    def DATE_DIFF(self, expr1, expr2) -> tuple[str, Any, str, Any, str]: ...
    def DATETIME_ADD(self, expr, delta) -> tuple[str, Any, str, Any, str]: ...
    def DATETIME_SUB(self, expr, delta) -> tuple[str, Any, str, Any, str]: ...
    def DATETIME_DIFF(
        self,
        expr1: list[
            str | tuple[tuple[int, str, int], None, None] | PGDatetimeConverter
        ],
        expr2: list[str],
    ) -> tuple[Any, str, Any]: ...
    def eval_json_path(self, values): ...
    def JSON_QUERY(
        self,
        expr: Sequence[str],
        path: Sequence[Sequence[str | int | ParamKey | Converter]],
    ) -> tuple[str, Any, str, Param | Value, str]: ...
    json_value_type_mapping: Incomplete

    def JSON_VALUE(
        self,
        expr: Sequence[str],
        path: Sequence[Sequence[str | int | ParamKey | Converter]],
        type: type,
    ) -> (
        tuple[str, Any, str, Param | Value, str]
        | tuple[tuple[str, Any, str, Param | Value, str], str, str]
    ): ...
    def JSON_NONZERO(self, expr): ...
    def JSON_CONCAT(self, left, right): ...
    def JSON_CONTAINS(
        self, expr: Sequence[str], path: list[Sequence[str]], key: Sequence
    ) -> tuple[tuple[str, Any, str, Param | Value, str], str, Any]: ...
    def JSON_ARRAY_LENGTH(self, value): ...
    def GROUP_CONCAT(
        self,
        distinct: bool | None,
        expr: Sequence[str],
        sep: Sequence[str] | None = None,
    ) -> tuple[
        tuple[tuple[str, Any, str], str] | tuple[tuple[str, Any, str], str, Any], str
    ]: ...
    def ARRAY_INDEX(self, col, index): ...
    def ARRAY_CONTAINS(self, key, not_in, col): ...
    def ARRAY_SUBSET(self, array1, not_in, array2): ...
    def ARRAY_LENGTH(self, array): ...
    def ARRAY_SLICE(self, array, start, stop): ...
    def MAKE_ARRAY(self, *items): ...

class PGIntConverter(dbapiprovider.IntConverter):
    signed_types: dict[int | None, str]
    unsigned_types: dict[int | None, str] | None

class PGRealConverter(dbapiprovider.RealConverter):
    def sql_type(self) -> str: ...

class PGBlobConverter(dbapiprovider.BlobConverter):
    def sql_type(self) -> str: ...

class PGTimedeltaConverter(dbapiprovider.TimedeltaConverter):
    sql_type_name: LiteralString

class PGDatetimeConverter(dbapiprovider.DatetimeConverter):
    sql_type_name: LiteralString

class PGUuidConverter(dbapiprovider.UuidConverter):
    def py2sql(self, val): ...

class PGJsonConverter(dbapiprovider.JsonConverter):
    def sql_type(self) -> str: ...

class PGArrayConverter(dbapiprovider.ArrayConverter):
    array_types: ClassVar[dict[type[str | float], tuple[str, type[Converter]]]]

class PGPool(Pool):
    def _connect(self) -> None: ...
    def release(self, con: DbConnection) -> None: ...

ADMIN_SHUTDOWN: str

class PGProvider(DBAPIProvider):
    dialect: str

    def normalize_name(self, name: str) -> str: ...
    @wrap_dbapi_exceptions
    def inspect_connection(self, connection: DbConnection) -> None: ...
    def should_reconnect(self, exc: Exception) -> bool: ...
    def get_pool(self, *args, **kwargs) -> PGPool: ...
    @wrap_dbapi_exceptions
    def set_transaction_mode(
        self, connection: DbConnection, cache: SessionCache
    ) -> None: ...
    @wrap_dbapi_exceptions
    def execute(
        self,
        cursor: DbCursor,
        sql: str,
        arguments: Any | None = None,
        returning_id: bool = False,
    ) -> int | None: ...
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
    def drop_table(self, connection: DbConnection, table_name: TableName) -> None: ...

provider_cls = PGProvider

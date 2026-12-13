from collections.abc import Sequence
from typing import Any, ClassVar, Literal, Self

import _typeshed
from _typeshed import Incomplete

from pony.orm.core import Attribute, DbConnection, EntityMeta, TableName
from pony.orm.core import DBSchemaError as DBSchemaError
from pony.orm.dbapiprovider import Converter, DBAPIProvider

class DBSchema:
    provider: DBAPIProvider
    tables: dict[TableName, Table]
    constraints: dict[str, Constraint]
    indent: str
    command_separator: str
    uppercase: bool
    names: dict[TableName, Table]
    dialect: ClassVar[str | _typeshed.MaybeNone]
    inline_fk_syntax: ClassVar[bool]
    named_foreign_keys: ClassVar[bool]
    table_class: ClassVar[type[Table]]
    column_class: ClassVar[type[Column]]
    index_class: ClassVar[type[DBIndex]]
    fk_class: ClassVar[type[ForeignKey]]

    def __init__(self, provider: DBAPIProvider, uppercase: bool = True) -> None: ...
    def column_list(self, columns: Sequence[Column]) -> str: ...
    def case(self, s: str) -> str: ...
    def add_table(
        self, table_name: TableName, entity: EntityMeta | None = None
    ) -> Table: ...
    def order_tables_to_create(self) -> list[Table | Any]: ...
    def generate_create_script(self) -> str: ...
    def create_tables(
        self, provider: DBAPIProvider, connection: DbConnection
    ) -> None: ...
    def check_tables(
        self, provider: DBAPIProvider, connection: DbConnection
    ) -> None: ...

class DBObject:
    def create(self, provider: DBAPIProvider, connection: DbConnection) -> None: ...

class Table(DBObject):
    typename: str
    pk_index: DBIndex | None

    def __init__(
        self, name: TableName, schema: DBSchema, entity: EntityMeta | None = None
    ) -> None: ...
    def __repr__(self): ...
    def add_entity(self, entity: EntityMeta) -> None: ...
    def exists(
        self,
        provider: DBAPIProvider,
        connection: DbConnection,
        case_sensitive: bool = True,
    ) -> str | None: ...
    def get_create_command(self) -> str: ...
    def format_option(self, name, value): ...
    def get_objects_to_create(
        self, created_tables: set[Self] | None = None
    ) -> Sequence[Table | DBIndex | ForeignKey]: ...
    def add_column(
        self,
        column_name: str,
        sql_type: str,
        converter: Converter,
        is_not_null: bool | None = None,
        sql_default: str | bool | None = None,
    ) -> Column: ...
    def add_index(
        self,
        index_name: str | bool | None,
        columns: tuple[Column, ...],
        is_pk: bool | Literal["auto"] = False,
        is_unique: bool | None = None,
        m2m: bool = False,
    ) -> DBIndex: ...
    def add_foreign_key(
        self,
        fk_name: str | None,
        child_columns: tuple[Column, ...],
        parent_table: Self,
        parent_columns: tuple[Column, ...],
        index_name: str | bool | None = None,
        on_delete: str | bool | None = False,
        interleave: bool | None = False,
    ) -> ForeignKey: ...
    column_list: list[Column]
    column_dict: dict[str, Column]
    indexes: dict[tuple[Column, ...], DBIndex]
    foreign_keys: dict[tuple[Column, ...], ForeignKey]
    parent_tables: set[Table]
    child_tables: set[Table]
    entities: set[EntityMeta]
    options: dict[str, object]
    m2m: set[Attribute]
    schema: Incomplete
    name: Incomplete

class Column:
    table: Table
    name: str
    sql_type: str
    converter: Converter
    is_not_null: bool | None
    sql_default: str | bool | None
    is_pk: bool | Literal["auto"]
    is_pk_part: bool
    is_unique: bool
    auto_template: ClassVar[str | None]

    def __init__(
        self,
        name: str,
        table: Table,
        sql_type: str,
        converter: Converter,
        is_not_null: bool | None = None,
        sql_default: str | bool | None = None,
    ) -> None: ...
    def __repr__(self): ...
    def get_sql(self) -> str: ...

class Constraint(DBObject):
    def __init__(self, name: str | None, schema: DBSchema) -> None: ...
    schema: Incomplete
    name: Incomplete

class DBIndex(Constraint):
    typename: ClassVar[str]

    def __init__(
        self,
        name: str | None,
        table: Table,
        columns: tuple[Column, ...],
        is_pk: bool | Literal["auto"] = False,
        is_unique: bool | None = None,
    ) -> None: ...
    def exists(
        self,
        provider: DBAPIProvider,
        connection: DbConnection,
        case_sensitive: bool = True,
    ) -> str | None: ...
    def get_sql(self) -> str: ...
    def get_create_command(self) -> str: ...
    def _get_create_sql(self, inside_table: bool) -> str: ...
    table: Incomplete
    columns: Incomplete
    is_pk: Incomplete
    is_unique: Incomplete

class ForeignKey(Constraint):
    typename: ClassVar[str]

    def __init__(
        self,
        name: str,
        child_table: Table,
        child_columns: tuple[Column, ...],
        parent_table: Table,
        parent_columns: tuple[Column, ...],
        index_name: str | bool | None,
        on_delete: str | bool | None,
        interleave: bool | None = False,
    ) -> None: ...
    def exists(self, provider, connection, case_sensitive=True): ...
    def get_sql(self) -> str: ...
    def get_create_command(self) -> str: ...
    def _get_create_sql(self, inside_table: bool) -> str: ...
    parent_table: Incomplete
    parent_columns: Incomplete
    child_table: Incomplete
    child_columns: Incomplete
    on_delete: Incomplete
    interleave: Incomplete

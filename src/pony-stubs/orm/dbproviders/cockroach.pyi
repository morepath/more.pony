from typing import ClassVar, LiteralString

from _typeshed import Incomplete

from pony.orm import dbapiprovider
from pony.orm.dbapiprovider import wrap_dbapi_exceptions
from pony.orm.dbproviders.postgres import (
    PGArrayConverter,
    PGBlobConverter,
    PGColumn,
    PGIntConverter,
    PGProvider,
    PGSchema,
    PGSQLBuilder,
    PGTimedeltaConverter,
    PGTranslator,
)

NoneType: Incomplete

class CRColumn(PGColumn):
    auto_template: ClassVar[str | None]

class CRSchema(PGSchema): ...
class CRTranslator(PGTranslator): ...
class CRSQLBuilder(PGSQLBuilder): ...

class CRIntConverter(PGIntConverter):
    signed_types: dict[int | None, str]
    unsigned_types: dict[int | None, str] | None

class CRBlobConverter(PGBlobConverter):
    def sql_type(self) -> str: ...

class CRTimedeltaConverter(PGTimedeltaConverter):
    sql_type_name: LiteralString

class PGUuidConverter(dbapiprovider.UuidConverter):
    def py2sql(self, val): ...

class CRArrayConverter(PGArrayConverter): ...

class CRProvider(PGProvider):
    def normalize_name(self, name): ...
    @wrap_dbapi_exceptions
    def set_transaction_mode(self, connection, cache): ...

provider_cls = CRProvider

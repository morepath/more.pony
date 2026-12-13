from collections import defaultdict
from collections.abc import Sequence
from typing import Any

from _typeshed import Incomplete

from pony.orm.core import Attribute, Database, Entity, EntityMeta
from pony.utils import cut_traceback

class Bag:
    def __init__(self, database: Database) -> None: ...
    @cut_traceback
    def config(
        self,
        entity,
        only=None,
        exclude=None,
        with_collections=True,
        with_lazy=False,
        related_objects=True,
    ): ...
    @cut_traceback
    def put(self, x): ...
    def _put_object(self, obj): ...
    def _reduce_composite_pk(self, pk): ...
    @cut_traceback
    def to_dict(self) -> defaultdict[str, dict[Any, dict[str, Any]]]: ...
    def _process_object(self, obj: Entity, process_related: bool = True) -> None: ...
    @cut_traceback
    def to_json(self): ...
    entity_configs: dict[EntityMeta, tuple[tuple[Attribute, ...], bool]]
    objects: defaultdict[EntityMeta, set[Entity]]
    vars: dict[Any, Any]
    dicts: defaultdict[EntityMeta, dict[Entity, dict[str, Any]]]
    database: Incomplete
    session_cache: Incomplete

def to_dict(
    objects: Entity | Sequence[Entity],
) -> dict[str, dict[Any, dict[str, Any]]]: ...
def to_json(objects): ...
def json_converter(x): ...

import ast
import itertools
import types
from collections import defaultdict
from collections.abc import Callable, Iterable, Iterator, Sequence
from datetime import date, datetime, time, timedelta
from decimal import Decimal
from io import BytesIO
from typing import (
    Any,
    ClassVar,
    Generic,
    LiteralString,
    NoReturn,
    Self,
    TypeAlias,
    TypeVar,
    overload,
)
from uuid import UUID

import _typeshed
from _typeshed import Incomplete

from pony.orm.asttranslation import ASTTranslator
from pony.orm.core import (
    Attribute,
    AttrOffsets,
    AttrValue,
    CodeKey,
    Constant,
    Database,
    DescWrapper,
    Entity,
    EntityMeta,
    ExprType,
    Numeric,
    OptAttrValue,
    ParamKey,
    PyType,
    Query,
    QueryVars,
    VarKey,
    VarType,
    VarTypes,
)
from pony.orm.dbapiprovider import Converter
from pony.orm.ormtypes import Array, FuncType, Json, RawSQL, RawSQLType, SetType
from pony.orm.sqlbuilding import SqlAst
from pony.utils import IntegerGenerator, localbase

_Ast: TypeAlias = list[Any]
_Conditions: TypeAlias = list[Any]
_Sql: TypeAlias = Sequence[Any]
_T = TypeVar("_T")
_CT = TypeVar("_CT", bound=Constant)
NoneType: Incomplete

def check_comparable(left_monad: Monad, right_monad: Monad, op: str = "==") -> None: ...

class IncomparableTypesError(TypeError):
    def __init__(self, type1: ExprType, type2: ExprType) -> None: ...
    type1: Incomplete
    type2: Incomplete

def sqland(items: Sequence[SqlAst]) -> SqlAst: ...
def sqlor(items: Sequence[SqlAst]) -> SqlAst: ...
def join_tables(
    alias1: str, alias2: str, columns1: list[str], columns2: list[str]
) -> list[str | list[str]]: ...
def type2str(t: ExprType) -> str: ...

class Local(localbase):
    translators: list[SQLTranslator]

    def __init__(self) -> None: ...
    @property
    def translator(self) -> SQLTranslator: ...

translator_counter: Incomplete
local: Local

class SQLTranslator(ASTTranslator[ast.GeneratorExp]):
    aggregated: bool
    aggregated_subquery_paths: set[str]
    alias: str | None
    can_be_cached: bool
    code_key: CodeKey
    col_names: list[str]
    conditions: _Conditions
    copied_from: SQLTranslator
    database: Database | _typeshed.MaybeNone
    distinct: bool
    expr_columns: list[list[str]]
    expr_monads: Sequence[Monad]
    expr_type: ExprType
    extractors: dict[str, Callable] | _typeshed.MaybeNone
    filter_num: int
    fixed_param_values: dict[VarKey | int, OptAttrValue]
    from_optimized: bool
    func_extractors_map: dict[Callable, dict[str, Callable]]
    func_vartypes: VarTypes
    groupby_monads: Sequence[Monad | MonadMixin] | None
    having_conditions: list[list[list[str | list]]]
    id: int
    injected: bool
    inside_order_by: bool
    left_join: bool
    limit: int | None
    namespace_stack: list[dict[str, Monad | MonadMixin]]
    offset: int | None
    optimize: str | None
    optimization_failed: bool
    order: list[str]
    original_code_key: CodeKey | None
    original_filter_num: int | None
    parent: SQLTranslator | None
    pickled_tree: BytesIO
    query_result_is_cacheable: bool
    registered_functions: dict[FuncType, type[Monad]]
    root_translator: SQLTranslator
    row_layout: list[tuple[Callable, int | slice, str]] | _typeshed.MaybeNone
    sqlquery: SqlQuery
    tableref: TableRef | JoinedTableRef | ExprJoinedTableRef
    vars: QueryVars | None
    vartypes: VarTypes | _typeshed.MaybeNone
    dialect: ClassVar[str | _typeshed.MaybeNone]
    json_path_wildcard_syntax: ClassVar[bool]
    json_values_are_comparable: ClassVar[bool]
    row_value_syntax: ClassVar[bool]
    rowid_support: ClassVar[bool]

    def __enter__(self) -> None: ...
    def __exit__(
        self,
        exc_type: type[BaseException] | None,
        exc_val: BaseException | None,
        exc_tb: types.TracebackType | None,
    ) -> None: ...
    def default_post(self, node): ...
    def dispatch(self, node: ast.AST) -> None: ...
    def dispatch_external(self, node: ast.AST) -> None: ...
    def call(self, method: Callable, node: ast.AST) -> Monad | None: ...
    def __repr__(self): ...
    def deepcopy(self) -> SQLTranslator: ...
    def __init__(
        self,
        tree: ast.GeneratorExp,
        parent_translator: SQLTranslator | None,
        code_key: CodeKey | None = None,
        filter_num: int | None = None,
        extractors: dict[str, Callable] | None = None,
        vars: QueryVars | None = None,
        vartypes: VarTypes | None = None,
        left_join: bool = False,
        optimize: str | None = None,
    ) -> None: ...
    def init(
        self,
        tree: ast.GeneratorExp,
        parent_translator: SQLTranslator | None,
        code_key: CodeKey | None = None,
        filter_num: int | None = None,
        extractors: dict[str, Callable] | None = None,
        vars: QueryVars | None = None,
        vartypes: VarTypes | None = None,
        left_join: bool = False,
        optimize: str | None = None,
    ) -> None: ...
    @property
    def namespace(self) -> dict[str, Monad | MonadMixin]: ...
    def can_be_optimized(self) -> str | bool: ...
    def process_query_qual(
        self,
        prev_translator: SQLTranslator,
        prev_limit: int | None,
        prev_offset: int | None,
        names: tuple[str, ...],
        try_extend_prev_query: bool = False,
    ) -> None: ...
    def construct_subquery_ast(
        self,
        limit: int | None = None,
        offset: int | None = None,
        aliases: list[str] | None = None,
        star: str | None = None,
        distinct: bool | None = None,
        is_not_null_checks: bool = False,
    ) -> _Ast: ...
    def construct_sql_ast(
        self,
        limit: int | None = None,
        offset: int | None = None,
        distinct: bool | None = None,
        aggr_func_name: str | None = None,
        aggr_func_distinct: bool | None = None,
        sep: str | None = None,
        for_update: bool = False,
        nowait: bool = False,
        skip_locked: bool = False,
        is_not_null_checks: bool = False,
    ) -> tuple[_Ast, AttrOffsets | None]: ...
    def construct_delete_sql_ast(
        self,
    ) -> list[str | list[str | list[str | int | list | None]]] | None: ...
    def get_used_attrs(self) -> set[Attribute] | Any: ...
    def without_order(self) -> SQLTranslator: ...
    def order_by_numbers(self, numbers: tuple[int, ...]) -> SQLTranslator: ...
    def order_by_attributes(
        self, attrs: tuple[Attribute | DescWrapper, ...]
    ) -> SQLTranslator: ...
    def apply_kwfilters(
        self,
        filterattrs: Iterable[tuple[Attribute, int, bool]],
        original_names: bool = False,
    ) -> SQLTranslator: ...
    def apply_lambda(
        self,
        func_id: str | int,
        filter_num: int,
        order_by: bool,
        func_ast: ast.expr,
        argnames: list[str],
        original_names: bool,
        extractors: dict[str, Callable],
        vars: QueryVars | None,
        vartypes: VarTypes,
    ) -> SQLTranslator: ...
    def preGeneratorExp(self, node: ast.GeneratorExp) -> QuerySetMonad: ...
    def postExpr(self, node: ast.Expr) -> ExprMonad: ...
    def preCompare(self, node: ast.Compare) -> BoolMonad: ...
    def postConstant(self, node: ast.Constant) -> ConstMonad | ListMonad: ...
    def postList(self, node: ast.List) -> ListMonad: ...
    def postTuple(self, node: ast.Tuple) -> ListMonad: ...
    def postName(self, node: ast.Name) -> Monad: ...
    def resolve_name(self, name: str) -> Monad: ...
    def postAdd(self, node: ast.BinOp) -> ExprMonad: ...
    def postSub(
        self, node: ast.BinOp
    ) -> NumericExprMonad | TimedeltaExprMonad | DatetimeExprMonad | DateExprMonad: ...
    def postMult(self, node: ast.BinOp) -> NumericExprMonad: ...
    def postMatMult(self, node): ...
    def postDiv(self, node: ast.BinOp) -> NumericExprMonad: ...
    def postFloorDiv(self, node): ...
    def postMod(self, node): ...
    def postLShift(self, node): ...
    def postRShift(self, node): ...
    def postPow(self, node: ast.BinOp) -> NumericExprMonad: ...
    def postUSub(self, node: ast.UnaryOp) -> NumericExprMonad: ...
    def postAttribute(self, node: ast.Attribute) -> Monad: ...
    def postAnd(self, node: ast.BoolOp) -> AndMonad: ...
    def postOr(self, node: ast.BoolOp) -> OrMonad: ...
    def postBitOr(self, node): ...
    def postBitAnd(self, node): ...
    def postBitXor(self, node): ...
    def postNot(self, node: ast.UnaryOp) -> BoolMonad: ...
    def preCall(self, node: ast.Call) -> Monad | None: ...
    def postCall(self, node: ast.Call) -> Monad: ...
    def postkeyword(self, node: ast.keyword) -> None: ...
    def postSubscript(self, node: ast.Subscript) -> Monad: ...
    def postSlice(self, node: ast.Slice) -> None: ...
    def postIfExp(self, node: ast.IfExp) -> ExprMonad: ...
    def postJoinedStr(self, node: ast.JoinedStr) -> StringExprMonad: ...
    def postFormattedValue(self, node: ast.FormattedValue) -> AttrMonad: ...
    hint_join: Incomplete

def combine_limit_and_offset(
    limit: int | None, offset: int | None, limit2: int | None, offset2: int | None
) -> tuple[int | None, int | None]: ...
def coerce_monads(
    m1: Monad, m2: Monad, for_comparison: bool = False
) -> tuple[EntityMeta | type[AttrValue] | SetType | None, Monad, Monad]: ...

max_alias_length: int

class SqlQuery:
    alias_counters: dict[str, int]
    conditions: _Conditions
    expr_counter: IntegerGenerator
    expr_list: list[list[str]]
    from_ast: _Ast
    left_join: bool
    outer_conditions: _Conditions
    parent_sqlquery: SqlQuery | None
    tablerefs: dict[str, TableRef | JoinedTableRef]
    translator: SQLTranslator
    used_from_subquery: bool

    def __init__(
        self,
        translator: SQLTranslator,
        parent_sqlquery: SqlQuery | None = None,
        left_join: bool = False,
    ) -> None: ...
    def get_tableref(self, name_path: str) -> TableRef | JoinedTableRef | None: ...
    def add_tableref(
        self,
        name_path: str,
        parent_tableref: TableRef | JoinedTableRef,
        attr: Attribute,
    ) -> JoinedTableRef: ...
    def make_alias(self, name: str) -> str: ...
    def join_table(
        self,
        parent_alias: str,
        alias: str,
        table_name: str,
        join_cond: list[
            str
            | list[list[str] | str]
            | list[str]
            | list[str | list[str] | list[list[str]]]
        ],
    ) -> None: ...

class TableRef:
    alias: str
    can_affect_distinct: bool
    entity: EntityMeta
    joined: bool
    name_path: str
    sqlquery: SqlQuery
    used_attrs: set[Attribute]

    def __init__(self, sqlquery: SqlQuery, name: str, entity: EntityMeta) -> None: ...
    def make_join(self, pk_only: bool = False) -> tuple[str, list[str] | None]: ...

class ExprTableRef(TableRef):
    subquery_ast: _Ast
    expr_names: tuple[str, ...]
    expr_aliases: list[str]

    def __init__(
        self,
        sqlquery: SqlQuery,
        name: str,
        subquery_ast: _Ast,
        expr_names: tuple[str, ...],
        expr_aliases: list[str],
    ) -> None: ...
    def make_join(self, pk_only: bool = False) -> tuple[str, list[str] | None]: ...

class StarTableRef(TableRef):
    subquery_ast: _Ast

    def __init__(
        self, sqlquery: SqlQuery, name: str, entity: EntityMeta, subquery_ast: _Ast
    ) -> None: ...
    def make_join(self, pk_only: bool = False) -> tuple[str, list[str]]: ...

class ExprJoinedTableRef:
    alias: str | _typeshed.MaybeNone
    can_affect_distinct: bool
    entity: EntityMeta
    joined: bool
    name: str
    name_path: str
    parent_columns: list[str]
    parent_tableref: ExprTableRef
    pk_columns: list[str] | _typeshed.MaybeNone
    sqlquery: SqlQuery
    used_attrs: set[Attribute]

    def __init__(
        self,
        sqlquery: SqlQuery,
        parent_tableref: ExprTableRef,
        parent_columns: list[str],
        name: str,
        entity: EntityMeta,
    ) -> None: ...
    def make_join(self, pk_only: bool = False) -> tuple[str, list[str]]: ...

class JoinedTableRef:
    alias: str | _typeshed.MaybeNone
    can_affect_distinct: bool
    entity: EntityMeta
    joined: bool
    name_path: str
    optimized: bool | None
    parent_tableref: TableRef | JoinedTableRef
    pk_columns: list[str] | _typeshed.MaybeNone
    sqlquery: SqlQuery
    used_attrs: set[Attribute]
    var_name: str | None

    def __init__(
        self,
        sqlquery: SqlQuery,
        name_path: str,
        parent_tableref: TableRef | JoinedTableRef,
        attr: Attribute,
    ) -> None: ...
    def make_join(self, pk_only: bool = False) -> tuple[str, list[str]]: ...
    attr: Incomplete

def wrap_monad_method(cls_name: str, func: Callable[..., _T]) -> Callable[..., _T]: ...

_ArrayType: TypeAlias = type[Array]
_PyTypeObj: TypeAlias = type
_NumericType: TypeAlias = type[Numeric]
_DateType: TypeAlias = type[date]
_DatetimeType: TypeAlias = type[datetime]
_TimeType: TypeAlias = type[time]
_TimedeltaType: TypeAlias = type[timedelta]
_StringType: TypeAlias = type[str]

class MonadMeta(type):
    aggregated: bool
    nullable: bool
    orderby_columns: Sequence[int]
    tableref: TableRef | JoinedTableRef | ExprJoinedTableRef | _typeshed.MaybeNone
    type: Any

    def __new__(
        mcs: type[_typeshed.Self],
        cls_name: str,
        bases: tuple[type[Monad | object]] | tuple[type[object], _typeshed.Self],
        cls_dict: dict[str, Any],
    ) -> type[_typeshed.Self]: ...

class MonadMixin(metaclass=MonadMeta):
    aggregated: bool
    nullable: bool
    type: VarType

    def getsql(self, sqlquery: SqlQuery | None = None) -> Any: ...

class Monad(metaclass=MonadMeta):
    aggregated: bool
    node: ast.AST | _typeshed.MaybeNone
    nogroup: bool
    nullable: bool
    orderby_columns: Sequence[int]
    tableref: TableRef | JoinedTableRef | ExprJoinedTableRef | _typeshed.MaybeNone
    translator: SQLTranslator
    disable_distinct: ClassVar[bool]
    disable_ordering: ClassVar[bool]

    def __init__(self, type: VarType, nullable: bool = True) -> None: ...
    def mixin_init(self) -> NoneMonad | None: ...
    def to_single_cell_value(self) -> Monad: ...
    def cmp(self, op: str, monad2: Monad) -> CmpMonad: ...
    def contains(
        self, item: Monad, /, not_in: bool = False
    ) -> BoolExprMonad | NoneMonad: ...
    def nonzero(self) -> BoolMonad | RawSQLMonad | NoneMonad: ...
    def negate(self) -> BoolMonad | JsonItemMonad | NoneMonad: ...
    def getattr(self, attrname: str) -> Monad: ...
    def len(self) -> Any: ...
    def count(self, distinct: NumericConstMonad | None = None) -> ExprMonad: ...
    def aggregate(
        self,
        func_name: str,
        distinct: NumericConstMonad | None = None,
        sep: str | None = None,
    ) -> ExprMonad | NoneMonad: ...
    def __call__(self, *args, **kwargs) -> Any: ...
    def __getitem__(self, key: Monad | slice, /) -> Any: ...
    def __add__(self, monad2: Monad, /) -> Callable[[Monad, Monad], Monad]: ...
    def __sub__(self, monad2: Monad, /) -> Callable[[Monad, Monad], Monad]: ...
    def __mul__(self, monad2: Monad, /) -> Callable[[Monad, Monad], Monad]: ...
    def __truediv__(self, monad2: Monad, /) -> Callable[[Monad, Monad], Monad]: ...
    def __floordiv__(self, monad2: Monad, /) -> Callable[[Monad, Monad], Monad]: ...
    def __pow__(self, monad2: Monad, /) -> Any: ...
    def __neg__(self) -> Any: ...
    def __or__(self, monad2: Monad, /) -> Callable[[Monad, Monad], Monad]: ...
    def __and__(self, monad2: Monad, /) -> Callable[[Monad, Monad], Monad]: ...
    def __xor__(self, monad2: Monad, /) -> Callable[[Monad, Monad], Monad]: ...
    def abs(self) -> Any: ...
    def cast_from_json(self, type: type) -> Any: ...
    def to_int(self) -> NumericExprMonad | NoneMonad: ...
    def to_str(self) -> StringExprMonad | NoneMonad: ...
    def to_real(self) -> NumericExprMonad | NoneMonad: ...
    def getsql(self, sqlquery: SqlQuery | None = None) -> Any: ...
    type: Incomplete

@overload
def distinct_from_monad(distinct: Monad | None, default: bool) -> bool: ...
@overload
def distinct_from_monad(
    distinct: Monad | None, default: None = None
) -> bool | None: ...

class RawSQLMonad(Monad):
    rawtype: RawSQLType
    varkey: tuple[int, str, int]

    def __init__(
        self, rawtype: RawSQLType, varkey: tuple[int, str, int], nullable: bool = True
    ) -> None: ...
    def contains(self, item: Monad, not_in: bool = False) -> BoolExprMonad: ...
    def nonzero(self) -> Self: ...
    def getsql(self, sqlquery: SqlQuery | None = None) -> list[list[str | list]]: ...

typeerror_re_1: Incomplete
typeerror_re_2: Incomplete

def reraise_improved_typeerror(
    exc: TypeError, func_name: str, orig_func_name: str
) -> NoReturn: ...
def raise_forgot_parentheses(monad) -> NoReturn: ...

class MethodMonad(Monad):
    parent: StringAttrMonad
    attrname: str

    def __init__(self, parent: StringAttrMonad, attrname: str) -> None: ...
    def getattr(self, attrname) -> Any: ...
    def __call__(self, *args, **kwargs) -> StringExprMonad: ...
    def contains(self, item, not_in=False): ...
    def nonzero(self): ...
    def negate(self): ...
    def aggregate(self, func_name, distinct=None, sep=None): ...
    def __getitem__(self, key): ...
    def __add__(self, monad2): ...
    def __sub__(self, monad2): ...
    def __mul__(self, monad2): ...
    def __truediv__(self, monad2): ...
    def __floordiv__(self, monad2): ...
    def __pow__(self, monad2): ...
    def __neg__(self): ...
    def abs(self): ...

class EntityMonad(Monad):
    type: SetType

    def __init__(self, entity: EntityMeta) -> None: ...
    def __getitem__(self, *args): ...

class ListMonad(Monad):
    items: list

    def __init__(self, items: list) -> None: ...
    def contains(self, x: Monad, not_in: bool = False) -> BoolExprMonad: ...
    def getsql(self, sqlquery: SqlQuery | None = None) -> list[list[str]]: ...

class BufferMixin(MonadMixin): ...
class UuidMixin(MonadMixin): ...

_binop_errmsg: str

def make_numeric_binop(
    op: str, sqlop: str
) -> Callable[[Monad, Monad], NumericExprMonad | NumericSetExprMonad]: ...

class NumericMixin(MonadMixin):
    type: _NumericType
    forced_distinct: bool
    translator: SQLTranslator

    def mixin_init(self) -> None: ...
    __add__: Callable[[Monad, Monad], Monad]
    __sub__: Callable[[Monad, Monad], Monad]
    __mul__: Callable[[Monad, Monad], Monad]
    __truediv__: Callable[[Monad, Monad], Monad]
    __floordiv__: Callable[[Monad, Monad], Monad]
    __mod__: Callable[[Monad, Monad], Monad]
    __and__: Callable[[Monad, Monad], Monad]
    __or__: Callable[[Monad, Monad], Monad]
    __xor__: Callable[[Monad, Monad], Monad]

    def __pow__(self, monad2: Monad) -> Monad: ...
    def __neg__(self) -> NumericExprMonad: ...
    def abs(self) -> NumericExprMonad: ...
    def nonzero(self) -> BoolExprMonad: ...
    def negate(self) -> BoolExprMonad: ...

def numeric_attr_factory(name: str) -> Callable[[Monad], NumericExprMonad]: ...
def make_datetime_binop(
    op: str, sqlop: str
) -> Callable[[DateMixin, TimedeltaMixin], DateExprMonad | DatetimeExprMonad]: ...

class DateMixin(MonadMixin):
    type: _DateType

    def mixin_init(self) -> None: ...
    attr_year: ClassVar[Callable[[Monad], NumericExprMonad]]
    attr_month: ClassVar[Callable[[Monad], NumericExprMonad]]
    attr_day: ClassVar[Callable[[Monad], NumericExprMonad]]

    def __add__(self, other: TimedeltaMixin) -> DateExprMonad | DatetimeExprMonad: ...
    def __sub__(
        self, other: TimedeltaMixin | DateMixin
    ) -> TimedeltaExprMonad | DateExprMonad | DatetimeExprMonad: ...

class TimeMixin(MonadMixin):
    type: _TimeType

    def mixin_init(self) -> None: ...
    attr_hour: ClassVar[Callable[[Monad], NumericExprMonad]]
    attr_minute: ClassVar[Callable[[Monad], NumericExprMonad]]
    attr_second: ClassVar[Callable[[Monad], NumericExprMonad]]

class TimedeltaMixin(MonadMixin):
    type: _TimedeltaType

    def mixin_init(self) -> None: ...

class DatetimeMixin(DateMixin):
    type: _DatetimeType

    def mixin_init(self) -> None: ...
    def call_date(self) -> DateExprMonad: ...
    attr_hour: ClassVar[Callable[[Monad], NumericExprMonad]]
    attr_minute: ClassVar[Callable[[Monad], NumericExprMonad]]
    attr_second: ClassVar[Callable[[Monad], NumericExprMonad]]

    def __add__(self, other: TimedeltaMixin) -> DatetimeExprMonad: ...
    def __sub__(
        self, other: TimedeltaMixin | DateMixin
    ) -> TimedeltaExprMonad | DatetimeExprMonad: ...

def make_string_binop(
    op: str, sqlop: str
) -> Callable[[Monad, Monad], StringExprMonad]: ...
def make_string_func(sqlop: str) -> Callable[[Monad], StringExprMonad]: ...

class StringMixin(MonadMixin):
    type: _StringType
    translator: SQLTranslator

    def mixin_init(self) -> None: ...
    __add__: Callable[[Monad, Monad], StringExprMonad]

    def __getitem__(
        self, index: NumericMixin | slice
    ) -> StringMixin | ConstMonad | ListMonad: ...
    def negate(self) -> BoolExprMonad: ...
    def nonzero(self) -> BoolExprMonad: ...
    def len(self) -> NumericExprMonad | ConstMonad | ListMonad: ...
    def contains(self, item: Monad, not_in: bool = False) -> BoolExprMonad: ...
    call_upper: ClassVar[Callable[[Monad], StringExprMonad]]
    call_lower: ClassVar[Callable[[Monad], StringExprMonad]]

    def call_startswith(
        self, arg: StringParamMonad | RawSQLMonad | StringConstMonad | NumericConstMonad
    ) -> BoolExprMonad: ...
    def call_endswith(
        self, arg: NumericConstMonad | StringConstMonad | StringParamMonad
    ) -> BoolExprMonad: ...
    def _like(
        self,
        item: RawSQLMonad | StringConstMonad | StringAttrMonad | StringParamMonad,
        before: str | None = None,
        after: str | None = None,
        not_like: bool = False,
    ) -> BoolExprMonad: ...
    def strip(
        self,
        chars: StringParamMonad | StringConstMonad | NumericConstMonad | None,
        strip_type: str,
    ) -> StringExprMonad: ...
    def call_strip(self, chars: NumericConstMonad | None = None) -> StringExprMonad: ...
    def call_lstrip(self, chars: StringConstMonad | None = None) -> StringExprMonad: ...
    def call_rstrip(
        self, chars: StringConstMonad | StringParamMonad | None = None
    ) -> StringExprMonad: ...

class JsonMixin:
    translator: SQLTranslator
    type: _PyTypeObj

    def getsql(self, sqlquery: SqlQuery | None = None) -> Any: ...
    disable_distinct: ClassVar[bool]
    disable_ordering: ClassVar[bool]

    def mixin_init(self) -> None: ...
    def get_path(self) -> tuple[JsonMixin, list]: ...
    def __getitem__(
        self, key: EllipsisMonad | NumericMixin | slice | StringMixin
    ) -> JsonItemMonad: ...
    def contains(self, key: Monad, not_in: bool = False) -> BoolExprMonad: ...
    def __or__(self, other): ...
    def len(self) -> NumericExprMonad: ...
    def cast_from_json(self, type: _PyTypeObj) -> Self | ExprMonad: ...
    def nonzero(self) -> BoolExprMonad: ...

class ArrayMixin(MonadMixin):
    type: _ArrayType
    translator: SQLTranslator

    def contains(self, key: Monad, not_in: bool = False) -> BoolExprMonad: ...
    def len(self) -> NumericExprMonad: ...
    def nonzero(self): ...
    def _index(
        self, index: NumericMixin | None, from_one: bool, plus_one: bool
    ) -> list[str | list | None] | None: ...
    def __getitem__(self, index: slice | NumericMixin) -> ExprMonad: ...

class ObjectMixin(MonadMixin):
    attr: Attribute
    parent: ObjectMixin
    tableref: TableRef | JoinedTableRef | ExprJoinedTableRef
    type: EntityMeta

    def mixin_init(self) -> None: ...
    def negate(self) -> BoolMonad: ...
    def nonzero(self) -> CmpMonad: ...
    def getattr(self, attrname: str) -> Monad: ...
    def requires_distinct(self, joined: bool = False) -> bool: ...

class ObjectIterMonad(ObjectMixin, Monad):
    tableref: TableRef | JoinedTableRef | ExprJoinedTableRef

    def __init__(
        self,
        tableref: TableRef | JoinedTableRef | ExprJoinedTableRef,
        entity: EntityMeta,
    ) -> None: ...
    def getsql(self, sqlquery: SqlQuery | None = None) -> list[list[str]]: ...
    def requires_distinct(self, joined: bool = False) -> bool: ...

class AttrMonad(Monad):
    parent: ObjectMixin

    @overload
    @staticmethod
    def new(
        parent: ObjectMixin, attr: Attribute[Numeric], *args, **kwargs
    ) -> NumericAttrMonad: ...
    @overload
    @staticmethod
    def new(
        parent: ObjectMixin, attr: Attribute[str], *args, **kwargs
    ) -> StringAttrMonad: ...
    @overload
    @staticmethod
    def new(
        parent: ObjectMixin, attr: Attribute[date], *args, **kwargs
    ) -> DateAttrMonad | DatetimeAttrMonad: ...
    @overload
    @staticmethod
    def new(
        parent: ObjectMixin, attr: Attribute[time], *args, **kwargs
    ) -> TimeAttrMonad: ...
    @overload
    @staticmethod
    def new(
        parent: ObjectMixin, attr: Attribute[timedelta], *args, **kwargs
    ) -> TimedeltaAttrMonad: ...
    @overload
    @staticmethod
    def new(
        parent: ObjectMixin, attr: Attribute[bytes], *args, **kwargs
    ) -> BufferAttrMonad: ...
    @overload
    @staticmethod
    def new(
        parent: ObjectMixin, attr: Attribute[UUID], *args, **kwargs
    ) -> UuidAttrMonad: ...
    @overload
    @staticmethod
    def new(
        parent: ObjectMixin, attr: Attribute[Json], *args, **kwargs
    ) -> JsonAttrMonad: ...
    @overload
    @staticmethod
    def new(
        parent: ObjectMixin, attr: Attribute[Array], *args, **kwargs
    ) -> ArrayAttrMonad: ...
    @overload
    @staticmethod
    def new(
        parent: ObjectMixin, attr: Attribute[Entity], *args, **kwargs
    ) -> ObjectAttrMonad: ...
    def __new__(cls, *args) -> Self: ...
    def __init__(
        self, parent: ObjectAttrMonad | ObjectIterMonad, attr: Attribute
    ) -> None: ...
    def getsql(self, sqlquery: SqlQuery | None = None) -> list[list[str]]: ...
    attr: Incomplete

class ObjectAttrMonad(ObjectMixin, AttrMonad):
    tableref: TableRef | JoinedTableRef | _typeshed.MaybeNone

    def __init__(
        self, parent: ObjectAttrMonad | ObjectIterMonad, attr: Attribute
    ) -> None: ...

class StringAttrMonad(StringMixin, AttrMonad): ...
class NumericAttrMonad(NumericMixin, AttrMonad): ...
class DateAttrMonad(DateMixin, AttrMonad): ...
class TimeAttrMonad(TimeMixin, AttrMonad): ...
class TimedeltaAttrMonad(TimedeltaMixin, AttrMonad): ...
class DatetimeAttrMonad(DatetimeMixin, AttrMonad): ...
class BufferAttrMonad(BufferMixin, AttrMonad): ...
class UuidAttrMonad(UuidMixin, AttrMonad): ...
class JsonAttrMonad(JsonMixin, AttrMonad): ...
class ArrayAttrMonad(ArrayMixin, AttrMonad): ...

class ParamMonad(Monad):
    paramkey: ParamKey

    @overload
    @staticmethod
    def new(t: type[Numeric], paramkey: ParamKey) -> NumericParamMonad: ...
    @overload
    @staticmethod
    def new(t: type[str], paramkey: ParamKey) -> StringParamMonad: ...
    @overload
    @staticmethod
    def new(
        t: type[date], paramkey: ParamKey
    ) -> DateParamMonad | DatetimeParamMonad: ...
    @overload
    @staticmethod
    def new(t: type[time], paramkey: ParamKey) -> TimeParamMonad: ...
    @overload
    @staticmethod
    def new(t: type[timedelta], paramkey: ParamKey) -> TimedeltaParamMonad: ...
    @overload
    @staticmethod
    def new(t: type[bytes], paramkey: ParamKey) -> BufferParamMonad: ...
    @overload
    @staticmethod
    def new(t: type[UUID], paramkey: ParamKey) -> UuidParamMonad: ...
    @overload
    @staticmethod
    def new(t: type[Json], paramkey: ParamKey) -> JsonParamMonad: ...
    @overload
    @staticmethod
    def new(t: type[Array], paramkey: ParamKey) -> ArrayParamMonad: ...
    @overload
    @staticmethod
    def new(t: EntityMeta, paramkey: ParamKey) -> ObjectParamMonad: ...
    def __new__(cls, *args, **kwargs) -> Self: ...
    def __init__(self, t: EntityMeta | PyType, paramkey: ParamKey) -> None: ...
    def getsql(
        self, sqlquery: SqlQuery | None = None
    ) -> Sequence[
        Sequence[
            str
            | ParamKey
            | Converter
            | Sequence[str | ParamKey | Converter | None]
            | None
        ]
    ]: ...
    converter: Incomplete

class ObjectParamMonad(ObjectMixin, ParamMonad):
    params: tuple[ParamKey, ...]

    def __init__(self, entity: EntityMeta, paramkey: ParamKey) -> None: ...
    def getsql(
        self, sqlquery: SqlQuery | None = None
    ) -> Sequence[Sequence[str | ParamKey | Converter]]: ...
    def requires_distinct(self, joined=False): ...

class StringParamMonad(StringMixin, ParamMonad): ...
class NumericParamMonad(NumericMixin, ParamMonad): ...
class DateParamMonad(DateMixin, ParamMonad): ...
class TimeParamMonad(TimeMixin, ParamMonad): ...
class TimedeltaParamMonad(TimedeltaMixin, ParamMonad): ...
class DatetimeParamMonad(DatetimeMixin, ParamMonad): ...
class BufferParamMonad(BufferMixin, ParamMonad): ...
class UuidParamMonad(UuidMixin, ParamMonad): ...

class ArrayParamMonad(ArrayMixin, ParamMonad):
    list_monad: ListMonad | None

    def __init__(
        self, t: type[Array], paramkey: ParamKey, list_monad: ListMonad | None = None
    ) -> None: ...
    def contains(self, key: Monad, not_in: bool = False) -> BoolExprMonad: ...

class JsonParamMonad(JsonMixin, ParamMonad):
    def getsql(
        self, sqlquery: SqlQuery | None = None
    ) -> Sequence[Sequence[str | Sequence[str | ParamKey | Converter | None]]]: ...

class ExprMonad(Monad):
    sql: _Sql

    @overload
    @staticmethod
    def new(t: type[Numeric], sql: _Sql, nullable: bool = True) -> NumericExprMonad: ...
    @overload
    @staticmethod
    def new(t: type[str], sql: _Sql, nullable: bool = True) -> StringExprMonad: ...
    @overload
    @staticmethod
    def new(
        t: type[date], sql: _Sql, nullable: bool = True
    ) -> DateExprMonad | DatetimeExprMonad: ...
    @overload
    @staticmethod
    def new(t: type[time], sql: _Sql, nullable: bool = True) -> TimeExprMonad: ...
    @overload
    @staticmethod
    def new(
        t: type[timedelta], sql: _Sql, nullable: bool = True
    ) -> TimedeltaExprMonad: ...
    @overload
    @staticmethod
    def new(t: type[Json], sql: _Sql, nullable: bool = True) -> JsonExprMonad: ...
    @overload
    @staticmethod
    def new(t: type[Array], sql: _Sql, nullable: bool = True) -> ArrayExprMonad: ...
    @overload
    @staticmethod
    def new(t: type[Entity], sql: _Sql, nullable: bool = True) -> ObjectExprMonad: ...
    def __new__(cls, *args, **kwargs) -> Self: ...
    def __init__(self, type: PyType, sql: _Sql, nullable: bool = True) -> None: ...
    def getsql(self, sqlquery: SqlQuery | None = None) -> list[_Sql] | _Sql: ...

class ObjectExprMonad(ObjectMixin, ExprMonad):
    def getsql(self, sqlquery: SqlQuery | None = None) -> _Sql: ...

class StringExprMonad(StringMixin, ExprMonad): ...
class NumericExprMonad(NumericMixin, ExprMonad): ...
class DateExprMonad(DateMixin, ExprMonad): ...
class TimeExprMonad(TimeMixin, ExprMonad): ...
class TimedeltaExprMonad(TimedeltaMixin, ExprMonad): ...
class DatetimeExprMonad(DatetimeMixin, ExprMonad): ...
class JsonExprMonad(JsonMixin, ExprMonad): ...
class ArrayExprMonad(ArrayMixin, ExprMonad): ...

class JsonItemMonad(JsonMixin, Monad):
    parent: JsonItemMonad | JsonAttrMonad

    def __init__(
        self,
        parent: JsonItemMonad | JsonAttrMonad,
        key: EllipsisMonad | NumericMixin | StringMixin | slice,
    ) -> None: ...
    def get_path(self) -> tuple[JsonMixin, list]: ...
    def to_int(self) -> NumericExprMonad: ...
    def to_str(self) -> StringExprMonad: ...
    def to_real(self) -> NumericExprMonad: ...
    @overload
    def cast_from_json(self, type: type[Json]) -> Self: ...
    @overload
    def cast_from_json(self, type: type[str]) -> StringExprMonad: ...
    @overload
    def cast_from_json(self, type: type[float]) -> NumericExprMonad: ...
    def getsql(
        self, sqlquery: SqlQuery | None = None
    ) -> list[list[str | list | None]]: ...
    key_ast: Incomplete

class ConstMonad(Monad, Generic[_CT]):
    value: _CT

    @overload
    @staticmethod
    def new(value: tuple) -> ListMonad: ...
    @overload
    @staticmethod
    def new(value: Numeric) -> NumericConstMonad: ...
    @overload
    @staticmethod
    def new(value: str) -> StringConstMonad: ...
    @overload
    @staticmethod
    def new(value: date) -> DateConstMonad | DatetimeConstMonad: ...
    @overload
    @staticmethod
    def new(value: time) -> TimeConstMonad: ...
    @overload
    @staticmethod
    def new(value: timedelta) -> TimedeltaConstMonad: ...
    @overload
    @staticmethod
    def new(value: None) -> NoneMonad: ...
    @overload
    @staticmethod
    def new(value: bytes) -> BufferConstMonad: ...
    @overload
    @staticmethod
    def new(value: Json) -> JsonConstMonad: ...
    @overload
    @staticmethod
    def new(value: types.EllipsisType) -> EllipsisMonad: ...
    @overload
    @staticmethod
    def new(
        value: object,
    ) -> (
        ListMonad
        | NumericConstMonad
        | StringConstMonad
        | DateConstMonad
        | DatetimeConstMonad
        | TimeConstMonad
        | TimedeltaConstMonad
        | NoneMonad
        | BufferConstMonad
        | JsonConstMonad
        | EllipsisMonad
    ): ...
    def __new__(cls, *args) -> Self: ...
    def __init__(self, value: _CT) -> None: ...
    def getsql(self, sqlquery: SqlQuery | None = None) -> list[Sequence[str | _CT]]: ...

class NoneMonad(ConstMonad[None]):
    def __init__(self, value: None = None) -> None: ...
    def cmp(self, op: str, monad2: Monad) -> CmpMonad: ...
    def contains(self, item: Monad, not_in: bool = False) -> NoneMonad: ...
    def nonzero(self) -> NoneMonad: ...
    def negate(self) -> NoneMonad: ...
    def getattr(self, attrname): ...
    def len(self) -> NoneMonad: ...
    def count(self, distinct: NumericConstMonad | None = None) -> NumericExprMonad: ...
    def aggregate(
        self,
        func_name: str,
        distinct: NumericConstMonad | None = None,
        sep: str | None = None,
    ) -> NoneMonad: ...
    def __call__(self, *args, **kwargs) -> NoneMonad: ...
    def __getitem__(self, key: Monad | slice) -> NoneMonad: ...
    def __add__(self, monad2: Monad) -> NoneMonad: ...
    def __sub__(self, monad2: Monad) -> NoneMonad: ...
    def __mul__(self, monad2: Monad) -> NoneMonad: ...
    def __truediv__(self, monad2: Monad) -> NoneMonad: ...
    def __floordiv__(self, monad2: Monad) -> NoneMonad: ...
    def __pow__(self, monad2: Monad) -> NoneMonad: ...
    def __neg__(self) -> NoneMonad: ...
    def __or__(self, monad2: Monad) -> NoneMonad: ...
    def __and__(self, monad2: Monad) -> NoneMonad: ...
    def __xor__(self, monad2: Monad) -> NoneMonad: ...
    def abs(self) -> NoneMonad: ...
    def to_int(self) -> NoneMonad: ...
    def to_str(self) -> NoneMonad: ...
    def to_real(self) -> NoneMonad: ...

class EllipsisMonad(ConstMonad[types.EllipsisType]): ...

class StringConstMonad(StringMixin, ConstMonad[str]):
    def len(self) -> NumericConstMonad: ...

class JsonConstMonad(JsonMixin, ConstMonad[Json]): ...
class BufferConstMonad(BufferMixin, ConstMonad[bytes]): ...
class NumericConstMonad(NumericMixin, ConstMonad[Numeric]): ...
class DateConstMonad(DateMixin, ConstMonad[date]): ...
class TimeConstMonad(TimeMixin, ConstMonad[time]): ...
class TimedeltaConstMonad(TimedeltaMixin, ConstMonad[timedelta]): ...
class DatetimeConstMonad(DatetimeMixin, ConstMonad[datetime]): ...

class BoolMonad(Monad):
    def __init__(self, nullable: bool | None = True) -> None: ...
    def nonzero(self) -> Self: ...

sql_negation: Incomplete

class BoolExprMonad(BoolMonad):
    sql: Sequence[Any]

    def __init__(self, sql: Sequence[Any], nullable: bool = True) -> None: ...
    def getsql(
        self, sqlquery: SqlQuery | None = None
    ) -> Sequence[Sequence[str | bool | list]]: ...
    def negate(self) -> BoolMonad: ...

cmp_ops: Incomplete
cmp_negate: Incomplete

class CmpMonad(BoolMonad):
    op: str
    aggregated: bool
    left: Monad
    right: Monad
    EQ: ClassVar[str]
    NE: ClassVar[str]

    def __init__(self, op: str, left: Monad, right: Monad) -> None: ...
    def negate(self) -> CmpMonad: ...
    def getsql(
        self, sqlquery: SqlQuery | None = None
    ) -> list[Sequence[str | list]]: ...

class LogicalBinOpMonad(BoolMonad):
    binop: LiteralString
    operands: list[Any]

    def __init__(self, operands: Sequence[BoolMonad | NumericMixin]) -> None: ...
    def getsql(
        self, sqlquery: SqlQuery | None = None
    ) -> list[Sequence[str | list]]: ...

class AndMonad(LogicalBinOpMonad): ...
class OrMonad(LogicalBinOpMonad): ...

class NotMonad(BoolMonad):
    operant: BoolMonad

    def __init__(self, operand: BoolMonad) -> None: ...
    def negate(self) -> BoolMonad: ...
    def getsql(
        self, sqlquery: SqlQuery | None = None
    ) -> list[
        list[
            str
            | list[str | list[str | int]]
            | list[str | list[str | list[str] | list[list[str]]]]
        ]
    ]: ...
    operand: Incomplete

class HybridFuncMonad(Monad):
    def __init__(self, func_type: FuncType, func_name: str, *params) -> None: ...
    def __call__(self, *args, **kwargs) -> Monad: ...
    func: Incomplete
    func_name: Incomplete
    params: Incomplete

class HybridMethodMonad(HybridFuncMonad):
    def __init__(
        self, parent: ObjectIterMonad, attrname: str, func: Callable
    ) -> None: ...

registered_functions: Incomplete

class FuncMonadMeta(MonadMeta):
    def __new__(
        mcs: type[_typeshed.Self],
        cls_name: str,
        bases: tuple[type[Monad], ...],
        cls_dict: dict[str, str | type[AttrValue] | Callable | tuple],
    ) -> type[_typeshed.Self]: ...

class FuncMonad(Monad, metaclass=FuncMonadMeta):
    def __call__(self, *args, **kwargs) -> Monad: ...
    def call(self, *args, **kwargs) -> Any: ...

def get_classes(classinfo: EntityMonad | ListMonad) -> Iterator[EntityMeta]: ...

class FuncIsinstanceMonad(FuncMonad):
    func: ClassVar[Callable[..., bool]]

    def call(
        self, obj: ObjectMixin, classinfo: EntityMonad | ListMonad
    ) -> BoolExprMonad: ...

class FuncBufferMonad(FuncMonad):
    func: ClassVar[Callable[..., bytes]]

    def call(
        self,
        source: StringConstMonad | str,
        encoding: StringConstMonad | str | None = None,
        errors: StringConstMonad | str | None = None,
    ) -> ConstMonad[bytes]: ...

class FuncBoolMonad(FuncMonad):
    func: ClassVar[Callable[..., bool]]

    def call(self, x): ...

class FuncIntMonad(FuncMonad):
    func: ClassVar[Callable[..., int]]

    def call(self, x: JsonItemMonad | StringExprMonad) -> NumericExprMonad: ...

class FuncStrMonad(FuncMonad):
    func: ClassVar[Callable[..., str]]

    def call(self, x: StringAttrMonad) -> StringExprMonad: ...

class FuncFloatMonad(FuncMonad):
    func: ClassVar[Callable[..., float]]

    def call(self, x: NumericAttrMonad) -> NumericExprMonad: ...

class FuncDecimalMonad(FuncMonad):
    func: ClassVar[Callable[..., Decimal]]

    def call(self, x: StringConstMonad) -> NumericConstMonad: ...

class FuncDateMonad(FuncMonad):
    func: ClassVar[Callable[..., date]]

    def call(self, year, month, day): ...
    def call_today(self): ...

class FuncTimeMonad(FuncMonad):
    func: ClassVar[Callable[..., time]]

    def call(self, *args) -> TimeConstMonad: ...

class FuncTimedeltaMonad(FuncMonad):
    func: ClassVar[Callable[..., timedelta]]

    def call(
        self,
        days: NumericConstMonad | None = None,
        seconds: NumericConstMonad | None = None,
        microseconds: NumericConstMonad | None = None,
        milliseconds: NumericConstMonad | None = None,
        minutes: NumericConstMonad | None = None,
        hours: NumericConstMonad | None = None,
        weeks: NumericConstMonad | None = None,
    ) -> TimedeltaConstMonad: ...

class FuncDatetimeMonad(FuncDateMonad):
    func: ClassVar[Callable[..., datetime]]

    def call(
        self,
        year: NumericConstMonad,
        month: StringConstMonad | NumericConstMonad,
        day: NumericConstMonad,
        hour: NumericConstMonad | None = None,
        minute: NumericConstMonad | None = None,
        second: NumericConstMonad | None = None,
        microsecond: NumericConstMonad | None = None,
    ) -> DatetimeConstMonad: ...
    def call_now(self): ...

class FuncBetweenMonad(FuncMonad):
    func: ClassVar[Callable[..., bool]]

    def call(self, x: Monad, a: Monad, b: Monad) -> BoolExprMonad: ...

class FuncConcatMonad(FuncMonad):
    func: ClassVar[Callable[..., str]]

    def call(self, *args) -> StringExprMonad: ...

class FuncLenMonad(FuncMonad):
    func: ClassVar[Callable[..., int]]

    def call(self, x: Monad) -> NumericExprMonad: ...

class FuncGetattrMonad(FuncMonad):
    func: ClassVar[Callable]

    def call(
        self,
        obj_monad: AttrSetMonad | StringAttrMonad | ObjectIterMonad,
        name_monad: NumericParamMonad
        | StringConstMonad
        | StringAttrMonad
        | StringParamMonad,
    ) -> Monad: ...

class FuncRawSQLMonad(FuncMonad):
    func: ClassVar[Callable[..., RawSQL]]

    def call(self, *args): ...

class FuncCountMonad(FuncMonad):
    func: ClassVar[
        tuple[
            Callable[..., int | itertools.count[int]],
            Callable[..., int | itertools.count[int]],
            Callable[..., int | itertools.count[int]],
        ]
    ]

    def call(
        self,
        x: AttrSetMonad
        | NumericAttrMonad
        | StringConstMonad
        | QuerySetMonad
        | ObjectIterMonad
        | None = None,
        distinct: BoolExprMonad | NumericConstMonad | None = None,
    ) -> ExprMonad: ...

class FuncAbsMonad(FuncMonad):
    func: ClassVar[Callable]

    def call(self, x: NumericAttrMonad) -> NumericExprMonad: ...

class FuncSumMonad(FuncMonad):
    func: ClassVar[
        tuple[
            Callable[[Iterable[Numeric]], Numeric],
            Callable[[Iterable[Numeric]], Numeric],
        ]
    ]

    def call(
        self,
        x: AttrSetMonad | NumericAttrMonad | QuerySetMonad,
        distinct: NumericConstMonad | None = None,
    ) -> ExprMonad | NoneMonad: ...

class FuncAvgMonad(FuncMonad):
    func: ClassVar[
        tuple[
            Callable[[Iterable[float]], float | None],
            Callable[[Iterable[float]], float | None],
        ]
    ]

    def call(
        self,
        x: AttrSetMonad | JsonItemMonad | NumericAttrMonad | QuerySetMonad,
        distinct: NumericConstMonad | None = None,
    ) -> ExprMonad | NoneMonad: ...

class FuncGroupConcatMonad(FuncMonad):
    func: ClassVar[
        tuple[
            Callable[[Iterable | None, str], str | None],
            Callable[[Iterable | None, str], str | None],
        ]
    ]

    def call(
        self,
        x: AttrSetMonad | NumericAttrMonad | QuerySetMonad,
        sep: StringConstMonad | str | None = None,
        distinct: NumericConstMonad | None = None,
    ) -> ExprMonad | NoneMonad: ...

class FuncCoalesceMonad(FuncMonad):
    func: ClassVar[Callable[[Sequence[OptAttrValue]], OptAttrValue]]

    def call(self, *args) -> ExprMonad: ...

class FuncDistinctMonad(FuncMonad):
    func: ClassVar[
        tuple[
            Callable[[Sequence], defaultdict[Any, int]],
            Callable[[Sequence], defaultdict[Any, int]],
        ]
    ]

    def call(self, x: Monad) -> MonadMixin: ...

class FuncMinMonad(FuncMonad):
    func: ClassVar[tuple[Callable, Callable]]

    def call(self, *args) -> ExprMonad: ...

class FuncMaxMonad(FuncMonad):
    func: ClassVar[tuple[Callable, Callable]]

    def call(self, *args) -> ExprMonad: ...

def minmax(monad: FuncMaxMonad | FuncMinMonad, sqlop: str, *args) -> ExprMonad: ...

class FuncSelectMonad(FuncMonad):
    func: ClassVar[Callable[..., Query]]

    def call(self, queryset: QuerySetMonad) -> QuerySetMonad: ...

class FuncExistsMonad(FuncMonad):
    func: ClassVar[Callable[..., bool]]

    def call(self, arg: AttrSetMonad | QuerySetMonad) -> BoolExprMonad: ...

class FuncDescMonad(FuncMonad):
    func: ClassVar[Callable[..., DescWrapper | Attribute | AttrValue]]

    def call(self, expr: NumericAttrMonad | StringAttrMonad) -> DescMonad: ...

class DescMonad(Monad):
    expr: NumericAttrMonad | StringAttrMonad

    def __init__(self, expr: NumericAttrMonad | StringAttrMonad) -> None: ...
    def getsql(
        self, sqlquery: SqlQuery | None = None
    ) -> list[list[list[str] | str]]: ...

class JoinMonad(Monad):
    hint_join_prev: bool

    def __init__(self, type: Callable) -> None: ...
    def __call__(self, x: CmpMonad | BoolExprMonad) -> BoolMonad: ...

class FuncRandomMonad(FuncMonad):
    func: ClassVar[Callable[[], float]]

    def __init__(self, type: Callable) -> None: ...
    def __call__(self) -> NumericExprMonad: ...

class SetMixin(MonadMixin):
    type: SetType
    forced_distinct: bool

    def call_distinct(self) -> SetMixin: ...

def make_attrset_binop(
    op: str, sqlop: str
) -> Callable[[Monad, Monad], NumericSetExprMonad]: ...

class AttrSetMonad(SetMixin, Monad):
    parent: AttrSetMonad | ObjectIterMonad
    sqlquery: SqlQuery | None
    tableref: TableRef | JoinedTableRef | ExprJoinedTableRef | None

    def __init__(
        self, parent: AttrSetMonad | ObjectIterMonad, attr: Attribute
    ) -> None: ...
    def cmp(self, op: str, monad2: Monad): ...
    def contains(self, item: Monad, not_in: bool = False) -> BoolExprMonad: ...
    def getattr(self, attrname: str) -> Monad: ...
    def call_select(self) -> AttrSetMonad: ...
    call_filter = call_select

    def call_exists(self): ...
    def requires_distinct(
        self, joined: bool = False, for_count: bool = False
    ) -> bool: ...
    def count(self, distinct: NumericConstMonad | None = None) -> ExprMonad: ...
    def aggregate(
        self,
        func_name: str,
        distinct: NumericConstMonad | None = None,
        sep: str | None = None,
    ) -> ExprMonad: ...
    def nonzero(self) -> BoolExprMonad: ...
    def negate(self) -> BoolExprMonad: ...
    call_is_empty = negate

    def make_tableref(
        self, sqlquery: SqlQuery
    ) -> TableRef | JoinedTableRef | ExprJoinedTableRef: ...
    def make_expr_list(self) -> list[list[str]]: ...
    def _aggregated_scalar_subselect(
        self, make_aggr: Callable, extra_grouping: bool = False
    ) -> tuple[list, bool]: ...
    def _joined_subselect(
        self,
        make_aggr: Callable,
        extra_grouping: bool = False,
        coalesce_to_zero: bool = False,
    ) -> tuple[list, bool]: ...
    def _subselect(
        self, sqlquery: SqlQuery | None = None, extract_outer_conditions: bool = True
    ) -> SqlQuery: ...
    def getsql(self, sqlquery: SqlQuery | None = None) -> list[list[str]]: ...
    __add__: Callable[[Monad, Monad], NumericSetExprMonad]
    __sub__: Callable[[Monad, Monad], NumericSetExprMonad]
    __mul__: Callable[[Monad, Monad], NumericSetExprMonad]
    __truediv__: Callable[[Monad, Monad], NumericSetExprMonad]
    __floordiv__: Callable[[Monad, Monad], NumericSetExprMonad]
    attr: Incomplete

def make_numericset_binop(
    op: str, sqlop: str
) -> Callable[[Monad, Monad], NumericSetExprMonad]: ...

class NumericSetExprMonad(SetMixin, Monad):
    op: str
    sqlop: str
    left: Monad
    right: Monad

    def __init__(self, op: str, sqlop: str, left: Monad, right: Monad) -> None: ...
    def aggregate(
        self,
        func_name: str,
        distinct: NumericConstMonad | None = None,
        sep: str | None = None,
    ) -> ExprMonad: ...
    def getsql(self, sqlquery: SqlQuery | None = None) -> list[list[str]]: ...
    __add__: Callable[[Monad, Monad], NumericSetExprMonad]
    __sub__: Callable[[Monad, Monad], NumericSetExprMonad]
    __mul__: Callable[[Monad, Monad], NumericSetExprMonad]
    __truediv__: Callable[[Monad, Monad], NumericSetExprMonad]
    __floordiv__: Callable[[Monad, Monad], NumericSetExprMonad]

class QuerySetMonad(SetMixin, Monad):
    subtranslator: SQLTranslator
    item_type: ExprType
    limit: int | None
    nogroup: bool
    offset: int | None

    def __init__(self, subtranslator: SQLTranslator) -> None: ...
    def to_single_cell_value(self) -> ExprMonad: ...
    def requires_distinct(self, joined=False): ...
    def call_limit(
        self,
        limit: int | NumericConstMonad | NoneMonad | None = None,
        offset: int | NumericConstMonad | None = None,
    ) -> QuerySetMonad: ...
    def contains(self, item: Monad, not_in: bool = False) -> BoolExprMonad: ...
    def nonzero(self) -> BoolExprMonad: ...
    def negate(self) -> BoolExprMonad: ...
    def count(
        self, distinct: NumericConstMonad | BoolExprMonad | None = None
    ) -> ExprMonad: ...
    def aggregate(
        self,
        func_name: str,
        distinct: NumericConstMonad | None = None,
        sep: str | None = None,
    ) -> ExprMonad: ...
    def call_count(self, distinct: NumericConstMonad | None = None) -> ExprMonad: ...
    def call_sum(self, distinct: NumericConstMonad | None = None) -> ExprMonad: ...
    def call_min(self) -> ExprMonad: ...
    def call_max(self) -> ExprMonad: ...
    def call_avg(self, distinct: NumericConstMonad | None = None) -> ExprMonad: ...
    def call_group_concat(
        self, sep: str | None = None, distinct: NumericConstMonad | None = None
    ) -> ExprMonad: ...
    def getsql(self, sqlquery: SqlQuery | None = None) -> list[list[str | list]]: ...

def find_or_create_having_ast(sections: list) -> list: ...

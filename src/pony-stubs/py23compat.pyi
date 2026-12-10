from typing import Any, Protocol

class Comparable(Protocol):
    def __lt__(self, other: Any) -> bool: ...
    def __gt__(self, other: Any) -> bool: ...

PYPY: bool
PY311: bool
PY312: bool
PY313: bool
PY314: bool
unicode: type[str]
buffer: type[bytes]
int_types: tuple[type[int]]

def cmp(a: Comparable, b: Comparable) -> int: ...

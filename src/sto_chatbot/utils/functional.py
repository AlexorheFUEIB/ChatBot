from collections.abc import Iterable
from typing import Callable

def compose[A, B, C](f: Callable[[A], B], g: Callable[[B], C]) -> Callable[[A], C]:
    def gof(x: A, /) -> C:
        return g(f(x))

    return gof


def filter_map[A, B](
    filter_func: Callable[[A], bool], map_func: Callable[[A], B], iter: Iterable[A]
) -> Iterable[B]:
    return map(map_func, filter(filter_func, iter))

import os
import pickle
from collections import deque
from collections.abc import Callable, Iterator
from concurrent.futures import ProcessPoolExecutor
from typing import TypeVar

from logic import (
    _iter_x_values,
    _validate_function,
    _validated_interval,
)


T = TypeVar("T")


def default_worker_count() -> int:
    """Возвращает разумное число процессов по умолчанию."""
    return max(1, min(os.cpu_count() or 1, 4))


def _resolve_worker_count(workers: int | None) -> int:
    if workers is None:
        return default_worker_count()

    if isinstance(workers, bool) or not isinstance(workers, int):
        raise TypeError("Количество процессов должно быть целым числом.")

    if workers < 1:
        raise ValueError("Количество процессов должно быть положительным.")

    return workers


def _chunked(
    values: Iterator[float],
    chunk_size: int,
) -> Iterator[tuple[float, ...]]:
    """Разбивает поток значений на небольшие пакеты."""
    chunk: list[float] = []

    for value in values:
        chunk.append(value)

        if len(chunk) == chunk_size:
            yield tuple(chunk)
            chunk.clear()

    if chunk:
        yield tuple(chunk)


def _apply_chunk(
    function: Callable[[float], T],
    values: tuple[float, ...],
) -> tuple[T, ...]:
    """Выполняется в дочернем процессе."""
    return tuple(function(value) for value in values)


def parallel_generate_function_values(
    a: int | float,
    b: int | float,
    function: Callable[[float], T],
    workers: int | None = None,
    chunksize: int = 64,
) -> Iterator[T]:
    """
    Параллельно генерирует значения функции на отрезке [a; b].

    При workers > 1 функция и возвращаемые ею значения должны быть
    сериализуемыми средствами pickle. Выдача результатов сохраняет порядок.
    """
    _validate_function(function)
    start, end = _validated_interval(a, b)
    worker_count = _resolve_worker_count(workers)

    if isinstance(chunksize, bool) or not isinstance(chunksize, int):
        raise TypeError("Размер пакета chunksize должен быть целым числом.")

    if chunksize < 1:
        raise ValueError("Размер пакета chunksize должен быть положительным.")

    # Один процесс не даёт параллельного ускорения. Используем обычный цикл
    # и, в частности, не требуем сериализуемости функции.
    if worker_count == 1:
        for x in _iter_x_values(start, end):
            yield function(x)
        return

    try:
        pickle.dumps(function)
    except Exception as error:
        raise TypeError(
            "Для нескольких процессов функция должна быть pickle-сериализуемой. "
            "Используйте функцию верхнего уровня, а не lambda."
        ) from error

    chunks = iter(_chunked(_iter_x_values(start, end), chunksize))
    executor = ProcessPoolExecutor(max_workers=worker_count)
    pending = deque()
    max_in_flight = worker_count * 2

    try:
        # Ограничиваем количество одновременно отправленных пакетов,
        # чтобы не загружать весь диапазон в память.
        for _ in range(max_in_flight):
            try:
                chunk = next(chunks)
            except StopIteration:
                break

            pending.append(executor.submit(_apply_chunk, function, chunk))

        while pending:
            future = pending.popleft()
            results = future.result()

            try:
                next_chunk = next(chunks)
            except StopIteration:
                pass
            else:
                pending.append(
                    executor.submit(_apply_chunk, function, next_chunk)
                )

            yield from results

    finally:
        for future in pending:
            future.cancel()

        executor.shutdown(wait=True, cancel_futures=True)
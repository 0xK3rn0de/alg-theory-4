import math
from collections.abc import Callable, Iterator
from typing import TypeVar


DIGITS = "0123456789"
STEP = 0.01
T = TypeVar("T")


def generate_three_digit_numbers(digits: str = DIGITS) -> Iterator[int]:
    """Генерирует целые числа для всех комбинаций из трёх цифр."""
    if not isinstance(digits, str):
        raise TypeError("Набор цифр должен быть строкой.")

    if not digits or any(char not in DIGITS for char in digits):
        raise ValueError("Строка должна содержать цифры от 0 до 9.")

    for first in digits:
        for second in digits:
            for third in digits:
                yield int(first + second + third)


def _to_finite_float(value: object, parameter_name: str) -> float:
    """Проверяет числовой параметр и преобразует его в конечное число."""
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise TypeError(f"Параметр {parameter_name} должен быть числом.")

    try:
        number = float(value)
    except OverflowError as error:
        raise ValueError(f"Параметр {parameter_name} слишком велик.") from error

    if not math.isfinite(number):
        raise ValueError(f"Параметр {parameter_name} должен быть конечным числом.")

    return number


def _validated_interval(a: int | float, b: int | float) -> tuple[float, float]:
    start = _to_finite_float(a, "a")
    end = _to_finite_float(b, "b")

    if start > end:
        raise ValueError("Начало диапазона a не должно быть больше b.")

    return start, end


def _validate_function(function: object) -> None:
    if not callable(function):
        raise TypeError("Параметр function должен быть функцией.")


def _iter_x_values(start: float, end: float) -> Iterator[float]:
    """Генерирует значения x с шагом 0.01."""
    index = 0

    while True:
        # Вычисление по индексу не накапливает погрешность шага.
        x = round(start + index * STEP, 10)

        if x > end:
            break

        yield x
        index += 1


def generate_function_values(
    a: int | float,
    b: int | float,
    function: Callable[[float], T],
) -> Iterator[T]:
    """Последовательно генерирует значения функции на отрезке [a; b]."""
    _validate_function(function)
    start, end = _validated_interval(a, b)

    for x in _iter_x_values(start, end):
        yield function(x)


def get_sort(source: dict[str, T]) -> list[T]:
    """Возвращает значения словаря в порядке убывания строковых ключей."""
    if not isinstance(source, dict):
        raise TypeError("На вход get_sort должен поступать словарь.")

    if any(not isinstance(key, str) for key in source):
        raise TypeError("Все ключи словаря должны быть строками.")

    return [source[key] for key in sorted(source, reverse=True)]
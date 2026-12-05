from itertools import islice

import pytest

from logic import (
    generate_function_values,
    generate_three_digit_numbers,
    get_sort,
)


def test_three_digit_generator_returns_integers() -> None:
    values = list(generate_three_digit_numbers())

    assert len(values) == 1000
    assert values[:12] == list(range(12))
    assert values[-1] == 999
    assert all(type(value) is int for value in values)


@pytest.mark.parametrize(
    ("digits", "exception"),
    [
        ("", ValueError),
        ("12a", ValueError),
        (None, TypeError),
    ],
)
def test_three_digit_generator_rejects_invalid_digits(digits, exception) -> None:
    with pytest.raises(exception):
        list(generate_three_digit_numbers(digits))


def test_function_generator_returns_first_20_values() -> None:
    values = list(
        islice(
            generate_function_values(-20, 100, lambda x: -1.5 * x + 2),
            20,
        )
    )

    expected = [
        -1.5 * (-20 + index * 0.01) + 2
        for index in range(20)
    ]

    assert values == pytest.approx(expected)


def test_function_generator_includes_endpoint() -> None:
    values = list(generate_function_values(0, 0.02, lambda x: x))

    assert values == pytest.approx([0, 0.01, 0.02])


@pytest.mark.parametrize(
    ("a", "b", "exception"),
    [
        (1, 0, ValueError),
        (float("nan"), 1, ValueError),
        (0, float("inf"), ValueError),
        ("0", 1, TypeError),
    ],
)
def test_function_generator_rejects_invalid_arguments(a, b, exception) -> None:
    with pytest.raises(exception):
        list(generate_function_values(a, b, lambda x: x))


def test_function_generator_rejects_non_callable_function() -> None:
    with pytest.raises(TypeError):
        list(generate_function_values(0, 1, None))


def test_get_sort_sorts_keys_in_descending_order() -> None:
    source = {
        "cat": "кот",
        "horse": "лошадь",
        "tree": "дерево",
        "dog": "собака",
        "book": "книга",
    }

    assert get_sort(source) == ["дерево", "лошадь", "собака", "кот", "книга"]


def test_get_sort_handles_empty_dictionary() -> None:
    assert get_sort({}) == []


@pytest.mark.parametrize("source", [None, [], "not a dictionary"])
def test_get_sort_rejects_non_dictionary(source) -> None:
    with pytest.raises(TypeError):
        get_sort(source)


def test_get_sort_rejects_non_string_keys() -> None:
    with pytest.raises(TypeError):
        get_sort({"valid": "значение", 1: "неверный ключ"})
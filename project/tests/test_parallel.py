import pytest

from logic import generate_function_values
from parallel import parallel_generate_function_values


def test_parallel_generator_matches_sequential_and_preserves_order() -> None:
    expected = list(generate_function_values(-0.02, 0.02, abs))
    actual = list(
        parallel_generate_function_values(
            -0.02,
            0.02,
            abs,
            workers=2,
            chunksize=2,
        )
    )

    assert actual == pytest.approx(expected)


def test_one_worker_accepts_lambda() -> None:
    actual = list(
        parallel_generate_function_values(
            0,
            0.02,
            lambda x: x * 2,
            workers=1,
        )
    )

    assert actual == pytest.approx([0, 0.02, 0.04])


def test_multiple_workers_reject_lambda() -> None:
    generator = parallel_generate_function_values(
        0,
        1,
        lambda x: x,
        workers=2,
    )

    with pytest.raises(TypeError, match="pickle"):
        next(generator)


def test_parallel_generator_rejects_invalid_chunksize() -> None:
    generator = parallel_generate_function_values(
        0,
        1,
        abs,
        workers=2,
        chunksize=0,
    )

    with pytest.raises(ValueError):
        next(generator)
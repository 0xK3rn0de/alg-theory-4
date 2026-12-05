import argparse
import math
import multiprocessing
import time
from dataclasses import dataclass
from functools import partial

from logic import generate_function_values
from parallel import default_worker_count, parallel_generate_function_values


@dataclass(frozen=True)
class BenchmarkResult:
    points: int
    iterations: int
    workers: int
    chunksize: int
    sequential_time: float
    parallel_time: float
    speedup: float
    checksum: float


def cpu_bound_function(x: float, iterations: int = 1000) -> float:
    """Искусственная вычислительно тяжёлая функция для демонстрации."""
    value = x

    for index in range(iterations):
        value = math.sin(value + index * 1e-6) + math.sqrt(abs(value) + 1.0)

    return value


def _check_positive_int(value: object, name: str) -> int:
    if isinstance(value, bool) or not isinstance(value, int):
        raise TypeError(f"Параметр {name} должен быть целым числом.")
    if value < 1:
        raise ValueError(f"Параметр {name} должен быть положительным.")
    return value


def run_benchmark(
    points: int = 5000,
    iterations: int = 1000,
    workers: int | None = None,
    chunksize: int = 32,
) -> BenchmarkResult:
    points = _check_positive_int(points, "points")
    iterations = _check_positive_int(iterations, "iterations")
    chunksize = _check_positive_int(chunksize, "chunksize")

    if workers is None:
        workers = default_worker_count()
    else:
        workers = _check_positive_int(workers, "workers")

    function = partial(cpu_bound_function, iterations=iterations)
    end = round((points - 1) * 0.01, 10)

    started = time.perf_counter()
    sequential_checksum = sum(generate_function_values(0, end, function))
    sequential_time = time.perf_counter() - started

    started = time.perf_counter()
    parallel_checksum = sum(
        parallel_generate_function_values(
            0, end, function,
            workers=workers,
            chunksize=chunksize,
        )
    )
    parallel_time = time.perf_counter() - started

    if not math.isclose(
        sequential_checksum, parallel_checksum,
        rel_tol=1e-12, abs_tol=1e-12,
    ):
        raise RuntimeError(
            "Результаты последовательной и параллельной версий различаются."
        )

    speedup = sequential_time / parallel_time if parallel_time else float("inf")

    return BenchmarkResult(
        points=points,
        iterations=iterations,
        workers=workers,
        chunksize=chunksize,
        sequential_time=sequential_time,
        parallel_time=parallel_time,
        speedup=speedup,
        checksum=sequential_checksum,
    )


def positive_int(value: str) -> int:
    try:
        number = int(value)
    except ValueError as error:
        raise argparse.ArgumentTypeError("Ожидается целое число.") from error
    if number < 1:
        raise argparse.ArgumentTypeError("Число должно быть положительным.")
    return number


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Сравнение последовательного и параллельного генераторов."
    )
    parser.add_argument("--points", type=positive_int, default=5000)
    parser.add_argument("--iterations", type=positive_int, default=1000)
    parser.add_argument("--workers", type=positive_int, default=None)
    parser.add_argument("--chunksize", type=positive_int, default=32)

    args = parser.parse_args()
    result = run_benchmark(
        points=args.points,
        iterations=args.iterations,
        workers=args.workers,
        chunksize=args.chunksize,
    )

    print(f"Количество значений: {result.points}")
    print(f"Процессов: {result.workers}")
    print(f"Последовательно: {result.sequential_time:.3f} с")
    print(f"Параллельно:     {result.parallel_time:.3f} с")
    print(f"Ускорение:       {result.speedup:.2f}x")
    print(f"Контрольная сумма: {result.checksum:.12g} (результаты совпадают)")

    if result.speedup <= 1:
        print(
            "В этом запуске ускорения нет. Попробуйте увеличить --points "
            "или --iterations либо использовать компьютер с несколькими ядрами."
        )
    return 0


if __name__ == "__main__":
    multiprocessing.freeze_support()
    raise SystemExit(main())
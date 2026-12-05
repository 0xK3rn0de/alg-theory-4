import json

from PySide6.QtCore import QThread, Signal
from PySide6.QtWidgets import (
    QFormLayout,
    QLabel,
    QLineEdit,
    QMainWindow,
    QMessageBox,
    QPlainTextEdit,
    QPushButton,
    QTabWidget,
    QVBoxLayout,
    QWidget,
)

from benchmark import BenchmarkResult, run_benchmark
from logic import generate_function_values, generate_three_digit_numbers, get_sort
from parallel import default_worker_count

SAMPLE_DICTIONARY = {
    "cat": "кот",
    "horse": "лошадь",
    "tree": "дерево",
    "dog": "собака",
    "book": "книга",
}

class _BenchmarkWorker(QThread):
    """Выполняет бенчмарк в фоне, чтобы не блокировать интерфейс."""

    succeeded = Signal(object)   # BenchmarkResult
    failed = Signal(str)

    def __init__(self, points, iterations, workers, chunksize, parent=None):
        super().__init__(parent)
        self._points = points
        self._iterations = iterations
        self._workers = workers
        self._chunksize = chunksize

    def run(self) -> None:
        try:
            result = run_benchmark(
                points=self._points,
                iterations=self._iterations,
                workers=self._workers,
                chunksize=self._chunksize,
            )
        except Exception as error:  # noqa: BLE001
            self.failed.emit(str(error))
        else:
            self.succeeded.emit(result)

class MainWindow(QMainWindow):
    def __init__(self) -> None:
        super().__init__()

        self.setWindowTitle("Генераторы и встроенные функции Python")
        self.resize(800, 600)

        self.tabs = QTabWidget()
        self.tabs.addTab(self._create_task1_tab(), "Комбинации цифр")
        self.tabs.addTab(self._create_task2_tab(), "Значения функции")
        self.tabs.addTab(self._create_task3_tab(), "Сортировка словаря")
        self.tabs.addTab(self._create_benchmark_tab(), "Бенчмарк")

        self.setCentralWidget(self.tabs)

    def _create_task1_tab(self) -> QWidget:
        page = QWidget()
        layout = QVBoxLayout(page)

        layout.addWidget(QLabel("Первые 50 комбинаций из трёх цифр:"))

        self.combinations_button = QPushButton("Сгенерировать")
        self.combinations_button.clicked.connect(self.show_combinations)
        layout.addWidget(self.combinations_button)

        self.combinations_output = QPlainTextEdit()
        self.combinations_output.setReadOnly(True)
        layout.addWidget(self.combinations_output)

        return page

    def _create_task2_tab(self) -> QWidget:
        page = QWidget()
        layout = QVBoxLayout(page)

        form = QFormLayout()

        self.a_input = QLineEdit("-20")
        self.b_input = QLineEdit("100")
        form.addRow("Начало диапазона a:", self.a_input)
        form.addRow("Конец диапазона b:", self.b_input)
        layout.addLayout(form)

        layout.addWidget(QLabel("Функция: f(x) = -1.5x + 2. Выводятся первые 20 значений."))

        self.function_button = QPushButton("Вычислить")
        self.function_button.clicked.connect(self.show_function_values)
        layout.addWidget(self.function_button)

        self.function_output = QPlainTextEdit()
        self.function_output.setReadOnly(True)
        layout.addWidget(self.function_output)

        return page

    def _create_task3_tab(self) -> QWidget:
        page = QWidget()
        layout = QVBoxLayout(page)

        layout.addWidget(QLabel("Введите словарь в формате JSON:"))

        self.dictionary_input = QPlainTextEdit()
        self.dictionary_input.setPlainText(
            json.dumps(SAMPLE_DICTIONARY, ensure_ascii=False, indent=2)
        )
        layout.addWidget(self.dictionary_input)

        self.sort_button = QPushButton("Отсортировать ключи по убыванию")
        self.sort_button.clicked.connect(self.show_sorted_values)
        layout.addWidget(self.sort_button)

        self.sort_output = QPlainTextEdit()
        self.sort_output.setReadOnly(True)
        layout.addWidget(self.sort_output)

        return page

    def _create_benchmark_tab(self) -> QWidget:
        page = QWidget()
        layout = QVBoxLayout(page)

        description = QLabel(
            "Сравнение последовательной и параллельной генерации значений функции.\n\n"
            "Последовательно: значения f(x) для всех x на отрезке "
            "[0; 0.01·(points−1)] вычисляются в одном потоке через "
            "generate_function_values (обычный цикл).\n"
            "Параллельно: те же значения считаются через ProcessPoolExecutor "
            "в parallel_generate_function_values с заданным числом процессов "
            "и размером пакета.\n\n"
            "Функция cpu_bound_function искусственно тяжёлая (iterations "
            "итераций на каждое значение). Выводятся времена обоих вариантов, "
            "ускорение (во сколько раз параллельная версия быстрее) и "
            "контрольная сумма — она проверяется на совпадение между "
            "последовательной и параллельной версиями."
        )
        description.setWordWrap(True)
        layout.addWidget(description)

        form = QFormLayout()
        self.bench_points_input = QLineEdit("5000")
        self.bench_iterations_input = QLineEdit("1000")
        self.bench_workers_input = QLineEdit(str(default_worker_count()))
        self.bench_chunksize_input = QLineEdit("32")
        form.addRow("Количество значений (points):", self.bench_points_input)
        form.addRow("Итераций на значение (iterations):", self.bench_iterations_input)
        form.addRow("Процессов (workers):", self.bench_workers_input)
        layout.addLayout(form)

        self.benchmark_button = QPushButton("Запустить бенчмарк")
        self.benchmark_button.clicked.connect(self.run_benchmark_ui)
        layout.addWidget(self.benchmark_button)

        self.benchmark_output = QPlainTextEdit()
        self.benchmark_output.setReadOnly(True)
        layout.addWidget(self.benchmark_output)

        return page

    @staticmethod
    def _parse_int(text: str, name: str) -> int:
        try:
            return int(text.strip())
        except ValueError as error:
            raise ValueError(f"Поле «{name}» должно содержать целое число.") from error

    def run_benchmark_ui(self, _checked: bool = False) -> None:
        try:
            points = self._parse_int(self.bench_points_input.text(), "points")
            iterations = self._parse_int(
                self.bench_iterations_input.text(), "iterations"
            )
            chunksize = self._parse_int(
                self.bench_chunksize_input.text(), "chunksize"
            )
            workers_text = self.bench_workers_input.text().strip()
            workers = self._parse_int(workers_text, "workers") if workers_text else None
        except ValueError as error:
            self._show_error(error)
            return

        self.benchmark_output.clear()
        self.benchmark_output.appendPlainText("Выполняется...")
        self.benchmark_button.setEnabled(False)

        self._benchmark_worker = _BenchmarkWorker(
            points, iterations, workers, chunksize, self
        )
        self._benchmark_worker.succeeded.connect(self._on_benchmark_succeeded)
        self._benchmark_worker.failed.connect(self._on_benchmark_failed)
        self._benchmark_worker.finished.connect(self._on_benchmark_finished)
        self._benchmark_worker.start()

    def _on_benchmark_succeeded(self, result: BenchmarkResult) -> None:
        self.benchmark_output.clear()
        self.benchmark_output.appendPlainText(f"Количество значений: {result.points}")
        self.benchmark_output.appendPlainText(
            f"Итераций на значение: {result.iterations}"
        )
        self.benchmark_output.appendPlainText(f"Процессов: {result.workers}")
        # self.benchmark_output.appendPlainText(f"Размер пакета: {result.chunksize}")
        self.benchmark_output.appendPlainText(
            f"Последовательно: {result.sequential_time:.3f} с"
        )
        self.benchmark_output.appendPlainText(
            f"Параллельно:     {result.parallel_time:.3f} с"
        )
        self.benchmark_output.appendPlainText(
            f"Ускорение:       {result.speedup:.2f}x"
        )
        self.benchmark_output.appendPlainText(
            f"Контрольная сумма: {result.checksum:.12g} (результаты совпадают)"
        )
        if result.speedup <= 1:
            self.benchmark_output.appendPlainText(
                "В этом запуске ускорения нет. Попробуйте увеличить points "
                "или iterations."
            )

    def _on_benchmark_failed(self, message: str) -> None:
        self.benchmark_output.clear()
        self.benchmark_output.appendPlainText(f"Ошибка: {message}")

    def _on_benchmark_finished(self) -> None:
        self.benchmark_button.setEnabled(True)
        self._benchmark_worker = None

    @staticmethod
    def _parse_float(text: str, name: str) -> float:
        try:
            return float(text.strip())
        except ValueError as error:
            raise ValueError(f"Поле «{name}» должно содержать число.") from error

    def _show_error(self, error: Exception) -> None:
        QMessageBox.warning(self, "Ошибка ввода", str(error))

    def show_combinations(self, _checked: bool = False) -> None:
        self.combinations_output.clear()

        try:
            generator = generate_three_digit_numbers()

            # Значения выводятся по одному, без промежуточного списка.
            for _ in range(50):
                try:
                    value = next(generator)
                except StopIteration:
                    break

                self.combinations_output.appendPlainText(str(value))

        except (TypeError, ValueError) as error:
            self._show_error(error)

    def show_function_values(self, _checked: bool = False) -> None:
        self.function_output.clear()

        try:
            a = self._parse_float(self.a_input.text(), "a")
            b = self._parse_float(self.b_input.text(), "b")

            generator = generate_function_values(
                a,
                b,
                lambda x: -1.5 * x + 2,
            )

            # Генератор читается последовательно, значения не собираются в коллекцию.
            for _ in range(20):
                try:
                    value = next(generator)
                except StopIteration:
                    break

                self.function_output.appendPlainText(f"{value:.10g}")

        except (TypeError, ValueError) as error:
            self._show_error(error)

    def show_sorted_values(self, _checked: bool = False) -> None:
        self.sort_output.clear()

        try:
            source = json.loads(self.dictionary_input.toPlainText())
            result = get_sort(source)
            self.sort_output.setPlainText(repr(result))

        except (TypeError, ValueError) as error:
            self._show_error(error)
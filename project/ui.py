import json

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

from logic import generate_function_values, generate_three_digit_numbers, get_sort


SAMPLE_DICTIONARY = {
    "cat": "кот",
    "horse": "лошадь",
    "tree": "дерево",
    "dog": "собака",
    "book": "книга",
}


class MainWindow(QMainWindow):
    def __init__(self) -> None:
        super().__init__()

        self.setWindowTitle("Генераторы и встроенные функции Python")
        self.resize(800, 600)

        self.tabs = QTabWidget()
        self.tabs.addTab(self._create_task1_tab(), "Комбинации цифр")
        self.tabs.addTab(self._create_task2_tab(), "Значения функции")
        self.tabs.addTab(self._create_task3_tab(), "Сортировка словаря")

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
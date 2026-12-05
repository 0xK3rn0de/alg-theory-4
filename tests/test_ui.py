import os

# Позволяет запускать UI-тесты в окружении без графического дисплея.
os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

import pytest
from PySide6.QtWidgets import QApplication

from ui import MainWindow


@pytest.fixture(scope="session")
def qapp():
    app = QApplication.instance()
    if app is None:
        app = QApplication([])
    yield app


@pytest.fixture
def main_window(qapp):
    window = MainWindow()
    window.show()
    qapp.processEvents()

    yield window

    window.close()
    qapp.processEvents()


def test_window_has_four_tabs(main_window) -> None:
    assert main_window.tabs.count() == 4


def test_benchmark_tab_exists(main_window) -> None:
    titles = [main_window.tabs.tabText(i) for i in range(main_window.tabs.count())]
    assert titles == [
        "Комбинации цифр",
        "Значения функции",
        "Сортировка словаря",
        "Бенчмарк",
    ]


def test_combinations_tab_displays_first_50_values(main_window) -> None:
    main_window.combinations_button.click()

    lines = main_window.combinations_output.toPlainText().splitlines()

    assert len(lines) == 50
    assert lines == [str(value) for value in range(50)]


def test_function_tab_displays_first_20_values(main_window) -> None:
    main_window.function_button.click()

    lines = main_window.function_output.toPlainText().splitlines()

    assert len(lines) == 20
    assert lines[:4] == ["32", "31.985", "31.97", "31.955"]


def test_sort_tab_displays_sorted_values(main_window) -> None:
    main_window.sort_button.click()

    assert main_window.sort_output.toPlainText() == (
        "['дерево', 'лошадь', 'собака', 'кот', 'книга']"
    )
import sys
import os
import traceback
import logging

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from PyQt5.QtWidgets import QApplication, QMessageBox
from PyQt5.QtCore import Qt, QTimer
from PyQt5.QtGui import QFont
from qfluentwidgets import FluentTranslator

from app.config import Config
from app.database import Database
from app.ui.main_window import MainWindow


def _get_base_dir():
    if getattr(sys, "frozen", False):
        return os.path.dirname(sys.executable)
    return os.path.dirname(os.path.abspath(__file__))


def setup_logging():
    log_dir = os.path.join(_get_base_dir(), "data")
    os.makedirs(log_dir, exist_ok=True)
    log_file = os.path.join(log_dir, "app.log")

    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
        handlers=[
            logging.FileHandler(log_file, encoding="utf-8"),
            logging.StreamHandler(),
        ],
    )


def setup_exception_handler():
    original_hook = sys.excepthook

    def global_exception_handler(exc_type, exc_value, exc_tb):
        error_msg = "".join(traceback.format_exception(exc_type, exc_value, exc_tb))
        logging.critical(f"Unhandled exception:\n{error_msg}")

        if QApplication.instance():
            QMessageBox.critical(
                None,
                "系统错误",
                f"发生未预期的错误:\n\n{exc_value}\n\n详细信息已记录到日志文件。\n请重启应用或联系维护人员。",
            )
        else:
            original_hook(exc_type, exc_value, exc_tb)

    sys.excepthook = global_exception_handler


def _setup_global_font(app):
    font_families = [
        "Microsoft YaHei",
        "Segoe UI",
        "PingFang SC",
        "Noto Sans CJK SC",
        "sans-serif",
    ]
    family = next((f for f in font_families if _font_available(f)), "sans-serif")

    default_font = QFont(family, 10)
    default_font.setStyleStrategy(QFont.PreferAntialias)
    app.setFont(default_font)

    mono_family = next(
        (f for f in ["Cascadia Code", "Consolas", "Courier New", "monospace"] if _font_available(f)),
        "monospace",
    )

    stylesheet = f"""
    * {{
        font-family: "{family}", "Microsoft YaHei", "Segoe UI", "PingFang SC", sans-serif;
    }}
    QLabel {{
        font-size: 13px;
    }}
    QTableWidget, TableWidget {{
        font-size: 13px;
    }}
    QHeaderView::section {{
        font-size: 13px;
        font-weight: bold;
    }}
    QComboBox, ComboBox {{
        font-size: 13px;
    }}
    QLineEdit, LineEdit, QTextEdit, TextEdit {{
        font-size: 13px;
    }}
    QPushButton, PushButton, PrimaryPushButton {{
        font-size: 13px;
    }}
    QCheckBox {{
        font-size: 13px;
    }}
    QSpinBox {{
        font-size: 13px;
        padding: 2px 4px;
    }}
    QTableWidget QTableCornerButton::section {{
        font-weight: bold;
    }}
    """
    app.setStyleSheet(app.styleSheet() + stylesheet)

    logging.info(f"Global font set to: {family}, mono: {mono_family}")


def _font_available(family):
    from PyQt5.QtGui import QFontDatabase
    return family in QFontDatabase().families()


def main():
    setup_logging()
    setup_exception_handler()

    try:
        QApplication.setAttribute(Qt.AA_EnableHighDpiScaling)
        QApplication.setAttribute(Qt.AA_UseHighDpiPixmaps)
        QApplication.setHighDpiScaleFactorRoundingPolicy(
            Qt.HighDpiScaleFactorRoundingPolicy.PassThrough
        )

        app = QApplication(sys.argv)

        _setup_global_font(app)

        translator = FluentTranslator()
        app.installTranslator(translator)

        Config.init()

        db = Database.get_instance()
        db.init_tables()

        window = MainWindow()
        window.show()

        logging.info("Application started successfully")
        sys.exit(app.exec_())
    except Exception as e:
        logging.critical(f"Failed to initialize application: {e}", exc_info=True)
        QMessageBox.critical(None, "启动失败", f"程序初始化失败:\n\n{e}")
        sys.exit(1)


if __name__ == "__main__":
    main()

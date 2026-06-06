from PyQt5.QtCore import Qt, QSize
from PyQt5.QtGui import QIcon
from PyQt5.QtWidgets import QWidget, QLabel, QVBoxLayout, QHBoxLayout, QStackedWidget

from qfluentwidgets import (
    FluentWindow, NavigationInterface, NavigationItemPosition,
    FluentIcon, Theme, setTheme, PushButton, InfoBar, InfoBarPosition
)
from app.config import Config
from app.signals import SignalBus
from app.database import Database
from app.ui.pages.violation_type_page import ViolationTypePage
from app.ui.pages.student_page import StudentPage
from app.ui.pages.deduction_page import DeductionPage
from app.ui.pages.query_page import QueryPage
from app.ui.pages.ranking_page import RankingPage
from app.ui.pages.statistics_page import StatisticsPage
from app.ui.pages.record_delete_page import RecordDeletePage
from app.ui.pages.data_export_page import DataExportPage
from app.ui.pages.settings_page import SettingsPage
from app.ui.pages.about_page import AboutPage


class PlaceholderPage(QWidget):
    def __init__(self, name, parent=None):
        super().__init__(parent)
        layout = QVBoxLayout(self)
        layout.setAlignment(Qt.AlignCenter)
        label = QLabel(name)
        label.setStyleSheet("font-size: 24px; color: #888888;")
        label.setAlignment(Qt.AlignCenter)
        layout.addWidget(label)

    def refresh_data(self):
        pass


class MainWindow(FluentWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("班级违规扣分管理系统")
        self.resize(1200, 800)
        self.setMinimumSize(1000, 650)

        self._pages = {}
        self._signal_bus = SignalBus.get_instance()

        self._setup_navigation()
        self._setup_theme_button()
        self._connect_signals()
        self._apply_theme()
        self._apply_topmost()

        try:
            self.stackedWidget.setDuration(80)
        except Exception:
            pass
        try:
            self.navigationInterface.setExpandAnimationEnabled(False)
        except Exception:
            pass

    def _setup_navigation(self):
        nav = self.navigationInterface
        nav.setExpandWidth(220)

        icons = {
            "deduction": FluentIcon.EDIT,
            "query": FluentIcon.SEARCH,
            "ranking": FluentIcon.ALBUM,
            "statistics": FluentIcon.PIE_SINGLE,
            "student": FluentIcon.PEOPLE,
            "violation": FluentIcon.FLAG,
            "delete": FluentIcon.DELETE,
            "export": FluentIcon.SAVE,
            "settings": FluentIcon.SETTING,
            "about": FluentIcon.INFO,
        }

        nav_items = [
            ("deduction", "扣分记录", NavigationItemPosition.TOP),
            ("query", "记录查询", NavigationItemPosition.TOP),
            ("ranking", "班级排名", NavigationItemPosition.TOP),
            ("statistics", "统计分析", NavigationItemPosition.TOP),
            ("student", "学生管理", NavigationItemPosition.BOTTOM),
            ("violation", "违规类型", NavigationItemPosition.BOTTOM),
            ("delete", "记录删除", NavigationItemPosition.BOTTOM),
            ("export", "数据导出", NavigationItemPosition.BOTTOM),
            ("settings", "系统设置", NavigationItemPosition.BOTTOM),
            ("about", "关于", NavigationItemPosition.BOTTOM),
        ]

        for key, text, pos in nav_items:
            if key == "violation":
                page = ViolationTypePage(self)
            elif key == "student":
                page = StudentPage(self)
            elif key == "deduction":
                page = DeductionPage(self)
            elif key == "query":
                page = QueryPage(self)
            elif key == "ranking":
                page = RankingPage(self)
            elif key == "statistics":
                page = StatisticsPage(self)
            elif key == "delete":
                page = RecordDeletePage(self)
            elif key == "export":
                page = DataExportPage(self)
            elif key == "settings":
                page = SettingsPage(self)
            elif key == "about":
                page = AboutPage(self)
            else:
                page = PlaceholderPage(text, self)
            page.setObjectName(key)
            self._pages[key] = page
            self.addSubInterface(page, icons[key], text, pos)

        self.stackedWidget.currentChanged.connect(self._on_page_changed)

    def _setup_theme_button(self):
        self._theme_btn = PushButton(FluentIcon.CONSTRACT, "")
        self._theme_btn.setFixedSize(40, 40)
        self._theme_btn.isSelectable = False
        self._theme_btn.setSelected = lambda s: None
        self._theme_btn.clicked.connect(self._toggle_theme)
        self.navigationInterface.addWidget(
            "themeToggle",
            self._theme_btn,
            self._update_theme_button,
            NavigationItemPosition.BOTTOM,
        )

    def _update_theme_button(self):
        if Config.theme == "dark":
            self._theme_btn.setIcon(FluentIcon.BRIGHTNESS)
            self._theme_btn.setToolTip("切换到明亮主题")
        else:
            self._theme_btn.setIcon(FluentIcon.CONSTRACT)
            self._theme_btn.setToolTip("切换到深色主题")

    def _toggle_theme(self):
        Config.theme = "dark" if Config.theme == "light" else "light"
        Config.save()
        self._apply_theme()

    def _apply_theme(self):
        if Config.theme == "dark":
            setTheme(Theme.DARK)
        else:
            setTheme(Theme.LIGHT)
        self._update_theme_button()

    def _apply_topmost(self):
        if Config.enable_topmost:
            self.setWindowFlags(self.windowFlags() | Qt.WindowStaysOnTopHint)
        else:
            self.setWindowFlags(self.windowFlags() & ~Qt.WindowStaysOnTopHint)
        self.show()

    def _connect_signals(self):
        self._signal_bus.navigate_to_query.connect(self._on_navigate_to_query)

    def _on_navigate_to_query(self, student_name):
        self.switchTo(self._pages.get("query"))
        page = self._pages.get("query")
        if page and hasattr(page, "on_navigate_to_student"):
            page.on_navigate_to_student(student_name)

    def _on_page_changed(self, index):
        widget = self.stackedWidget.widget(index)
        if widget and hasattr(widget, "refresh_data"):
            widget.refresh_data()

    def register_page(self, key, page):
        self._pages[key] = page

    def show_notification(self, title, content, success=True):
        if success:
            InfoBar.success(
                title=title,
                content=content,
                orient=Qt.Horizontal,
                isClosable=True,
                position=InfoBarPosition.TOP,
                duration=3000,
                parent=self,
            )
        else:
            InfoBar.error(
                title=title,
                content=content,
                orient=Qt.Horizontal,
                isClosable=True,
                position=InfoBarPosition.TOP,
                duration=3000,
                parent=self,
            )

from PyQt5.QtCore import Qt
from PyQt5.QtWidgets import QVBoxLayout, QHBoxLayout, QLabel, QWidget
from qfluentwidgets import SwitchButton, CardWidget, setTheme, Theme

from app.config import Config


class SettingsPage(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self._setup_ui()
        self.refresh_data()

    def refresh_data(self):
        self._validation_switch.setChecked(Config.enable_validation)
        self._topmost_switch.setChecked(Config.enable_topmost)

    def _setup_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(20, 20, 20, 20)
        layout.setSpacing(16)

        layout.addWidget(QLabel("系统设置"))

        card1 = CardWidget(self)
        c1_layout = QHBoxLayout(card1)
        c1_layout.addWidget(QLabel("录入验证"))
        c1_layout.addStretch()
        self._validation_switch = SwitchButton()
        self._validation_switch.checkedChanged.connect(self._on_validation_changed)
        c1_layout.addWidget(self._validation_switch)
        layout.addWidget(card1)

        card2 = CardWidget(self)
        c2_layout = QHBoxLayout(card2)
        c2_layout.addWidget(QLabel("窗口置顶"))
        c2_layout.addStretch()
        self._topmost_switch = SwitchButton()
        self._topmost_switch.checkedChanged.connect(self._on_topmost_changed)
        c2_layout.addWidget(self._topmost_switch)
        layout.addWidget(card2)

        layout.addStretch()

    def _on_validation_changed(self, checked):
        Config.enable_validation = checked
        Config.save()

    def _on_topmost_changed(self, checked):
        Config.enable_topmost = checked
        Config.save()
        if self.window():
            if checked:
                self.window().setWindowFlags(self.window().windowFlags() | Qt.WindowStaysOnTopHint)
            else:
                self.window().setWindowFlags(self.window().windowFlags() & ~Qt.WindowStaysOnTopHint)
            self.window().show()

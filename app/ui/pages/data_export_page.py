import os
import tempfile
from datetime import date

from PyQt5.QtCore import Qt
from PyQt5.QtWidgets import (
    QVBoxLayout, QHBoxLayout, QLabel, QWidget, QFileDialog
)
from qfluentwidgets import (
    PrimaryPushButton, PushButton, CardWidget, MessageBox, InfoBar, InfoBarPosition
)

from app.database import Database
from app.models import StudentDAO, ViolationTypeDAO, RecordDAO, NoteDAO, NoteCategoryDAO
from app.signals import SignalBus


class DataExportPage(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self._signal_bus = SignalBus.get_instance()
        self._setup_ui()
        self.refresh_data()

    def refresh_data(self):
        pass

    def _setup_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(20, 20, 20, 20)
        layout.setSpacing(16)

        layout.addWidget(QLabel("数据导出与导入"))

        export_card = CardWidget(self)
        export_layout = QVBoxLayout(export_card)
        export_layout.addWidget(QLabel("数据备份"))
        export_btn = PrimaryPushButton("导出为压缩包")
        export_btn.clicked.connect(self._export_zip)
        export_layout.addWidget(export_btn)
        layout.addWidget(export_card)

        import_card = CardWidget(self)
        import_layout = QVBoxLayout(import_card)
        import_layout.addWidget(QLabel("数据恢复"))
        import_btn = PushButton("从压缩包导入")
        import_btn.clicked.connect(self._import_zip)
        import_layout.addWidget(import_btn)
        layout.addWidget(import_card)

        danger_card = CardWidget(self)
        danger_layout = QVBoxLayout(danger_card)
        danger_layout.addWidget(QLabel("⚠ 危险操作"))
        danger_layout.addWidget(QLabel("删除所有数据后不可恢复，请先备份！"))
        clear_btn = PushButton("删除所有数据")
        clear_btn.setStyleSheet("PushButton { color: #e74856; }")
        clear_btn.clicked.connect(self._clear_all)
        danger_layout.addWidget(clear_btn)
        layout.addWidget(danger_card)

        layout.addStretch()

    def _show_msg(self, title, content, success=True):
        if self.window() and hasattr(self.window(), "show_notification"):
            self.window().show_notification(title, content, success)
        else:
            if success:
                InfoBar.success(title=title, content=content, orient=Qt.Horizontal,
                                isClosable=True, position=InfoBarPosition.TOP, duration=3000, parent=self)
            else:
                InfoBar.error(title=title, content=content, orient=Qt.Horizontal,
                              isClosable=True, position=InfoBarPosition.TOP, duration=3000, parent=self)

    def _export_zip(self):
        filepath, _ = QFileDialog.getSaveFileName(self, "导出数据", f"班级数据备份_{date.today().strftime('%Y%m%d')}.zip", "ZIP文件 (*.zip)")
        if not filepath:
            return
        try:
            from app.utils.zip_handler import ZipHandler
            ZipHandler.export_to_zip(Database.get_instance(), filepath)
            self._show_msg("成功", "数据已导出到压缩包")
        except Exception as e:
            self._show_msg("导出失败", str(e), success=False)

    def _import_zip(self):
        filepath, _ = QFileDialog.getOpenFileName(self, "导入数据", "", "ZIP文件 (*.zip)")
        if not filepath:
            return

        w = MessageBox("确认导入", "导入数据将覆盖当前系统中的相同ID数据，\n确定要继续吗？", self)
        if not w.exec():
            return

        try:
            from app.utils.zip_handler import ZipHandler
            stats = ZipHandler.import_from_zip(Database.get_instance(), filepath)
            msg = ", ".join(f"{k}: {v}条" for k, v in stats.items())
            self._show_msg("导入成功", msg)
            self._signal_bus.data_changed.emit()
        except Exception as e:
            self._show_msg("导入失败", str(e), success=False)

    def _clear_all(self):
        w = MessageBox("⚠ 危险操作", "确定要删除系统中所有数据吗？\n\n"
                       "包括：学生、违规类型、备注、扣分记录\n\n"
                       "此操作不可恢复，建议先备份！", self)
        if not w.exec():
            return

        w2 = MessageBox("再次确认", "请再次确认：\n删除所有数据后将无法恢复，确定要继续吗？", self)
        if not w2.exec():
            return

        db = Database.get_instance()
        tables = ["records", "notes", "note_categories", "violation_types", "students"]
        for table in tables:
            db.connection.execute(f"DELETE FROM {table}")
        db.connection.commit()

        self._signal_bus.data_changed.emit()
        self._show_msg("成功", "所有数据已清空")

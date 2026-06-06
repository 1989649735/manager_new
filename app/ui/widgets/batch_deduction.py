from PyQt5.QtCore import Qt, QDate
from PyQt5.QtWidgets import (
    QVBoxLayout, QHBoxLayout, QLabel, QListWidget, QListWidgetItem,
    QAbstractItemView, QDialog
)
from qfluentwidgets import (
    PushButton, PrimaryPushButton, ComboBox, CalendarPicker, TextEdit,
    MessageBox, InfoBar, InfoBarPosition
)

from app.models import StudentDAO, ViolationTypeDAO, RecordDAO
from app.config import Config
from app.ui.widgets.note_selector import NoteSelector


class BatchDeductionDialog(QDialog):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("批量扣分")
        self.resize(560, 520)
        self.setMinimumSize(480, 420)
        self.setModal(True)
        self._students = []
        self._violation_types = []
        self._setup_ui()
        self._load_data()

    def _setup_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(20, 16, 20, 20)
        layout.setSpacing(12)

        layout.addWidget(self._label("选择违规类型:"))
        self._violation_combo = ComboBox()
        layout.addWidget(self._violation_combo)

        layout.addWidget(self._label("选择学生:"))

        self._student_list = QListWidget()
        self._student_list.setSelectionMode(QAbstractItemView.MultiSelection)
        self._student_list.setAlternatingRowColors(True)
        self._student_list.setStyleSheet(
            "QListWidget { border: 1px solid #e0e0e0; border-radius: 6px; padding: 4px; }"
        )

        select_layout = QHBoxLayout()
        select_layout.setSpacing(8)
        self._select_all_btn = PushButton("全选")
        self._select_all_btn.clicked.connect(lambda: self._student_list.selectAll())
        deselect_btn = PushButton("取消全选")
        deselect_btn.clicked.connect(lambda: self._student_list.clearSelection())
        select_layout.addWidget(self._select_all_btn)
        select_layout.addWidget(deselect_btn)
        select_layout.addStretch()
        layout.addLayout(select_layout)
        layout.addWidget(self._student_list)

        # date row
        date_layout = QHBoxLayout()
        date_layout.addWidget(self._label("记录日期:"))
        self._date_picker = CalendarPicker()
        self._date_picker.setDate(QDate.currentDate())
        date_layout.addWidget(self._date_picker)
        date_layout.addStretch()
        layout.addLayout(date_layout)

        # note row
        note_layout = QHBoxLayout()
        note_layout.addWidget(self._label("统一备注:"))
        self._note_edit = TextEdit()
        self._note_edit.setPlaceholderText("请输入违规备注（必填）")
        self._note_edit.setMaximumHeight(60)
        self._note_edit.setFixedHeight(60)
        note_layout.addWidget(self._note_edit, 1)
        select_note_btn = PushButton("选择备注")
        select_note_btn.clicked.connect(self._open_note_selector)
        note_layout.addWidget(select_note_btn)
        layout.addLayout(note_layout)

        # buttons
        btn_layout = QHBoxLayout()
        btn_layout.addStretch()
        cancel_btn = PushButton("取消")
        cancel_btn.clicked.connect(self.reject)
        confirm_btn = PrimaryPushButton("确认添加")
        confirm_btn.clicked.connect(self._on_confirm)
        btn_layout.addWidget(cancel_btn)
        btn_layout.addWidget(confirm_btn)
        layout.addLayout(btn_layout)

    def _label(self, text):
        lbl = QLabel(text)
        lbl.setStyleSheet("font-size: 13px; color: #666666; padding: 2px 0;")
        return lbl

    def _load_data(self):
        try:
            self._violation_combo.clear()
            self._violation_types = ViolationTypeDAO.get_all()
            self._violation_combo.addItem("请选择违规类型", None)
            for vt in self._violation_types:
                self._violation_combo.addItem(
                    f"{vt['name']} (-{vt['points']}分)", userData=vt["id"]
                )

            self._student_list.clear()
            self._students = StudentDAO.get_all()
            for s in self._students:
                item = QListWidgetItem(s["name"])
                item.setData(Qt.UserRole, s["id"])
                self._student_list.addItem(item)
        except Exception as e:
            InfoBar.error(
                title="错误", content=f"加载数据失败: {e}",
                orient=Qt.Horizontal, isClosable=True,
                position=InfoBarPosition.TOP, duration=3000, parent=self
            )

    def _open_note_selector(self):
        idx = self._violation_combo.currentIndex()
        if idx <= 0:
            InfoBar.warning(
                title="提示", content="请先选择违规类型",
                orient=Qt.Horizontal, isClosable=True,
                position=InfoBarPosition.TOP, duration=2000, parent=self
            )
            return
        vt = self._violation_types[idx - 1]
        dialog = NoteSelector(vt["id"], self)
        if dialog.exec():
            notes = dialog.get_selected_notes()
            existing = self._note_edit.toPlainText().strip()
            if existing:
                self._note_edit.setPlainText(f"{existing}、{notes}")
            else:
                self._note_edit.setPlainText(notes)

    def _on_confirm(self):
        violation_idx = self._violation_combo.currentIndex()
        selected_items = self._student_list.selectedItems()

        if violation_idx <= 0:
            InfoBar.warning(
                title="提示", content="请选择违规类型",
                orient=Qt.Horizontal, isClosable=True,
                position=InfoBarPosition.TOP, duration=2000, parent=self
            )
            return
        if not selected_items:
            InfoBar.warning(
                title="提示", content="请选择至少一名学生",
                orient=Qt.Horizontal, isClosable=True,
                position=InfoBarPosition.TOP, duration=2000, parent=self
            )
            return

        note = self._note_edit.toPlainText().strip()
        if not note:
            InfoBar.warning(
                title="提示", content="请输入备注",
                orient=Qt.Horizontal, isClosable=True,
                position=InfoBarPosition.TOP, duration=2000, parent=self
            )
            return

        vt = self._violation_types[violation_idx - 1]
        record_date = self._date_picker.getDate()
        record_date_str = record_date.toString("yyyy-MM-dd")

        if record_date > QDate.currentDate():
            w = MessageBox(
                "日期警告",
                f"选择的日期 {record_date_str} 晚于今天，确定要继续吗？",
                self
            )
            if not w.exec():
                return

        if Config.enable_validation:
            student_names = [it.text() for it in selected_items]
            from app.ui.widgets.validation_dialog import ValidationDialog
            dialog = ValidationDialog(
                f"{len(student_names)}名学生",
                vt["name"], vt["points"], len(student_names),
                record_date_str, note, self
            )
            if not dialog.exec():
                return

        try:
            records = [
                (it.data(Qt.UserRole), vt["id"], vt["points"], note, record_date_str)
                for it in selected_items
            ]
            count = RecordDAO.batch_add(records)

            if self.window() and hasattr(self.window(), "show_notification"):
                self.window().show_notification(
                    "成功",
                    f"已为 {len(selected_items)} 名学生添加 {count} 条扣分记录"
                )
            self.accept()
        except Exception as e:
            InfoBar.error(
                title="错误", content=f"批量添加记录失败: {e}",
                orient=Qt.Horizontal, isClosable=True,
                position=InfoBarPosition.TOP, duration=3000, parent=self
            )

from PyQt5.QtCore import Qt, QDate
from PyQt5.QtWidgets import (
    QVBoxLayout, QHBoxLayout, QLabel, QHeaderView, QWidget,
    QTableWidgetItem, QAbstractItemView, QSpinBox, QGridLayout
)
from qfluentwidgets import (
    TableWidget, PushButton, PrimaryPushButton, ComboBox, TextEdit,
    CalendarPicker, MessageBox, InfoBar, InfoBarPosition, CardWidget
)

from app.models import StudentDAO, ViolationTypeDAO, RecordDAO, RecordGroupDAO
from app.signals import SignalBus
from app.config import Config
from app.ui.widgets.note_selector import NoteSelector


class DeductionPage(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self._signal_bus = SignalBus.get_instance()
        self._students = []
        self._violation_types = []
        self._setup_ui()
        self.refresh_data()

    def refresh_data(self):
        self._load_students()
        self._load_violation_types()
        self._load_record_table()

    def _setup_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(20, 20, 20, 20)
        layout.setSpacing(16)

        title = QLabel("扣分记录")
        title.setStyleSheet("font-size: 22px; font-weight: bold;")
        layout.addWidget(title)

        form_card = CardWidget(self)
        form_layout = QVBoxLayout(form_card)
        form_layout.setSpacing(12)

        # ── 统一表单网格：4 列强制对齐 ──
        grid = QGridLayout()
        grid.setVerticalSpacing(8)
        grid.setHorizontalSpacing(10)
        grid.setColumnMinimumWidth(1, 160)
        grid.setColumnMinimumWidth(3, 160)

        # Row 0: 选择学生: + ComboBox | 违规类型: + ComboBox
        grid.addWidget(QLabel("选择学生:"), 0, 0)
        self._student_combo = ComboBox()
        self._student_combo.setMinimumHeight(32)
        grid.addWidget(self._student_combo, 0, 1)

        grid.addWidget(QLabel("违规类型:"), 0, 2)
        self._violation_combo = ComboBox()
        self._violation_combo.setMinimumHeight(32)
        self._violation_combo.currentIndexChanged.connect(self._on_violation_changed)
        grid.addWidget(self._violation_combo, 0, 3)

        # Row 1: 次数: + SpinBox | 扣分值: + value label
        grid.addWidget(QLabel("次数:"), 1, 0)
        self._count_spin = QSpinBox()
        self._count_spin.setRange(1, 100)
        self._count_spin.setValue(1)
        self._count_spin.setFixedWidth(80)
        self._count_spin.setMinimumHeight(32)
        grid.addWidget(self._count_spin, 1, 1)

        grid.addWidget(QLabel("扣分值:"), 1, 2)
        self._points_label = QLabel("—")
        self._points_label.setStyleSheet(
            "font-size: 15px; font-weight: bold; color: #c49090;"
        )
        self._points_label.setAlignment(Qt.AlignVCenter)
        grid.addWidget(self._points_label, 1, 3)

        # Row 2: 记录日期: + CalendarPicker (span 3 cols)
        grid.addWidget(QLabel("记录日期:"), 2, 0)
        self._date_picker = CalendarPicker()
        self._date_picker.setDate(QDate.currentDate())
        self._date_picker.setMinimumHeight(32)
        grid.addWidget(self._date_picker, 2, 1, 1, 3)

        # Row 3: 备注: + TextEdit + [选择备注]
        grid.addWidget(QLabel("备注:"), 3, 0, Qt.AlignTop)
        note_wrapper = QWidget()
        note_layout = QHBoxLayout(note_wrapper)
        note_layout.setContentsMargins(0, 0, 0, 0)
        note_layout.setSpacing(8)
        self._note_edit = TextEdit()
        self._note_edit.setPlaceholderText("请输入违规备注（必填）")
        self._note_edit.setFixedHeight(72)
        note_layout.addWidget(self._note_edit)
        select_note_btn = PushButton("选择备注")
        select_note_btn.clicked.connect(self._open_note_selector)
        note_layout.addWidget(select_note_btn)
        note_layout.addStretch()
        grid.addWidget(note_wrapper, 3, 1, 1, 3)

        form_layout.addLayout(grid)

        submit_row = QHBoxLayout()
        submit_row.addStretch()
        batch_btn = PushButton("批量扣分")
        batch_btn.clicked.connect(self._open_batch_deduction)
        submit_row.addWidget(batch_btn)
        add_btn = PrimaryPushButton("添加扣分")
        add_btn.clicked.connect(self._add_deduction)
        submit_row.addWidget(add_btn)
        form_layout.addLayout(submit_row)

        layout.addWidget(form_card)

        table_card = CardWidget(self)
        table_layout = QVBoxLayout(table_card)
        table_layout.addWidget(QLabel("扣分记录列表"))
        self._record_table = TableWidget(self)
        self._record_table.setBorderVisible(True)
        self._record_table.setBorderRadius(8)
        self._record_table.setWordWrap(False)
        self._record_table.setColumnCount(6)
        self._record_table.setHorizontalHeaderLabels(["ID", "学生", "违规类型", "扣分值", "备注", "关联"])
        self._record_table.horizontalHeader().setSectionResizeMode(0, QHeaderView.Fixed)
        self._record_table.setColumnWidth(0, 60)
        self._record_table.horizontalHeader().setSectionResizeMode(1, QHeaderView.Fixed)
        self._record_table.setColumnWidth(1, 100)
        self._record_table.horizontalHeader().setSectionResizeMode(2, QHeaderView.Stretch)
        self._record_table.horizontalHeader().setSectionResizeMode(3, QHeaderView.Fixed)
        self._record_table.setColumnWidth(3, 80)
        self._record_table.horizontalHeader().setSectionResizeMode(4, QHeaderView.Stretch)
        self._record_table.horizontalHeader().setSectionResizeMode(5, QHeaderView.Fixed)
        self._record_table.setColumnWidth(5, 60)
        self._record_table.doubleClicked.connect(self._on_record_double_click)

        table_layout.addWidget(self._record_table)
        layout.addWidget(table_card)

    def _load_students(self):
        self._student_combo.clear()
        self._students = StudentDAO.get_all()
        self._student_combo.addItem("请选择学生", None)
        for s in self._students:
            self._student_combo.addItem(s["name"], userData=s["id"])

    def _load_violation_types(self):
        self._violation_combo.clear()
        self._violation_types = ViolationTypeDAO.get_all()
        self._violation_combo.addItem("请选择违规类型", None)
        for vt in self._violation_types:
            self._violation_combo.addItem(f"{vt['name']} (-{vt['points']}分)", userData=vt["id"])

    def _on_violation_changed(self, index):
        if index <= 0 or index > len(self._violation_types):
            self._points_label.setText("—")
            return
        vt = self._violation_types[index - 1]
        self._points_label.setText(f"-{vt['points']}")

    def _load_record_table(self):
        self._record_table.setRowCount(0)
        records = RecordDAO.get_all()
        for row_idx, rec in enumerate(records):
            self._record_table.insertRow(row_idx)
            self._record_table.setItem(row_idx, 0, self._make_item(str(rec["id"])))
            self._record_table.setItem(row_idx, 1, self._make_item(rec["student_name"]))
            self._record_table.setItem(row_idx, 2, self._make_item(rec["violation_name"]))
            self._record_table.setItem(row_idx, 3, self._make_item(str(rec["points"])))
            self._record_table.setItem(row_idx, 4, self._make_item(rec.get("note", "")))
            if rec.get("group_id"):
                group_item = self._make_item("🔗")
                group_item.setToolTip("关联记录")
                self._record_table.setItem(row_idx, 5, group_item)
            else:
                self._record_table.setItem(row_idx, 5, self._make_item(""))

    def _make_item(self, text):
        item = QTableWidgetItem(str(text))
        item.setTextAlignment(Qt.AlignCenter)
        return item

    def _add_deduction(self):
        student_idx = self._student_combo.currentIndex()
        violation_idx = self._violation_combo.currentIndex()

        if student_idx <= 0:
            InfoBar.warning(title="提示", content="请选择学生", orient=Qt.Horizontal,
                            isClosable=True, position=InfoBarPosition.TOP, duration=2000, parent=self.window())
            return
        if violation_idx <= 0:
            InfoBar.warning(title="提示", content="请选择违规类型", orient=Qt.Horizontal,
                            isClosable=True, position=InfoBarPosition.TOP, duration=2000, parent=self.window())
            return

        note = self._note_edit.toPlainText().strip()
        if not note:
            InfoBar.warning(title="提示", content="请输入备注", orient=Qt.Horizontal,
                            isClosable=True, position=InfoBarPosition.TOP, duration=2000, parent=self.window())
            return

        student_id = self._students[student_idx - 1]["id"]
        student_name = self._students[student_idx - 1]["name"]
        vt = self._violation_types[violation_idx - 1]
        points = vt["points"]
        count = self._count_spin.value()
        record_date = self._date_picker.getDate()
        record_date_str = record_date.toString("yyyy-MM-dd")

        if record_date > QDate.currentDate():
            w = MessageBox("日期警告", f"选择的日期 {record_date_str} 晚于今天，确定要继续吗？", self)
            if not w.exec():
                return

        if Config.enable_validation:
            from app.ui.widgets.validation_dialog import ValidationDialog
            dialog = ValidationDialog(
                student_name, vt["name"], points, count, record_date_str, note, self
            )
            if not dialog.exec():
                return

        total_count = count
        if count == 1:
            RecordDAO.add(student_id, vt["id"], points, note, record_date_str)
        else:
            total_points = points * count
            group_id = RecordGroupDAO.create(
                student_id, student_name, vt["id"], vt["name"],
                total_points, note, record_date_str
            )
            records = [(student_id, vt["id"], points, note, record_date_str) for _ in range(count)]
            RecordDAO.batch_add(records, group_id=group_id)

        self._note_edit.clear()
        self._load_record_table()
        self._signal_bus.data_changed.emit()
        if self.window() and hasattr(self.window(), "show_notification"):
            self.window().show_notification("成功", f"已为 {student_name} 添加 {total_count} 条扣分记录")

    def _open_note_selector(self):
        violation_idx = self._violation_combo.currentIndex()
        if violation_idx <= 0:
            InfoBar.warning(title="提示", content="请先选择违规类型", orient=Qt.Horizontal,
                            isClosable=True, position=InfoBarPosition.TOP, duration=2000, parent=self.window())
            return
        vt = self._violation_types[violation_idx - 1]
        dialog = NoteSelector(vt["id"], self)
        if dialog.exec():
            notes = dialog.get_selected_notes()
            existing = self._note_edit.toPlainText().strip()
            if existing:
                self._note_edit.setPlainText(f"{existing}、{notes}")
            else:
                self._note_edit.setPlainText(notes)

    def _open_batch_deduction(self):
        from app.ui.widgets.batch_deduction import BatchDeductionDialog
        dialog = BatchDeductionDialog(self)
        if dialog.exec():
            self._load_record_table()
            self._signal_bus.data_changed.emit()

    def _on_record_double_click(self, index):
        row = index.row()
        item = self._record_table.item(row, 1)
        if item:
            self._signal_bus.navigate_to_query.emit(item.text())

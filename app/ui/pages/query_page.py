from PyQt5.QtCore import Qt
from PyQt5.QtWidgets import (
    QVBoxLayout, QHBoxLayout, QLabel, QHeaderView, QWidget,
    QTableWidgetItem, QFileDialog, QAbstractItemView
)
from datetime import date
from qfluentwidgets import (
    TableWidget, PushButton, PrimaryPushButton, ComboBox,
    CalendarPicker, CardWidget, InfoBar, InfoBarPosition
)

from app.models import StudentDAO, ViolationTypeDAO, RecordDAO, RecordGroupDAO
from app.signals import SignalBus
from app.ui.utils_notifications import show_info_bar
from app.ui.widgets.record_detail_dialog import RecordDetailDialog
from app.ui.widgets.record_group_detail_dialog import RecordGroupSummaryDialog


class QueryPage(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self._signal_bus = SignalBus.get_instance()
        self._students = []
        self._violation_types = []
        self._results = []
        self._setup_ui()
        self._connect_signals()
        self.refresh_data()

    def refresh_data(self):
        self._load_students()
        self._load_violation_types()

    def _connect_signals(self):
        self._signal_bus.navigate_to_query.connect(self._on_navigate)

    def _on_navigate(self, student_name):
        for i in range(self._student_combo.count()):
            if self._student_combo.itemText(i) == student_name:
                self._student_combo.setCurrentIndex(i)
                break
        self._do_query()

    def on_navigate_to_student(self, student_name):
        self._on_navigate(student_name)

    def _setup_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(20, 20, 20, 20)
        layout.setSpacing(16)

        layout.addWidget(QLabel("记录查询"))

        filter_card = CardWidget(self)
        filter_layout = QVBoxLayout(filter_card)

        row1 = QHBoxLayout()
        row1.addWidget(QLabel("学生:"))
        self._student_combo = ComboBox()
        row1.addWidget(self._student_combo)

        row1.addWidget(QLabel("违规类型:"))
        self._violation_combo = ComboBox()
        self._violation_combo.currentIndexChanged.connect(self._on_violation_filter_changed)
        row1.addWidget(self._violation_combo)

        row1.addWidget(QLabel("备注:"))
        self._note_combo = ComboBox()
        self._note_combo.setMinimumWidth(120)
        row1.addWidget(self._note_combo)
        filter_layout.addLayout(row1)

        row2 = QHBoxLayout()
        row2.addWidget(QLabel("起始日期:"))
        self._start_date = CalendarPicker()
        row2.addWidget(self._start_date)

        row2.addWidget(QLabel("结束日期:"))
        self._end_date = CalendarPicker()
        row2.addWidget(self._end_date)

        query_btn = PrimaryPushButton("查询")
        query_btn.clicked.connect(self._do_query)
        row2.addWidget(query_btn)

        export_btn = PushButton("导出查询结果")
        export_btn.clicked.connect(self._export_results)
        row2.addWidget(export_btn)
        row2.addStretch()
        filter_layout.addLayout(row2)

        layout.addWidget(filter_card)

        table_card = CardWidget(self)
        table_layout = QVBoxLayout(table_card)
        self._table = TableWidget(self)
        self._table.setBorderVisible(True)
        self._table.setEditTriggers(QAbstractItemView.NoEditTriggers)
        self._table.setBorderRadius(8)
        self._table.setColumnCount(6)
        self._table.setHorizontalHeaderLabels(["类型", "时间", "学生", "违规类型", "扣分值", "备注"])
        self._table.horizontalHeader().setSectionResizeMode(0, QHeaderView.Fixed)
        self._table.setColumnWidth(0, 60)
        self._table.horizontalHeader().setSectionResizeMode(1, QHeaderView.Fixed)
        self._table.setColumnWidth(1, 110)
        self._table.horizontalHeader().setSectionResizeMode(2, QHeaderView.Fixed)
        self._table.setColumnWidth(2, 100)
        self._table.horizontalHeader().setSectionResizeMode(3, QHeaderView.Stretch)
        self._table.horizontalHeader().setSectionResizeMode(4, QHeaderView.Fixed)
        self._table.setColumnWidth(4, 80)
        self._table.horizontalHeader().setSectionResizeMode(5, QHeaderView.Stretch)
        self._table.doubleClicked.connect(self._on_double_click)
        table_layout.addWidget(self._table)

        layout.addWidget(table_card)

        self._results = []

    def _load_students(self):
        self._student_combo.clear()
        self._students = StudentDAO.get_all()
        self._student_combo.addItem("全部学生", None)
        for s in self._students:
            self._student_combo.addItem(s["name"], userData=s["id"])

    def _load_violation_types(self):
        self._violation_combo.blockSignals(True)
        self._violation_combo.clear()
        self._violation_types = ViolationTypeDAO.get_all()
        self._violation_combo.addItem("全部类型", None)
        for vt in self._violation_types:
            self._violation_combo.addItem(vt["name"], userData=vt["id"])
        self._violation_combo.blockSignals(False)
        self._on_violation_filter_changed(0)

    def _on_violation_filter_changed(self, index):
        self._note_combo.clear()
        self._note_combo.addItem("全部备注", None)
        if index > 0 and index <= len(self._violation_types):
            vt_id = self._violation_types[index - 1]["id"]
            from app.models import NoteDAO
            notes = NoteDAO.get_by_violation_type(vt_id)
            for n in notes:
                self._note_combo.addItem(n["content"], userData=n["content"])

    def _get_query_params(self):
        student_idx = self._student_combo.currentIndex()
        violation_idx = self._violation_combo.currentIndex()
        note_idx = self._note_combo.currentIndex()

        student_id = None
        if student_idx > 0:
            student_id = self._students[student_idx - 1]["id"]

        vt_id = None
        if violation_idx > 0:
            vt_id = self._violation_types[violation_idx - 1]["id"]

        start = None
        if self._start_date.getDate():
            start = self._start_date.getDate().toString("yyyy-MM-dd")
        end = None
        if self._end_date.getDate():
            end = self._end_date.getDate().toString("yyyy-MM-dd")

        note_kw = None
        if note_idx > 0:
            note_kw = self._note_combo.currentText()

        return student_id, vt_id, start, end, note_kw

    def _do_query(self):
        student_id, vt_id, start, end, note_kw = self._get_query_params()

        individual_records = RecordDAO.query(
            student_id=student_id, violation_type_id=vt_id,
            start_date=start, end_date=end, note_keyword=note_kw,
        )

        group_summaries = RecordGroupDAO.query_group_summaries(
            student_id=student_id, violation_type_id=vt_id,
            start_date=start, end_date=end, note_keyword=note_kw,
        )

        self._results = []
        for rec in individual_records:
            rec["_type"] = "record"
            self._results.append(rec)
        for grp in group_summaries:
            grp["_type"] = "group"
            self._results.append(grp)

        self._results.sort(key=lambda r: r.get("record_date", ""), reverse=True)

        self._show_results()

    def _show_results(self):
        self._table.setRowCount(0)
        self._table.clearSpans()

        if not self._results:
            self._table.setRowCount(1)
            self._table.setSpan(0, 0, 1, 6)
            empty_item = QTableWidgetItem("无记录")
            empty_item.setTextAlignment(Qt.AlignCenter)
            empty_item.setForeground(Qt.gray)
            font = empty_item.font()
            font.setPointSize(14)
            empty_item.setFont(font)
            empty_item.setFlags(Qt.NoItemFlags)
            self._table.setItem(0, 0, empty_item)
            return

        for row_idx, rec in enumerate(self._results):
            self._table.insertRow(row_idx)

            if rec["_type"] == "group":
                type_item = QTableWidgetItem("🔗关联")
                type_item.setTextAlignment(Qt.AlignCenter)
                type_item.setToolTip(f"关联 {rec.get('member_count', 0)} 条记录")
                self._table.setItem(row_idx, 0, type_item)

                self._table.setItem(row_idx, 1, self._make_item(str(rec.get("record_date", ""))))
                self._table.setItem(row_idx, 2, self._make_item(rec.get("student_name", "")))
                self._table.setItem(row_idx, 3, self._make_item(rec.get("violation_name", "")))

                points_item = QTableWidgetItem(f"-{rec.get('total_points', 0)}")
                points_item.setTextAlignment(Qt.AlignCenter)
                bold_font = points_item.font()
                bold_font.setBold(True)
                points_item.setFont(bold_font)
                points_item.setForeground(Qt.red)
                self._table.setItem(row_idx, 4, points_item)

                note_text = rec.get("note", "")
                self._table.setItem(row_idx, 5, self._make_item(note_text))
            else:
                type_item = QTableWidgetItem("单条")
                type_item.setTextAlignment(Qt.AlignCenter)
                self._table.setItem(row_idx, 0, type_item)

                self._table.setItem(row_idx, 1, self._make_item(str(rec.get("record_date", rec.get("created_at", "")))))
                self._table.setItem(row_idx, 2, self._make_item(rec["student_name"]))
                self._table.setItem(row_idx, 3, self._make_item(rec["violation_name"]))
                self._table.setItem(row_idx, 4, self._make_item(str(rec["points"])))
                self._table.setItem(row_idx, 5, self._make_item(rec.get("note", "")))

    def _make_item(self, text):
        item = QTableWidgetItem(str(text))
        item.setTextAlignment(Qt.AlignCenter)
        return item

    def _on_double_click(self, index):
        row = index.row()
        if row >= len(self._results):
            return

        rec = self._results[row]
        if rec["_type"] == "group":
            dialog = RecordGroupSummaryDialog(rec, self)
            dialog.exec()
        else:
            dialog = RecordDetailDialog(rec, self)
            dialog.exec()

    def _export_results(self):
        if not self._results:
            show_info_bar(self, "提示", "没有可导出的查询结果", success=False)
            return
        filepath, _ = QFileDialog.getSaveFileName(self, "导出查询结果", f"查询结果_{date.today().strftime('%Y%m%d')}.xlsx", "Excel (*.xlsx)")
        if not filepath:
            return
        from app.utils.excel_handler import ExcelHandler
        export_data = []
        for rec in self._results:
            row_data = {
                "record_date": rec.get("record_date", ""),
                "student_name": rec.get("student_name", ""),
                "violation_name": rec.get("violation_name", ""),
                "points": rec.get("total_points", rec.get("points", 0)),
                "note": rec.get("note", ""),
                "type": "关联" if rec["_type"] == "group" else "单条",
            }
            export_data.append(row_data)
        ExcelHandler.export_records(export_data, filepath)
        show_info_bar(self, "成功", "查询结果已导出", success=True)

from PyQt5.QtCore import Qt
from PyQt5.QtWidgets import (
    QVBoxLayout, QHBoxLayout, QLabel, QHeaderView, QWidget, QCheckBox, QTableWidgetItem
)
from qfluentwidgets import (
    TableWidget, PushButton, MessageBox, InfoBar, InfoBarPosition, CardWidget
)

from app.models import RecordDAO
from app.signals import SignalBus


class RecordDeletePage(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self._signal_bus = SignalBus.get_instance()
        self._setup_ui()
        self.refresh_data()

    def refresh_data(self):
        self._load_table()

    def _setup_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(20, 20, 20, 20)
        layout.setSpacing(16)

        layout.addWidget(QLabel("记录删除"))

        table_card = CardWidget(self)
        table_layout = QVBoxLayout(table_card)

        tb_header = QHBoxLayout()
        tb_header.addWidget(QLabel("扣分记录列表"))
        tb_header.addStretch()

        self._check_all_btn = PushButton("全选")
        self._check_all_btn.clicked.connect(self._toggle_select_all)
        self._select_all = False
        tb_header.addWidget(self._check_all_btn)

        self._delete_btn = PushButton("删除选中记录")
        self._delete_btn.clicked.connect(self._batch_delete)
        tb_header.addWidget(self._delete_btn)

        table_layout.addLayout(tb_header)

        self._table = TableWidget(self)
        self._table.setBorderVisible(True)
        self._table.setBorderRadius(8)
        self._table.setWordWrap(False)
        self._table.setColumnCount(6)
        self._table.setHorizontalHeaderLabels(["选择", "ID", "学生", "违规类型", "扣分值", "备注"])
        self._table.horizontalHeader().setSectionResizeMode(0, QHeaderView.Fixed)
        self._table.setColumnWidth(0, 60)
        self._table.horizontalHeader().setSectionResizeMode(1, QHeaderView.Fixed)
        self._table.setColumnWidth(1, 60)
        self._table.horizontalHeader().setSectionResizeMode(2, QHeaderView.Fixed)
        self._table.setColumnWidth(2, 100)
        self._table.horizontalHeader().setSectionResizeMode(3, QHeaderView.Stretch)
        self._table.horizontalHeader().setSectionResizeMode(4, QHeaderView.Fixed)
        self._table.setColumnWidth(4, 80)
        self._table.horizontalHeader().setSectionResizeMode(5, QHeaderView.Stretch)

        table_layout.addWidget(self._table)
        layout.addWidget(table_card)

    def _load_table(self):
        self._table.setRowCount(0)
        self._records = RecordDAO.get_all()
        for row_idx, rec in enumerate(self._records):
            self._table.insertRow(row_idx)
            check_widget = QWidget()
            check_layout = QHBoxLayout(check_widget)
            check_layout.setContentsMargins(0, 0, 0, 0)
            check_layout.setAlignment(Qt.AlignCenter)
            cb = QCheckBox()
            check_layout.addWidget(cb)
            self._table.setCellWidget(row_idx, 0, check_widget)
            self._table.setItem(row_idx, 1, self._make_item(str(rec["id"])))
            self._table.setItem(row_idx, 2, self._make_item(rec["student_name"]))
            self._table.setItem(row_idx, 3, self._make_item(rec["violation_name"]))
            self._table.setItem(row_idx, 4, self._make_item(str(rec["points"])))
            self._table.setItem(row_idx, 5, self._make_item(rec.get("note", "")))

    def _make_item(self, text):
        item = QTableWidgetItem(str(text))
        item.setTextAlignment(Qt.AlignCenter)
        return item

    def _toggle_select_all(self):
        self._select_all = not self._select_all
        self._check_all_btn.setText("取消全选" if self._select_all else "全选")
        for row in range(self._table.rowCount()):
            widget = self._table.cellWidget(row, 0)
            if widget:
                cb = widget.findChild(QCheckBox)
                if cb:
                    cb.setChecked(self._select_all)

    def _get_selected_ids(self):
        ids = []
        for row in range(self._table.rowCount()):
            widget = self._table.cellWidget(row, 0)
            if widget:
                cb = widget.findChild(QCheckBox)
                if cb and cb.isChecked() and row < len(self._records):
                    ids.append(self._records[row]["id"])
        return ids

    def _batch_delete(self):
        ids = self._get_selected_ids()
        if not ids:
            InfoBar.warning(title="提示", content="请选择要删除的记录", orient=Qt.Horizontal,
                            isClosable=True, position=InfoBarPosition.TOP, duration=2000, parent=self.window())
            return

        w = MessageBox("确认删除", f"确定要删除选中的 {len(ids)} 条扣分记录吗？\n此操作不可恢复。", self)
        if w.exec():
            count = RecordDAO.batch_delete(ids)
            self._select_all = False
            self._check_all_btn.setText("全选")
            self._load_table()
            self._signal_bus.data_changed.emit()
            if self.window() and hasattr(self.window(), "show_notification"):
                self.window().show_notification("成功", f"已删除 {count} 条记录")

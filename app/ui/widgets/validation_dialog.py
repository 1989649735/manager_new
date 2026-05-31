from PyQt5.QtCore import Qt
from PyQt5.QtWidgets import (
    QVBoxLayout, QHBoxLayout, QTableWidget, QTableWidgetItem,
    QHeaderView, QDialog, QLabel
)
from qfluentwidgets import PushButton, PrimaryPushButton


class ValidationDialog(QDialog):
    def __init__(self, student_name, violation_name, points, count, date_str, note, parent=None):
        super().__init__(parent)
        self.setWindowTitle("录入验证")
        self.setModal(True)
        self.setMinimumWidth(420)
        self._setup_ui(student_name, violation_name, points, count, date_str, note)

    def _setup_ui(self, student_name, violation_name, points, count, date_str, note):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(20, 20, 20, 20)
        layout.setSpacing(16)

        title = QLabel("请核对以下扣分信息")
        title.setStyleSheet("font-size: 16px; font-weight: bold;")
        layout.addWidget(title)

        table = QTableWidget(self)
        table.setColumnCount(2)
        table.setHorizontalHeaderLabels(["字段", "内容"])
        table.horizontalHeader().setSectionResizeMode(0, QHeaderView.Fixed)
        table.setColumnWidth(0, 100)
        table.horizontalHeader().setSectionResizeMode(1, QHeaderView.Stretch)
        table.verticalHeader().setVisible(False)
        table.setEditTriggers(QTableWidget.NoEditTriggers)
        table.setSelectionMode(QTableWidget.NoSelection)
        table.setAlternatingRowColors(True)

        data = [
            ("学生", student_name),
            ("违规类型", violation_name),
            ("扣分值", f"{points} 分"),
            ("次数", f"{count} 次"),
            ("日期", date_str),
            ("备注", note),
        ]
        table.setRowCount(len(data))
        for i, (field, val) in enumerate(data):
            item_field = QTableWidgetItem(field)
            font_bold = item_field.font()
            font_bold.setBold(True)
            item_field.setFont(font_bold)
            item_field.setTextAlignment(Qt.AlignCenter)
            table.setItem(i, 0, item_field)

            item_val = QTableWidgetItem(val)
            item_val.setTextAlignment(Qt.AlignCenter)
            table.setItem(i, 1, item_val)

        table.setFixedHeight(table.rowHeight(0) * len(data) + table.horizontalHeader().height() + 4)

        layout.addWidget(table)

        hint = QLabel("确认后将立即登记扣分记录")
        hint.setStyleSheet("color: #888888; font-size: 12px;")
        hint.setAlignment(Qt.AlignCenter)
        layout.addWidget(hint)

        btn_layout = QHBoxLayout()
        btn_layout.addStretch()
        cancel_btn = PushButton("取消")
        cancel_btn.clicked.connect(self.reject)
        confirm_btn = PrimaryPushButton("确认提交")
        confirm_btn.clicked.connect(self.accept)
        btn_layout.addWidget(cancel_btn)
        btn_layout.addWidget(confirm_btn)
        layout.addLayout(btn_layout)

        self.adjustSize()

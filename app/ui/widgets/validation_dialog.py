from PyQt5.QtCore import Qt
from PyQt5.QtWidgets import (
    QVBoxLayout, QHBoxLayout, QTableWidget, QTableWidgetItem, QHeaderView
)
from qfluentwidgets import Dialog, PushButton, PrimaryPushButton


class ValidationDialog(Dialog):
    def __init__(self, student_name, violation_name, points, count, date_str, note, parent=None):
        super().__init__("录入验证", "", parent)
        self.resize(450, 280)
        self._setup_ui(student_name, violation_name, points, count, date_str, note)

    def _setup_ui(self, student_name, violation_name, points, count, date_str, note):
        layout = QVBoxLayout(self)

        table = QTableWidget(5, 2, self)
        table.setHorizontalHeaderLabels(["字段", "内容"])
        table.horizontalHeader().setSectionResizeMode(0, QHeaderView.Fixed)
        table.setColumnWidth(0, 100)
        table.horizontalHeader().setSectionResizeMode(1, QHeaderView.Stretch)
        table.verticalHeader().setVisible(False)
        table.setEditTriggers(QTableWidget.NoEditTriggers)
        table.setSelectionMode(QTableWidget.NoSelection)

        data = [
            ("学生", student_name),
            ("违规类型", violation_name),
            ("扣分值", str(points)),
            ("次数", str(count)),
            ("日期", date_str),
        ]
        table.setRowCount(len(data) + 1)
        for i, (field, val) in enumerate(data):
            item_field = QTableWidgetItem(field)
            item_field.setData(Qt.FontRole, None)
            font = item_field.font()
            font.setBold(True)
            item_field.setFont(font)
            table.setItem(i, 0, item_field)
            table.setItem(i, 1, QTableWidgetItem(val))

        note_item = QTableWidgetItem("备注")
        font = note_item.font()
        font.setBold(True)
        note_item.setFont(font)
        table.setItem(len(data), 0, note_item)
        table.setItem(len(data), 1, QTableWidgetItem(note))

        layout.addWidget(table)

        btn_layout = QHBoxLayout()
        btn_layout.addStretch()
        cancel_btn = PushButton("取消")
        cancel_btn.clicked.connect(self.reject)
        confirm_btn = PrimaryPushButton("确认提交")
        confirm_btn.clicked.connect(self.accept)
        btn_layout.addWidget(cancel_btn)
        btn_layout.addWidget(confirm_btn)
        layout.addLayout(btn_layout)

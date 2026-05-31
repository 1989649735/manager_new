from PyQt5.QtCore import Qt
from PyQt5.QtWidgets import (
    QVBoxLayout, QHBoxLayout, QLabel, QDialog, QFrame, QHeaderView, QTableWidgetItem
)
from qfluentwidgets import TableWidget, PushButton

from app.models import RecordGroupDAO


class RecordGroupSummaryDialog(QDialog):
    def __init__(self, group_summary, parent=None):
        super().__init__(parent)
        self.setWindowTitle("关联记录汇总")
        self.setMinimumSize(600, 420)
        self.setModal(True)
        self._group = group_summary
        self._setup_ui()

    def _setup_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(20, 16, 20, 20)
        layout.setSpacing(12)

        title = QLabel("🔗 关联记录汇总")
        title.setStyleSheet("font-size: 18px; font-weight: bold; color: #1a1a1a;")
        layout.addWidget(title)

        info_frame = QFrame()
        info_frame.setStyleSheet("background-color: #f0f7ff; border-radius: 8px; padding: 12px;")
        info_layout = QVBoxLayout(info_frame)
        info_layout.setSpacing(6)

        summary_fields = [
            f"学生姓名：{self._group.get('student_name', '')}",
            f"违规类型：{self._group.get('violation_name', '')}",
            f"关联记录数：{self._group.get('member_count', 0)} 条",
            f"扣分合计：-{self._group.get('total_points', 0)}",
            f"记录日期：{self._group.get('record_date', '')}",
        ]
        for field in summary_fields:
            lbl = QLabel(field)
            lbl.setStyleSheet("font-size: 13px; color: #333333;")
            info_layout.addWidget(lbl)

        layout.addWidget(info_frame)

        note_line = QLabel(f"备注：{self._group.get('note', '')}")
        note_line.setWordWrap(True)
        note_line.setStyleSheet("font-size: 13px; color: #555555; padding: 4px 0;")
        layout.addWidget(note_line)

        divider = QFrame()
        divider.setFrameShape(QFrame.HLine)
        divider.setStyleSheet("background-color: #e0e0e0; max-height: 1px;")
        layout.addWidget(divider)

        member_label = QLabel("原始记录明细：")
        member_label.setStyleSheet("font-weight: bold; font-size: 13px; color: #1a1a1a;")
        layout.addWidget(member_label)

        table = TableWidget(self)
        table.setBorderVisible(True)
        table.setBorderRadius(6)
        table.setColumnCount(4)
        table.setHorizontalHeaderLabels(["序号", "扣分值", "记录日期", "备注"])
        table.horizontalHeader().setSectionResizeMode(0, QHeaderView.Fixed)
        table.setColumnWidth(0, 50)
        table.horizontalHeader().setSectionResizeMode(1, QHeaderView.Fixed)
        table.setColumnWidth(1, 70)
        table.horizontalHeader().setSectionResizeMode(2, QHeaderView.Fixed)
        table.setColumnWidth(2, 110)
        table.horizontalHeader().setSectionResizeMode(3, QHeaderView.Stretch)

        members = RecordGroupDAO.get_members(self._group["group_id"])
        for i, m in enumerate(members):
            table.insertRow(i)
            table.setItem(i, 0, self._make_item(str(i + 1)))
            table.setItem(i, 1, self._make_item(f"-{m['points']}"))
            table.setItem(i, 2, self._make_item(str(m.get("record_date", ""))))
            table.setItem(i, 3, self._make_item(m.get("note", "")))

        layout.addWidget(table, 1)

        btn_layout = QHBoxLayout()
        btn_layout.addStretch()
        close_btn = PushButton("关闭")
        close_btn.clicked.connect(self.accept)
        btn_layout.addWidget(close_btn)
        layout.addLayout(btn_layout)

    def _make_item(self, text):
        item = QTableWidgetItem(str(text))
        item.setTextAlignment(Qt.AlignCenter)
        return item

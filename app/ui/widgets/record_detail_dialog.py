from PyQt5.QtCore import Qt
from PyQt5.QtWidgets import (
    QVBoxLayout, QHBoxLayout, QLabel, QDialog, QFrame, QWidget, QGridLayout
)
from qfluentwidgets import PushButton


class RecordDetailDialog(QDialog):
    def __init__(self, record, parent=None):
        super().__init__(parent)
        self.setWindowTitle("记录详情")
        self.setMinimumSize(460, 320)
        self.setModal(True)
        self._setup_ui(record)

    def _setup_ui(self, record):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(20, 16, 20, 20)
        layout.setSpacing(14)

        title = QLabel("📋 扣分记录详情")
        title.setStyleSheet("font-size: 18px; font-weight: bold; color: #1a1a1a;")
        layout.addWidget(title)

        divider = QFrame()
        divider.setFrameShape(QFrame.HLine)
        divider.setStyleSheet("background-color: #e0e0e0; max-height: 1px;")
        layout.addWidget(divider)

        grid = QGridLayout()
        grid.setVerticalSpacing(10)
        grid.setHorizontalSpacing(20)

        fields = [
            ("学生姓名", record.get("student_name", "")),
            ("违规类型", record.get("violation_name", "")),
            ("扣  分  值", f"-{record.get('points', '')}"),
            ("记  录  日", str(record.get("record_date", ""))),
            ("创  建  时", str(record.get("created_at", ""))),
        ]

        for row_idx, (label, value) in enumerate(fields):
            lbl = QLabel(f"{label}:")
            lbl.setStyleSheet("font-weight: bold; color: #555555; font-size: 13px;")
            lbl.setAlignment(Qt.AlignRight | Qt.AlignVCenter)
            val = QLabel(str(value))
            val.setStyleSheet("font-size: 13px; color: #1a1a1a;")
            val.setTextInteractionFlags(Qt.TextSelectableByMouse)
            grid.addWidget(lbl, row_idx, 0)
            grid.addWidget(val, row_idx, 1)

        layout.addLayout(grid)

        note_divider = QFrame()
        note_divider.setFrameShape(QFrame.HLine)
        note_divider.setStyleSheet("background-color: #e0e0e0; max-height: 1px;")
        layout.addWidget(note_divider)

        note_label = QLabel("备注内容:")
        note_label.setStyleSheet("font-weight: bold; color: #555555; font-size: 13px;")
        layout.addWidget(note_label)

        note_frame = QFrame()
        note_frame.setStyleSheet("background-color: #f5f5f5; border-radius: 6px; padding: 10px;")
        note_layout = QVBoxLayout(note_frame)
        note_text = QLabel(record.get("note", ""))
        note_text.setWordWrap(True)
        note_text.setTextInteractionFlags(Qt.TextSelectableByMouse)
        note_text.setStyleSheet("font-size: 13px; color: #333333;")
        note_layout.addWidget(note_text)
        layout.addWidget(note_frame)

        layout.addStretch()

        btn_layout = QHBoxLayout()
        btn_layout.addStretch()
        close_btn = PushButton("关闭")
        close_btn.clicked.connect(self.accept)
        btn_layout.addWidget(close_btn)
        layout.addLayout(btn_layout)

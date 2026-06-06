from PyQt5.QtCore import Qt
from PyQt5.QtWidgets import (
    QVBoxLayout, QHBoxLayout, QLabel, QDialog, QFrame, QGridLayout
)
from qfluentwidgets import PushButton

from app.models import RecordGroupDAO


class _InfoRow(QFrame):
    def __init__(self, label, value, accent_color=None, parent=None):
        super().__init__(parent)
        self.setStyleSheet(
            "background-color: #f8f9fa; border-radius: 8px;"
        )
        layout = QVBoxLayout(self)
        layout.setContentsMargins(12, 8, 12, 8)
        layout.setSpacing(4)

        lbl = QLabel(label)
        lbl.setStyleSheet("font-size: 11px; color: #666666; background: transparent;")
        layout.addWidget(lbl)

        val = QLabel(str(value) if value else "")
        val.setWordWrap(True)
        val.setTextInteractionFlags(Qt.TextSelectableByMouse)
        style = "font-size: 14px; font-weight: bold; color: #222222; background: transparent;"
        if accent_color:
            style = f"font-size: 14px; font-weight: bold; color: {accent_color}; background: transparent;"
        val.setStyleSheet(style)
        layout.addWidget(val)


class RecordDetailDialog(QDialog):
    def __init__(self, record, parent=None):
        super().__init__(parent)
        self.setWindowTitle("记录详情")
        self.setMinimumSize(480, 400)
        self.resize(500, 440)
        self.setModal(True)
        self._record = record
        self._group_id = record.get("group_id")
        self._group_info = None
        if self._group_id:
            self._group_info = RecordGroupDAO.get_by_id(self._group_id)
        self._setup_ui()

    def _setup_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(18, 16, 18, 18)
        layout.setSpacing(14)

        self._build_hero(layout)
        self._build_info_grid(layout)
        self._build_note(layout)

        layout.addStretch()

        self._build_footer(layout)

    def _build_hero(self, parent_layout):
        card = QFrame()
        card.setStyleSheet(
            "background-color: #fafafa; border: 1px solid #e8e8e8; border-radius: 10px;"
        )
        card_layout = QHBoxLayout(card)
        card_layout.setContentsMargins(18, 12, 18, 12)
        card_layout.setSpacing(14)

        icon_label = QLabel("📝")
        icon_label.setFixedSize(44, 44)
        icon_label.setAlignment(Qt.AlignCenter)
        icon_label.setStyleSheet(
            "font-size: 20px; background-color: #f0f0f0; border-radius: 13px;"
        )
        card_layout.addWidget(icon_label)

        text_col = QVBoxLayout()
        text_col.setSpacing(3)

        title = QLabel("扣分记录详情")
        title.setStyleSheet(
            "font-size: 17px; font-weight: bold; color: #222222; background: transparent;"
        )
        text_col.addWidget(title)

        sub = QLabel(
            f"{self._record.get('student_name', '')}  ·  "
            f"{self._record.get('violation_name', '')}"
        )
        sub.setStyleSheet(
            "font-size: 12px; color: #666666; background: transparent;"
        )
        text_col.addWidget(sub)

        card_layout.addLayout(text_col, 1)

        pts_label = QLabel(f"-{self._record.get('points', '')} 分")
        pts_label.setAlignment(Qt.AlignCenter)
        pts_label.setStyleSheet(
            "font-size: 20px; font-weight: bold; color: #c49090;"
            "background-color: #faf0f0; border-radius: 8px; padding: 6px 14px;"
        )
        card_layout.addWidget(pts_label)

        parent_layout.addWidget(card)

    def _build_info_grid(self, parent_layout):
        grid = QGridLayout()
        grid.setSpacing(10)

        record_date = str(self._record.get("record_date", ""))
        created_at = str(self._record.get("created_at", ""))

        cards = [
            ("学生姓名", self._record.get("student_name", "")),
            ("违规类型", self._record.get("violation_name", "")),
            ("记录日期", record_date),
            ("创建时间", created_at),
        ]

        for i, (label, value) in enumerate(cards):
            row, col = divmod(i, 2)
            grid.addWidget(_InfoRow(label, value), row, col)

        parent_layout.addLayout(grid)

        if self._group_info:
            member_count = self._group_info.get("member_count")
            if member_count is None:
                member_count = len(RecordGroupDAO.get_members(self._group_id))
            total_pts = self._group_info.get("total_points", 0)

            group_card = QFrame()
            group_card.setStyleSheet(
                "background-color: #f2f5f9; border: 1px solid #c8d6e5; border-radius: 8px;"
            )
            group_layout = QHBoxLayout(group_card)
            group_layout.setContentsMargins(12, 8, 12, 8)
            group_layout.setSpacing(8)

            link_icon = QLabel("🔗")
            link_icon.setStyleSheet("font-size: 15px; background: transparent;")
            group_layout.addWidget(link_icon)

            group_text = QLabel(
                f"此记录属于关联组 — "
                f"共 {member_count} 条关联记录，"
                f"合计 -{total_pts} 分"
            )
            group_text.setWordWrap(True)
            group_text.setStyleSheet("font-size: 12px; color: #5a7da8; background: transparent;")
            group_layout.addWidget(group_text, 1)

            parent_layout.addWidget(group_card)

    def _build_note(self, parent_layout):
        note_label = QLabel("📋 备注内容")
        note_label.setStyleSheet("font-size: 13px; font-weight: bold; color: #444444;")
        parent_layout.addWidget(note_label)

        note_text = self._record.get("note", "")
        if note_text:
            note_frame = QFrame()
            note_frame.setStyleSheet(
                "background-color: #f5f5f5; border-radius: 8px;"
            )
            note_layout = QVBoxLayout(note_frame)
            note_layout.setContentsMargins(12, 10, 12, 10)
            note_lbl = QLabel(note_text)
            note_lbl.setWordWrap(True)
            note_lbl.setTextInteractionFlags(Qt.TextSelectableByMouse)
            note_lbl.setStyleSheet("font-size: 13px; color: #444444; background: transparent;")
            note_layout.addWidget(note_lbl)
            parent_layout.addWidget(note_frame)
        else:
            empty = QLabel("（无备注）")
            empty.setStyleSheet("font-size: 12px; color: #aaaaaa; padding: 8px;")
            parent_layout.addWidget(empty)

    def _build_footer(self, parent_layout):
        btn_layout = QHBoxLayout()
        btn_layout.addStretch()

        if self._group_info:
            view_group_btn = PushButton("查看关联组")
            view_group_btn.clicked.connect(self._on_view_group)
            btn_layout.addWidget(view_group_btn)

        close_btn = PushButton("关闭")
        close_btn.clicked.connect(self.accept)
        btn_layout.addWidget(close_btn)

        parent_layout.addLayout(btn_layout)

    def _on_view_group(self):
        from app.ui.widgets.record_group_detail_dialog import RecordGroupSummaryDialog
        self.accept()
        dialog = RecordGroupSummaryDialog(self._group_info, self.parent())
        dialog.exec()

from PyQt5.QtCore import Qt
from PyQt5.QtWidgets import (
    QVBoxLayout, QHBoxLayout, QLabel, QDialog, QFrame, QHeaderView,
    QTableWidgetItem, QGridLayout, QLineEdit, QWidget, QSizePolicy
)
from qfluentwidgets import TableWidget, PushButton, FluentIcon, TransparentToolButton

from app.models import RecordGroupDAO


class _MiniStatCard(QFrame):
    def __init__(self, label, value, color, parent=None):
        super().__init__(parent)
        bg = f"{color}10" if color else "#f0f0f0"
        bd = f"{color}30" if color else "#e0e0e0"
        val_color = color if color else "#333333"
        self.setStyleSheet(
            f"background-color: {bg}; border: 1px solid {bd}; "
            "border-radius: 8px;"
        )
        layout = QVBoxLayout(self)
        layout.setContentsMargins(10, 8, 10, 8)
        layout.setSpacing(2)
        layout.setAlignment(Qt.AlignCenter)

        self._val = QLabel(str(value))
        self._val.setAlignment(Qt.AlignCenter)
        self._val.setStyleSheet(
            f"font-size: 18px; font-weight: bold; color: {val_color}; background: transparent;"
        )
        layout.addWidget(self._val)

        lbl = QLabel(label)
        lbl.setAlignment(Qt.AlignCenter)
        lbl.setStyleSheet("font-size: 11px; color: #666666; background: transparent;")
        layout.addWidget(lbl)

    def set_value(self, v):
        self._val.setText(str(v))


class RecordGroupSummaryDialog(QDialog):
    def __init__(self, group_summary, parent=None):
        super().__init__(parent)
        self.setWindowTitle("关联记录汇总")
        self.setMinimumSize(820, 460)
        self.resize(900, 520)
        self.setModal(True)
        self._group = group_summary
        self._all_members = RecordGroupDAO.get_members(self._group["group_id"])
        self._displayed_members = list(self._all_members)
        self._sort_asc = True
        self._sort_col = 0
        self._setup_ui()

    def _setup_ui(self):
        main_layout = QHBoxLayout(self)
        main_layout.setContentsMargins(16, 16, 16, 16)
        main_layout.setSpacing(0)

        self._build_left_panel(main_layout)

        divider = QFrame()
        divider.setFrameShape(QFrame.VLine)
        divider.setStyleSheet("background-color: #dcdcdc; max-width: 1px;")
        divider.setSizePolicy(QSizePolicy.Fixed, QSizePolicy.Expanding)
        main_layout.addWidget(divider)

        self._build_right_panel(main_layout)

    def _build_left_panel(self, parent_layout):
        left = QWidget()
        left.setFixedWidth(290)
        left_layout = QVBoxLayout(left)
        left_layout.setContentsMargins(0, 4, 16, 4)
        left_layout.setSpacing(12)

        self._build_hero(left_layout)
        self._build_stats(left_layout)
        self._build_note(left_layout)
        self._build_date(left_layout)
        left_layout.addStretch()
        self._build_close_button(left_layout)

        parent_layout.addWidget(left)

    def _build_right_panel(self, parent_layout):
        right = QWidget()
        right_layout = QVBoxLayout(right)
        right_layout.setContentsMargins(16, 4, 0, 4)
        right_layout.setSpacing(10)

        self._build_toolbar(right_layout)
        self._build_table(right_layout)

        parent_layout.addWidget(right, 1)

    def _build_hero(self, parent_layout):
        hero = QFrame()
        hero.setStyleSheet("""
            background-color: #fafafa;
            border: 1px solid #e8e8e8;
            border-radius: 12px;
        """)
        hero.setMinimumHeight(80)
        hero_layout = QHBoxLayout(hero)
        hero_layout.setContentsMargins(16, 12, 16, 12)
        hero_layout.setSpacing(14)

        icon_frame = QFrame()
        icon_frame.setFixedSize(44, 44)
        icon_frame.setStyleSheet(
            "background-color: #f0f0f0; border-radius: 13px;"
        )
        icon_layout = QVBoxLayout(icon_frame)
        icon_layout.setAlignment(Qt.AlignCenter)
        icon_layout.setContentsMargins(0, 0, 0, 0)
        icon_lbl = QLabel("🔗")
        icon_lbl.setStyleSheet("font-size: 20px; background: transparent;")
        icon_lbl.setAlignment(Qt.AlignCenter)
        icon_layout.addWidget(icon_lbl)
        hero_layout.addWidget(icon_frame)

        text_col = QVBoxLayout()
        text_col.setSpacing(2)

        hero_title = QLabel("关联记录汇总")
        hero_title.setStyleSheet(
            "font-size: 15px; font-weight: bold; color: #333333; background: transparent;"
        )
        text_col.addWidget(hero_title)

        hero_sub = QLabel(
            f"{self._group.get('student_name', '')}\n"
            f"{self._group.get('violation_name', '')}\n"
            f"合计 -{self._group.get('total_points', 0)} 分"
        )
        hero_sub.setStyleSheet(
            "font-size: 11px; color: #666666; background: transparent;"
        )
        text_col.addWidget(hero_sub)
        hero_layout.addLayout(text_col, 1)
        parent_layout.addWidget(hero)

    def _build_stats(self, parent_layout):
        members = self._all_members
        count = len(members)
        total = self._group.get("total_points", 0)
        max_pts = max((m["points"] for m in members), default=0)
        min_pts = min((m["points"] for m in members), default=0)

        grid = QGridLayout()
        grid.setSpacing(8)

        stats_def = [
            ("关联记录", f"{count} 条", "#7a9ec4"),
            ("扣分合计", f"-{total}", "#c49090"),
            ("单次最高", f"-{max_pts}", "#c49a6c"),
            ("单次最低", f"-{min_pts}", "#7aad9a"),
        ]

        for i, (label, value, color) in enumerate(stats_def):
            card = _MiniStatCard(label, value, color)
            row, col = divmod(i, 2)
            grid.addWidget(card, row, col)

        parent_layout.addLayout(grid)

    def _build_note(self, parent_layout):
        note_text = self._group.get("note", "")
        if note_text:
            note_frame = QFrame()
            note_frame.setStyleSheet(
                "background-color: #f5f5f5; border-radius: 6px;"
            )
            note_layout = QHBoxLayout(note_frame)
            note_layout.setContentsMargins(8, 6, 8, 6)
            note_icon = QLabel("📋")
            note_icon.setStyleSheet("font-size: 13px; background: transparent;")
            note_layout.addWidget(note_icon)
            note_lbl = QLabel(f"备注：{note_text}")
            note_lbl.setWordWrap(True)
            note_lbl.setStyleSheet("font-size: 12px; color: #444444; background: transparent;")
            note_layout.addWidget(note_lbl, 1)
            parent_layout.addWidget(note_frame)

    def _build_date(self, parent_layout):
        date_line = QLabel(f"记录日期：{self._group.get('record_date', '')}")
        date_line.setStyleSheet("font-size: 12px; color: #666666; padding: 2px 0;")
        parent_layout.addWidget(date_line)

    def _build_toolbar(self, parent_layout):
        toolbar = QHBoxLayout()
        toolbar.setSpacing(8)

        search_prefix = QLabel("🔍")
        search_prefix.setStyleSheet("font-size: 14px;")
        toolbar.addWidget(search_prefix)

        self._search_input = QLineEdit()
        self._search_input.setPlaceholderText("搜索记录内容...")
        self._search_input.setClearButtonEnabled(True)
        self._search_input.setStyleSheet(
            "QLineEdit { border: 1px solid #d0d0d0; border-radius: 6px; "
            "padding: 6px 10px; font-size: 12px; }"
            "QLineEdit:focus { border-color: #8a97b0; }"
        )
        self._search_input.textChanged.connect(self._on_search_changed)
        toolbar.addWidget(self._search_input, 1)

        result_hint = QLabel(f"共 {len(self._all_members)} 条")
        result_hint.setStyleSheet("font-size: 12px; color: #666666;")
        toolbar.addWidget(result_hint)
        self._result_hint = result_hint

        sort_btn = TransparentToolButton(FluentIcon.UP)
        sort_btn.setToolTip("排序：升序")
        sort_btn.clicked.connect(lambda: self._toggle_sort(sort_btn))
        self._sort_btn = sort_btn
        toolbar.addWidget(sort_btn)

        parent_layout.addLayout(toolbar)

    def _build_table(self, parent_layout):
        self._table = TableWidget(self)
        self._table.setBorderVisible(True)
        self._table.setBorderRadius(8)
        self._table.setColumnCount(4)
        self._table.setHorizontalHeaderLabels(["序号", "扣分值", "记录日期", "备注"])
        self._table.horizontalHeader().setSectionResizeMode(0, QHeaderView.Fixed)
        self._table.setColumnWidth(0, 50)
        self._table.horizontalHeader().setSectionResizeMode(1, QHeaderView.Fixed)
        self._table.setColumnWidth(1, 70)
        self._table.horizontalHeader().setSectionResizeMode(2, QHeaderView.Fixed)
        self._table.setColumnWidth(2, 105)
        self._table.horizontalHeader().setSectionResizeMode(3, QHeaderView.Stretch)
        self._table.setAlternatingRowColors(True)

        self._table.horizontalHeader().sectionClicked.connect(self._on_header_click)

        self._populate_table()
        parent_layout.addWidget(self._table, 1)

    def _build_close_button(self, parent_layout):
        btn_layout = QHBoxLayout()
        btn_layout.addStretch()
        close_btn = PushButton("关闭")
        close_btn.clicked.connect(self.accept)
        btn_layout.addWidget(close_btn)
        parent_layout.addLayout(btn_layout)

    def _populate_table(self):
        self._table.setRowCount(0)
        for i, m in enumerate(self._displayed_members):
            self._table.insertRow(i)
            self._table.setItem(i, 0, self._make_item(str(i + 1)))

            pts_item = QTableWidgetItem(f"-{m['points']}")
            pts_item.setTextAlignment(Qt.AlignCenter)
            pts_item.setForeground(Qt.red)
            self._table.setItem(i, 1, pts_item)

            self._table.setItem(i, 2, self._make_item(str(m.get("record_date", ""))))

            note_item = QTableWidgetItem(m.get("note", ""))
            note_item.setTextAlignment(Qt.AlignLeft | Qt.AlignVCenter)
            self._table.setItem(i, 3, note_item)

    def _on_search_changed(self, text):
        keyword = text.strip().lower()
        self._displayed_members = (
            self._all_members
            if not keyword
            else [
                m for m in self._all_members
                if keyword in (m.get("note", "") or "").lower()
                or keyword in str(m.get("record_date", "")).lower()
            ]
        )
        self._sort_members()
        self._populate_table()
        self._result_hint.setText(
            f"{len(self._displayed_members)} / {len(self._all_members)} 条"
        )

    def _on_header_click(self, col):
        if col == self._sort_col:
            self._sort_asc = not self._sort_asc
        else:
            self._sort_col = col
            self._sort_asc = True
        self._update_sort_button()
        self._sort_members()
        self._populate_table()

    def _toggle_sort(self, btn):
        self._sort_asc = not self._sort_asc
        self._update_sort_button()
        self._sort_members()
        self._populate_table()

    def _update_sort_button(self):
        self._sort_btn.setIcon(FluentIcon.UP if self._sort_asc else FluentIcon.DOWN)
        self._sort_btn.setToolTip("排序：升序" if self._sort_asc else "排序：降序")

    def _sort_members(self):
        reverse = not self._sort_asc
        if self._sort_col == 0:
            self._displayed_members.sort(key=lambda m: m.get("note", ""), reverse=reverse)
        elif self._sort_col == 1:
            self._displayed_members.sort(key=lambda m: m.get("points", 0), reverse=reverse)
        elif self._sort_col == 2:
            self._displayed_members.sort(key=lambda m: str(m.get("record_date", "")), reverse=reverse)

    def _make_item(self, text):
        item = QTableWidgetItem(str(text))
        item.setTextAlignment(Qt.AlignCenter)
        return item

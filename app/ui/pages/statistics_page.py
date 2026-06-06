from PyQt5.QtCore import Qt
from PyQt5.QtWidgets import QVBoxLayout, QHBoxLayout, QLabel, QWidget
from qfluentwidgets import PrimaryPushButton, CardWidget

from app.models import RecordDAO


class StatisticsPage(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self._setup_ui()
        self.refresh_data()

    def refresh_data(self):
        stats = RecordDAO.get_statistics()

        self._total_count_label.setText(str(stats["total_count"]))
        self._total_points_label.setText(str(stats["total_points"]))
        self._top_student_label.setText(f"{stats['top_student']} ({stats['top_student_pts']}分)")
        self._top_violation_label.setText(f"{stats['top_violation']} ({stats['top_violation_cnt']}次)")

    def _setup_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(20, 20, 20, 20)
        layout.setSpacing(16)

        title = QLabel("统计分析")
        title.setStyleSheet("font-size: 22px; font-weight: bold;")
        layout.addWidget(title)

        refresh_btn = PrimaryPushButton("刷新统计数据")
        refresh_btn.clicked.connect(self.refresh_data)
        layout.addWidget(refresh_btn)

        cards_layout = QHBoxLayout()
        cards = [
            ("全班总违规次数", "0", "次"),
            ("全班总扣分值", "0", "分"),
            ("扣分最多的学生", "—", ""),
            ("最常见的违规类型", "—", ""),
        ]

        self._total_count_label = None
        self._total_points_label = None
        self._top_student_label = None
        self._top_violation_label = None
        labels = []

        for title_text, default_val, unit in cards:
            card = CardWidget(self)
            card_layout = QVBoxLayout(card)
            card_layout.setAlignment(Qt.AlignCenter)

            title_lbl = QLabel(title_text)
            title_lbl.setStyleSheet("font-size: 13px; color: #666666;")
            title_lbl.setAlignment(Qt.AlignCenter)
            card_layout.addWidget(title_lbl)

            val_lbl = QLabel(default_val)
            val_lbl.setStyleSheet("font-size: 32px; font-weight: bold;")
            val_lbl.setAlignment(Qt.AlignCenter)
            card_layout.addWidget(val_lbl)
            labels.append(val_lbl)

            if unit:
                unit_lbl = QLabel(unit)
                unit_lbl.setStyleSheet("font-size: 12px; color: #666666;")
                unit_lbl.setAlignment(Qt.AlignCenter)
                card_layout.addWidget(unit_lbl)

            card.setMinimumHeight(160)
            cards_layout.addWidget(card)

        self._total_count_label = labels[0]
        self._total_points_label = labels[1]
        self._top_student_label = labels[2]
        self._top_violation_label = labels[3]

        layout.addLayout(cards_layout)
        layout.addStretch()

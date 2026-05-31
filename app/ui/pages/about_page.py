from PyQt5.QtCore import Qt
from PyQt5.QtWidgets import (
    QVBoxLayout, QHBoxLayout, QLabel, QWidget, QFrame, QGridLayout
)
from qfluentwidgets import CardWidget, ScrollArea

from app.models import StudentDAO, ViolationTypeDAO, RecordDAO


class _StatCard(CardWidget):
    def __init__(self, icon, label, value, color, parent=None):
        super().__init__(parent)
        self._value_label = value
        layout = QHBoxLayout(self)
        layout.setContentsMargins(16, 14, 16, 14)
        layout.setSpacing(14)

        icon_frame = QFrame()
        icon_frame.setFixedSize(44, 44)
        icon_frame.setStyleSheet(
            f"background-color: {color}18; border-radius: 12px;"
        )
        icon_layout = QVBoxLayout(icon_frame)
        icon_layout.setAlignment(Qt.AlignCenter)
        icon_layout.setContentsMargins(0, 0, 0, 0)
        icon_lbl = QLabel(icon)
        icon_lbl.setAlignment(Qt.AlignCenter)
        icon_lbl.setStyleSheet(f"color: {color}; font-size: 18px; background: transparent;")
        icon_layout.addWidget(icon_lbl)
        layout.addWidget(icon_frame)

        text_layout = QVBoxLayout()
        text_layout.setSpacing(2)
        lbl_name = QLabel(label)
        lbl_name.setStyleSheet("font-size: 12px; color: #666666;")
        text_layout.addWidget(lbl_name)
        self._val = QLabel(str(value))
        self._val.setStyleSheet(f"font-size: 22px; font-weight: bold; color: {color};")
        text_layout.addWidget(self._val)
        layout.addLayout(text_layout, 1)

    def set_value(self, value):
        self._val.setText(str(value))


class AboutPage(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self._stat_cards = {}
        self._setup_ui()
        self.refresh_data()

    def refresh_data(self):
        try:
            students = StudentDAO.get_all()
            vt_all = ViolationTypeDAO.get_all()
            stats = RecordDAO.get_statistics()
            self._stat_cards["students"].set_value(len(students))
            self._stat_cards["violations"].set_value(len(vt_all))
            self._stat_cards["total_count"].set_value(stats["total_count"])
            self._stat_cards["total_points"].set_value(stats["total_points"])
        except Exception:
            pass

    def _setup_ui(self):
        scroll = ScrollArea(self)
        scroll.setWidgetResizable(True)
        scroll.setStyleSheet("QScrollArea { border: none; background: transparent; }")

        container = QWidget()
        container.setObjectName("aboutContainer")
        layout = QVBoxLayout(container)
        layout.setContentsMargins(28, 24, 28, 28)
        layout.setSpacing(20)

        self._build_hero(layout)
        self._build_stats(layout)
        self._build_info_grid(layout)
        self._build_changelog(layout)
        self._build_footer(layout)

        layout.addStretch()
        scroll.setWidget(container)

        outer = QVBoxLayout(self)
        outer.setContentsMargins(0, 0, 0, 0)
        outer.addWidget(scroll)

    def _build_hero(self, parent_layout):
        hero = QFrame()
        hero.setObjectName("heroCard")
        hero.setStyleSheet("""
            #heroCard {
                background: qlineargradient(x1:0, y1:0, x2:1, y2:1,
                    stop:0 #7a9ec4, stop:1 #8cb0d4);
                border-radius: 12px;
            }
        """)
        hero.setMinimumHeight(140)
        hero_layout = QHBoxLayout(hero)
        hero_layout.setContentsMargins(28, 20, 28, 20)
        hero_layout.setSpacing(20)

        logo_frame = QFrame()
        logo_frame.setFixedSize(72, 72)
        logo_frame.setStyleSheet(
            "background-color: rgba(255,255,255,0.25); border-radius: 20px;"
        )
        logo_layout = QVBoxLayout(logo_frame)
        logo_layout.setAlignment(Qt.AlignCenter)
        logo_layout.setContentsMargins(0, 0, 0, 0)
        logo_emoji = QLabel("📋")
        logo_emoji.setStyleSheet("font-size: 32px; background: transparent;")
        logo_emoji.setAlignment(Qt.AlignCenter)
        logo_layout.addWidget(logo_emoji)
        hero_layout.addWidget(logo_frame)

        text_col = QVBoxLayout()
        text_col.setSpacing(4)

        app_name = QLabel("班级违规扣分管理系统")
        app_name.setStyleSheet(
            "font-size: 22px; font-weight: bold; color: white; background: transparent;"
        )
        text_col.addWidget(app_name)

        tagline = QLabel("科学管理 · 公正透明 · 便捷高效")
        tagline.setStyleSheet(
            "font-size: 13px; color: rgba(255,255,255,0.85); background: transparent;"
        )
        text_col.addWidget(tagline)

        version_badge = QFrame()
        version_badge.setStyleSheet(
            "background-color: rgba(255,255,255,0.25); border-radius: 10px; padding: 3px 12px;"
        )
        badge_layout = QHBoxLayout(version_badge)
        badge_layout.setContentsMargins(0, 0, 0, 0)
        badge_text = QLabel("v5.2.0")
        badge_text.setStyleSheet(
            "font-size: 12px; font-weight: bold; color: white; background: transparent;"
        )
        badge_layout.addWidget(badge_text)
        badge_layout.setAlignment(Qt.AlignCenter)
        text_col.addWidget(version_badge)
        text_col.setAlignment(Qt.AlignVCenter)

        hero_layout.addLayout(text_col, 1)
        parent_layout.addWidget(hero)

    def _build_stats(self, parent_layout):
        grid = QGridLayout()
        grid.setSpacing(12)

        stats_def = [
            ("👥", "学生总数", 0, "#7a9ec4"),
            ("🚩", "违规类型", 0, "#b89595"),
            ("📝", "扣分记录", 0, "#c49090"),
            ("⚠️", "累计扣分", 0, "#c49a6c"),
        ]

        for i, (icon, label, val, color) in enumerate(stats_def):
            card = _StatCard(icon, label, val, color)
            row, col = divmod(i, 2)
            grid.addWidget(card, row, col)
            key_map = ["students", "violations", "total_count", "total_points"]
            self._stat_cards[key_map[i]] = card

        parent_layout.addLayout(grid)

    def _build_info_grid(self, parent_layout):
        grid = QGridLayout()
        grid.setSpacing(12)

        info_cards = [
            ("系统信息", [
                ("系统名称", "单个班级违规扣分管理系统"),
                ("版本号", "v5.2.0"),
                ("适用范围", "班级内部使用"),
                ("最后更新", "2026-05-31"),
            ]),
            ("开发技术", [
                ("开发语言", "Python 3.13"),
                ("UI 框架", "PyQt5 + PyQt-Fluent-Widgets"),
                ("数据库", "SQLite3 (WAL模式)"),
                ("数据存储", "本地文件系统 (.db)"),
            ]),
        ]

        for col_idx, (title, items) in enumerate(info_cards):
            card = CardWidget(self)
            card_layout = QVBoxLayout(card)
            card_layout.setContentsMargins(16, 12, 16, 14)
            card_layout.setSpacing(8)

            header = QLabel(title)
            header.setStyleSheet("font-size: 14px; font-weight: bold; color: #444444;")
            card_layout.addWidget(header)

            for label, value in items:
                row_widget = QWidget()
                row_layout = QHBoxLayout(row_widget)
                row_layout.setContentsMargins(0, 2, 0, 2)
                lbl = QLabel(f"{label}:")
                lbl.setFixedWidth(72)
                lbl.setStyleSheet("font-size: 12px; color: #666666;")
                row_layout.addWidget(lbl)
                val = QLabel(value)
                val.setStyleSheet("font-size: 12px; color: #444444;")
                val.setWordWrap(True)
                row_layout.addWidget(val, 1)
                card_layout.addWidget(row_widget)

            grid.addWidget(card, 0, col_idx)

        parent_layout.addLayout(grid)

    def _build_changelog(self, parent_layout):
        card = CardWidget(self)
        card_layout = QVBoxLayout(card)
        card_layout.setContentsMargins(16, 12, 16, 14)
        card_layout.setSpacing(12)

        header_row = QHBoxLayout()
        header_icon = QLabel("📜")
        header_icon.setStyleSheet("font-size: 16px;")
        header_row.addWidget(header_icon)
        header_label = QLabel("更新日志")
        header_label.setStyleSheet("font-size: 14px; font-weight: bold; color: #333333;")
        header_row.addWidget(header_label)
        header_row.addStretch()
        card_layout.addLayout(header_row)

        versions = [
            ("v5.7", "#7a9ec4", "最新版本", [
                "扣分记录详情/关联记录汇总界面UI/UX全面优化",
                "建立统一柔和色彩系统，降低渐变饱和度",
                "增强文字对比度(WCAG)，优化信息层级",
                "三界面色彩协调：静蓝/蔷薇/灰蓝统一风格",
            ]),
            ("v5.6", "#958bb5", "布局左右并排", [
                "关联记录汇总从上下排列改为左右并排双栏",
            ]),
            ("v5.5", "#8eabbf", "关联汇总优化", [
                "Hero区+4色统计仪表+搜索+排序+视觉增强",
            ]),
            ("v5.x", "#b89595", "功能完善", [
                "查询双击详情/记录关联合并/关联删除保护",
                "Excel导出日期后缀/备注管理全面优化",
                "字体方案/错误处理/界面重构/主题适配",
            ]),
        ]

        for ver, color, title, features in versions:
            version_widget = QWidget()
            ver_layout = QHBoxLayout(version_widget)
            ver_layout.setContentsMargins(0, 0, 0, 0)
            ver_layout.setSpacing(12)

            timeline_col = QVBoxLayout()
            timeline_col.setAlignment(Qt.AlignTop)

            dot = QFrame()
            dot.setFixedSize(10, 10)
            dot.setStyleSheet(
                f"background-color: {color}; border-radius: 5px;"
            )
            timeline_col.addWidget(dot)

            line = QFrame()
            line.setFixedWidth(2)
            line.setStyleSheet(f"background-color: {color}30;")
            line.setSizePolicy(line.sizePolicy().horizontalPolicy(),
                               line.sizePolicy().Expanding)
            timeline_col.addWidget(line)
            ver_layout.addLayout(timeline_col)

            content_col = QVBoxLayout()
            content_col.setSpacing(4)

            ver_badge = QFrame()
            ver_badge.setStyleSheet(
                f"background-color: {color}18; border-radius: 4px; padding: 2px 8px;"
            )
            badge_layout = QHBoxLayout(ver_badge)
            badge_layout.setContentsMargins(0, 0, 0, 0)
            badge_text = QLabel(f"{ver}  {title}")
            badge_text.setStyleSheet(f"font-size: 12px; font-weight: bold; color: {color}; background: transparent;")
            badge_layout.addWidget(badge_text)
            content_col.addWidget(ver_badge)

            for feat in features:
                feat_label = QLabel(f"  • {feat}")
                feat_label.setStyleSheet("font-size: 12px; color: #555555;")
                feat_label.setWordWrap(True)
                content_col.addWidget(feat_label)

            ver_layout.addLayout(content_col, 1)
            card_layout.addWidget(version_widget)

        parent_layout.addWidget(card)

    def _build_footer(self, parent_layout):
        card = CardWidget(self)
        card_layout = QVBoxLayout(card)
        card_layout.setContentsMargins(16, 12, 16, 14)
        card_layout.setSpacing(8)

        header = QLabel("📌 声明")
        header.setStyleSheet("font-size: 14px; font-weight: bold; color: #333333;")
        card_layout.addWidget(header)

        notes = [
            "本系统仅供班级内部使用，数据存储在本地",
            "请定期使用「数据导出」功能备份数据以防丢失",
            "如遇系统问题，请联系系统维护人员处理",
        ]
        for note in notes:
            note_label = QLabel(f"• {note}")
            note_label.setStyleSheet("font-size: 12px; color: #666666;")
            note_label.setWordWrap(True)
            card_layout.addWidget(note_label)

        parent_layout.addWidget(card)

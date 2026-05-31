from PyQt5.QtCore import Qt
from PyQt5.QtWidgets import QVBoxLayout, QLabel, QWidget, QScrollArea
from qfluentwidgets import CardWidget


class AboutPage(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self._setup_ui()

    def refresh_data(self):
        pass

    def _setup_ui(self):
        scroll = QScrollArea(self)
        scroll.setWidgetResizable(True)

        container = QWidget()
        layout = QVBoxLayout(container)
        layout.setContentsMargins(20, 20, 20, 20)
        layout.setSpacing(16)

        title = QLabel("关于")
        title.setStyleSheet("font-size: 22px; font-weight: bold;")
        layout.addWidget(title)

        info_card = CardWidget(self)
        info_layout = QVBoxLayout(info_card)
        info_items = [
            ("系统名称", "单个班级违规扣分管理系统"),
            ("版本号", "v5.2.0"),
            ("适用范围", "班级内部使用"),
        ]
        for label, value in info_items:
            row = QLabel(f"<b>{label}：</b>{value}")
            info_layout.addWidget(row)
        layout.addWidget(info_card)

        dev_card = CardWidget(self)
        dev_layout = QVBoxLayout(dev_card)
        dev_items = [
            ("开发工具", "Python + PyQt5 + PyQt-Fluent-Widgets"),
            ("数据库", "SQLite3"),
            ("数据存储", "本地文件系统"),
            ("最后更新", "2026-05-31"),
        ]
        for label, value in dev_items:
            row = QLabel(f"<b>{label}：</b>{value}")
            dev_layout.addWidget(row)
        layout.addWidget(dev_card)

        changelog_card = CardWidget(self)
        cl_layout = QVBoxLayout(changelog_card)
        cl_layout.addWidget(QLabel("<b>更新日志</b>"))
        changes = [
            "v5.2.0 - 查询双击详情 + 记录关联合并功能",
            "  • 查询界面双击单条记录弹出详情弹窗",
            "  • 次数>1时自动创建关联记录组",
            "  • 关联记录独立显示，扣分值=所有关联记录总和",
            "  • 双击关联记录弹出汇总界面，展示所有原始记录明细",
            "v5.1.0 - 备注管理全面优化：搜索/分类计数/内联编辑/排序/视觉增强",
            "  • 新增搜索栏，支持实时筛选备注内容",
            "  • 分类列表显示各分类备注数量",
            "  • 备注项支持双击编辑和单独编辑/删除按钮",
            "  • 新增排序功能（升序/降序切换）",
            "  • 内联输入添加备注，支持逗号分隔批量添加",
            "  • NoteSelector新增搜索过滤和分类折叠",
            "v5.0.0 - 重大更新：完善错误处理体系、修复录入验证界面、优化查询空状态提示、调整选择框排版布局",
            "  • 扣分记录（单个/批量）",
            "  • 记录查询（多条件组合筛选）",
            "  • 班级排名（实时刷新）",
            "  • 统计分析（四项核心指标）",
            "  • 学生管理、违规类型管理、备注管理",
            "  • 数据导出导入（ZIP备份恢复）",
            "  • 系统设置（验证、置顶、主题）",
        ]
        for c in changes:
            cl_layout.addWidget(QLabel(c))
        layout.addWidget(changelog_card)

        note_card = CardWidget(self)
        note_layout = QVBoxLayout(note_card)
        note_layout.addWidget(QLabel("<b>备注 / 声明</b>"))
        notes = [
            "本系统仅供班级内部使用",
            "数据存储在本地，请注意定期备份",
            "如遇问题请联系系统维护人员",
        ]
        for n in notes:
            note_layout.addWidget(QLabel(n))
        layout.addWidget(note_card)

        layout.addStretch()
        scroll.setWidget(container)

        outer = QVBoxLayout(self)
        outer.setContentsMargins(0, 0, 0, 0)
        outer.addWidget(scroll)

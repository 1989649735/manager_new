from PyQt5.QtCore import Qt
from PyQt5.QtWidgets import (
    QVBoxLayout, QHBoxLayout, QLabel, QDialog,
    QGroupBox, QCheckBox, QScrollArea, QWidget, QSizePolicy
)
from qfluentwidgets import (
    PushButton, PrimaryPushButton, LineEdit,
    InfoBar, InfoBarPosition
)

from app.models import NoteDAO, NoteCategoryDAO


class NoteSelector(QDialog):
    QSS_GROUPBOX = """
        QGroupBox {
            font-size: 13px; font-weight: bold; color: #444444;
            border: 1px solid #e0e0e0; border-radius: 8px;
            margin-top: 10px; padding: 18px 10px 8px 10px;
        }
        QGroupBox::title {
            subcontrol-origin: margin; left: 14px; padding: 0 6px;
        }
    """
    QSS_CHECKBOX = """
        QCheckBox {
            spacing: 8px; font-size: 13px; color: #444444; padding: 2px 0;
        }
        QCheckBox::indicator {
            width: 16px; height: 16px;
            border: 2px solid #c0c4cc; border-radius: 4px;
            background-color: transparent;
        }
        QCheckBox::indicator:checked {
            background-color: #0078d4; border-color: #0078d4;
        }
        QCheckBox::indicator:hover {
            border-color: #0078d4;
        }
    """

    def __init__(self, violation_type_id, parent=None):
        super().__init__(parent)
        self.setWindowTitle("选择备注")
        self._vt_id = violation_type_id
        self._selected_notes = []
        self._category_groups = {}
        self._all_checkboxes = []
        self._group_widgets = {}

        self.resize(560, 480)
        self.setModal(True)
        self.setMinimumSize(440, 350)
        self._setup_ui()
        self._load_notes()

    def _setup_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(16, 12, 16, 16)
        layout.setSpacing(10)

        search_row = QHBoxLayout()
        search_icon = QLabel("🔍")
        search_icon.setFixedWidth(24)
        search_row.addWidget(search_icon)
        self._search_input = LineEdit()
        self._search_input.setPlaceholderText("搜索备注...")
        self._search_input.setClearButtonEnabled(True)
        self._search_input.textChanged.connect(self._on_search_changed)
        search_row.addWidget(self._search_input)
        layout.addLayout(search_row)

        hint = QLabel("有分类的备注：每组单选  |  无分类的备注：可多选")
        hint.setStyleSheet("color: #666666; font-size: 12px; padding: 2px 0;")
        layout.addWidget(hint)

        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
        scroll.setFrameShape(QScrollArea.NoFrame)

        self._content_widget = QWidget()
        self._content_layout = QVBoxLayout(self._content_widget)
        self._content_layout.setAlignment(Qt.AlignTop)
        self._content_layout.setSpacing(10)
        scroll.setWidget(self._content_widget)
        layout.addWidget(scroll, 1)

        btn_layout = QHBoxLayout()
        btn_layout.addStretch()
        cancel_btn = PushButton("取消")
        cancel_btn.clicked.connect(self.reject)
        ok_btn = PrimaryPushButton("确定")
        ok_btn.clicked.connect(self._on_confirm)
        btn_layout.addWidget(cancel_btn)
        btn_layout.addWidget(ok_btn)
        layout.addLayout(btn_layout)

    def _load_notes(self):
        try:
            notes = NoteDAO.get_by_violation_type(self._vt_id)
            categories = NoteCategoryDAO.get_by_violation_type(self._vt_id)

            cat_map = {}
            for cat in categories:
                cat_map[cat["id"]] = cat["name"]

            cat_notes = {}
            no_cat_notes = []
            for note in notes:
                cid = note.get("category_id")
                if cid and cid in cat_map:
                    cat_notes.setdefault(cid, []).append(note)
                else:
                    no_cat_notes.append(note)

            self._category_groups = {}
            self._all_checkboxes = []
            self._group_widgets = {}

            for cat_id, cat_name in cat_map.items():
                group = QGroupBox(f"📁 {cat_name}")
                group.setObjectName(f"cat_group_{cat_id}")
                group.setStyleSheet(self.QSS_GROUPBOX)
                group_layout = QVBoxLayout(group)
                group_layout.setSpacing(4)
                note_list = cat_notes.get(cat_id, [])
                group_checks = []
                for note in note_list:
                    cb = QCheckBox(note["content"])
                    cb.setStyleSheet(self.QSS_CHECKBOX)
                    cb.setProperty("note_id", note["id"])
                    cb.setProperty("category_id", cat_id)
                    cb.toggled.connect(
                        lambda checked, cb=cb, cid=cat_id: self._on_category_toggle(cb, cid)
                    )
                    group_layout.addWidget(cb)
                    group_checks.append(cb)
                self._category_groups[cat_id] = group_checks
                self._all_checkboxes.extend(group_checks)
                self._group_widgets[cat_id] = group
                self._content_layout.addWidget(group)

            if no_cat_notes:
                group = QGroupBox("📋 无分类（可多选）")
                group.setObjectName("cat_group_none")
                group.setStyleSheet(self.QSS_GROUPBOX)
                group_layout = QVBoxLayout(group)
                group_layout.setSpacing(4)
                for note in no_cat_notes:
                    cb = QCheckBox(note["content"])
                    cb.setStyleSheet(self.QSS_CHECKBOX)
                    cb.setProperty("note_id", note["id"])
                    cb.setProperty("category_id", None)
                    group_layout.addWidget(cb)
                    self._all_checkboxes.append(cb)
                self._group_widgets[None] = group
                self._content_layout.addWidget(group)

            self._content_layout.addStretch()
            self._all_notes_data = notes
        except Exception as e:
            self._show_error(f"加载备注失败: {e}")

    def _on_category_toggle(self, toggled_cb, cat_id):
        if not toggled_cb.isChecked():
            return
        for cb in self._category_groups.get(cat_id, []):
            if cb is not toggled_cb:
                cb.setChecked(False)

    def _on_search_changed(self, text):
        keyword = text.strip().lower()
        if not keyword:
            for cb in self._all_checkboxes:
                cb.setVisible(True)
            for group in self._group_widgets.values():
                group.setVisible(True)
            return

        for cb in self._all_checkboxes:
            visible = keyword in cb.text().lower()
            cb.setVisible(visible)

        for cat_id, group in self._group_widgets.items():
            checks = self._category_groups.get(cat_id, [])
            visible_count = sum(1 for cb in checks if not cb.isHidden())
            group.setVisible(visible_count > 0)

    def _on_confirm(self):
        self._selected_notes = [cb.text() for cb in self._all_checkboxes if cb.isChecked() and not cb.isHidden()]

        if self._selected_notes:
            self.accept()
        else:
            self._show_warning("请至少选择一条备注")

    def get_selected_notes(self):
        return "、".join(self._selected_notes)

    def _show_warning(self, msg):
        InfoBar.warning(title="提示", content=msg, orient=Qt.Horizontal,
                        isClosable=True, position=InfoBarPosition.TOP, duration=2000, parent=self)

    def _show_error(self, msg):
        InfoBar.error(title="错误", content=msg, orient=Qt.Horizontal,
                      isClosable=True, position=InfoBarPosition.TOP, duration=3000, parent=self)

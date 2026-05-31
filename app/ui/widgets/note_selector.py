from PyQt5.QtCore import Qt
from PyQt5.QtWidgets import (
    QVBoxLayout, QHBoxLayout, QLabel, QDialog,
    QGroupBox, QCheckBox, QScrollArea, QWidget
)
from qfluentwidgets import (
    PushButton, PrimaryPushButton, InfoBar, InfoBarPosition
)

from app.models import NoteDAO, NoteCategoryDAO


class NoteSelector(QDialog):
    def __init__(self, violation_type_id, parent=None):
        super().__init__(parent)
        self.setWindowTitle("选择备注")
        self._vt_id = violation_type_id
        self._selected_notes = []
        self._category_groups = {}
        self._all_checkboxes = []

        self.resize(550, 450)
        self.setModal(True)
        self._setup_ui()
        self._load_notes()

    def _setup_ui(self):
        layout = QVBoxLayout(self)

        hint = QLabel("有分类的备注：每组单选 | 无分类的备注：可多选")
        hint.setStyleSheet("color: #888888; font-size: 12px;")
        layout.addWidget(hint)

        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarAlwaysOff)

        self._content_widget = QWidget()
        self._content_layout = QVBoxLayout(self._content_widget)
        self._content_layout.setAlignment(Qt.AlignTop)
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

            for cat_id, cat_name in cat_map.items():
                group = QGroupBox(cat_name)
                group_layout = QVBoxLayout(group)
                note_list = cat_notes.get(cat_id, [])
                group_checks = []
                for note in note_list:
                    cb = QCheckBox(note["content"])
                    cb.setProperty("note_id", note["id"])
                    cb.setProperty("category_id", cat_id)
                    cb.toggled.connect(lambda checked, cb=cb, cid=cat_id: self._on_category_toggle(cb, cid))
                    group_layout.addWidget(cb)
                    group_checks.append(cb)
                self._category_groups[cat_id] = group_checks
                self._all_checkboxes.extend(group_checks)
                self._content_layout.addWidget(group)

            if no_cat_notes:
                group = QGroupBox("无分类")
                group_layout = QVBoxLayout(group)
                for note in no_cat_notes:
                    cb = QCheckBox(note["content"])
                    cb.setProperty("note_id", note["id"])
                    cb.setProperty("category_id", None)
                    group_layout.addWidget(cb)
                    self._all_checkboxes.append(cb)
                self._content_layout.addWidget(group)

            self._content_layout.addStretch()
        except Exception as e:
            self._show_error(f"加载备注失败: {e}")

    def _on_category_toggle(self, toggled_cb, cat_id):
        if not toggled_cb.isChecked():
            return
        for cb in self._category_groups.get(cat_id, []):
            if cb is not toggled_cb:
                cb.setChecked(False)

    def _on_confirm(self):
        self._selected_notes = [cb.text() for cb in self._all_checkboxes if cb.isChecked()]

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

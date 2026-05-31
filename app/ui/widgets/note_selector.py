from PyQt5.QtCore import Qt
from PyQt5.QtWidgets import (
    QVBoxLayout, QHBoxLayout, QLabel, QListWidget, QListWidgetItem,
    QDialog, QPushButton, QGroupBox, QCheckBox
)
from qfluentwidgets import (
    Dialog, PushButton, PrimaryPushButton, ListWidget, ScrollArea
)

from app.models import NoteDAO, NoteCategoryDAO


class NoteSelector(Dialog):
    def __init__(self, violation_type_id, parent=None):
        super().__init__("选择备注", "", parent)
        self._vt_id = violation_type_id
        self._selected_notes = []
        self._category_groups = {}

        self.resize(550, 450)
        self._setup_ui()
        self._load_notes()

    def _setup_ui(self):
        layout = QVBoxLayout(self)

        hint = QLabel("有分类的备注：每组单选 | 无分类的备注：可多选")
        hint.setStyleSheet("color: #888888; font-size: 12px; margin-bottom: 8px;")
        layout.addWidget(hint)

        self._scroll_area = ScrollArea(self)
        self._scroll_area.setWidgetResizable(True)
        self._content = QVBoxLayout()
        self._content.setAlignment(Qt.AlignTop)

        container = QVBoxLayout()
        container.addLayout(self._content)
        container.addStretch()

        inner = QVBoxLayout()
        inner.addLayout(container)

        scroll_widget = QVBoxLayout()
        scroll_widget.addLayout(inner)

        scroll_container = QVBoxLayout()
        scroll_container.addLayout(scroll_widget)

        from PyQt5.QtWidgets import QWidget
        w = QWidget()
        w.setLayout(scroll_container)
        self._scroll_area.setWidget(w)

        layout.addWidget(self._scroll_area)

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
        notes = NoteDAO.get_by_violation_type(self._vt_id)
        categories = NoteCategoryDAO.get_by_violation_type(self._vt_id)

        cat_map = {}
        for cat in categories:
            cat_map[cat["id"]] = cat["name"]

        cat_notes = {}
        no_cat_notes = []
        for note in notes:
            cid = note["category_id"]
            if cid and cid in cat_map:
                cat_notes.setdefault(cid, []).append(note)
            else:
                no_cat_notes.append(note)

        self._category_groups = {}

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
            self._content.addWidget(group)

        if no_cat_notes:
            group = QGroupBox("无分类")
            group_layout = QVBoxLayout(group)
            for note in no_cat_notes:
                cb = QCheckBox(note["content"])
                cb.setProperty("note_id", note["id"])
                cb.setProperty("category_id", None)
                group_layout.addWidget(cb)
            self._content.addWidget(group)

        self._content.addStretch()

    def _on_category_toggle(self, toggled_cb, cat_id):
        if not toggled_cb.isChecked():
            return
        for cb in self._category_groups.get(cat_id, []):
            if cb is not toggled_cb:
                cb.setChecked(False)

    def _on_confirm(self):
        self._selected_notes = []
        self._walk_widgets(self._content)

        if self._selected_notes:
            self.accept()
        else:
            from qfluentwidgets import InfoBar, InfoBarPosition
            InfoBar.warning(
                title="提示",
                content="请至少选择一条备注",
                orient=Qt.Horizontal,
                isClosable=True,
                position=InfoBarPosition.TOP,
                duration=2000,
                parent=self,
            )

    def _walk_widgets(self, layout):
        for i in range(layout.count()):
            item = layout.itemAt(i)
            if item is None:
                continue
            if item.widget():
                self._collect_from(item.widget())
            if item.layout():
                self._walk_widgets(item.layout())

    def _collect_from(self, widget):
        if isinstance(widget, QCheckBox) and widget.isChecked():
            self._selected_notes.append(widget.text())

    def get_selected_notes(self):
        return "、".join(self._selected_notes)

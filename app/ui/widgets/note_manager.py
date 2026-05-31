from PyQt5.QtCore import Qt
from PyQt5.QtWidgets import (
    QVBoxLayout, QHBoxLayout, QLabel, QListWidget, QListWidgetItem,
    QDialog, QLineEdit, QInputDialog, QMessageBox, QSplitter
)
from qfluentwidgets import (
    Dialog, PushButton, PrimaryPushButton, ListWidget, LineEdit,
    MessageBox, InfoBar, InfoBarPosition
)

from app.models import NoteCategoryDAO, NoteDAO


class NoteManager(Dialog):
    def __init__(self, violation_type_id, violation_name, parent=None):
        super().__init__(f"备注管理 - {violation_name}", "", parent)
        self._vt_id = violation_type_id
        self.resize(700, 500)

        self._setup_ui()
        self._load_categories()

    def _setup_ui(self):
        layout = QHBoxLayout(self)

        splitter = QSplitter(Qt.Horizontal)

        left = QVBoxLayout()
        left.addWidget(QLabel("备注分类"))
        self._category_list = QListWidget()
        self._category_list.currentRowChanged.connect(self._on_category_changed)
        left.addWidget(self._category_list)

        cat_btn_layout = QHBoxLayout()
        add_cat_btn = PrimaryPushButton("添加分类")
        add_cat_btn.clicked.connect(self._add_category)
        del_cat_btn = PushButton("删除分类")
        del_cat_btn.clicked.connect(self._delete_category)
        cat_btn_layout.addWidget(add_cat_btn)
        cat_btn_layout.addWidget(del_cat_btn)
        left.addLayout(cat_btn_layout)

        from PyQt5.QtWidgets import QWidget
        left_widget = QWidget()
        left_widget.setLayout(left)
        splitter.addWidget(left_widget)

        right = QVBoxLayout()
        right.addWidget(QLabel("备注内容"))
        self._note_list = QListWidget()
        right.addWidget(self._note_list)

        note_btn_layout = QHBoxLayout()
        self._batch_input = LineEdit()
        self._batch_input.setPlaceholderText("输入备注内容（多行可用逗号或换行分隔）")
        note_btn_layout.addWidget(self._batch_input)

        add_note_btn = PrimaryPushButton("添加备注")
        add_note_btn.clicked.connect(self._add_notes)
        del_note_btn = PushButton("删除选中")
        del_note_btn.clicked.connect(self._delete_notes)
        note_btn_layout.addWidget(add_note_btn)
        note_btn_layout.addWidget(del_note_btn)
        right.addLayout(note_btn_layout)

        right_widget = QWidget()
        right_widget.setLayout(right)
        splitter.addWidget(right_widget)

        splitter.setSizes([250, 450])
        layout.addWidget(splitter)

    def _load_categories(self):
        self._category_list.clear()
        categories = NoteCategoryDAO.get_by_violation_type(self._vt_id)
        for cat in categories:
            item = QListWidgetItem(cat["name"])
            item.setData(Qt.UserRole, cat["id"])
            self._category_list.addItem(item)

    def _on_category_changed(self, row):
        self._note_list.clear()
        if row < 0:
            return
        cat_id = self._category_list.currentItem().data(Qt.UserRole)
        notes = NoteDAO.get_by_category(cat_id)
        for note in notes:
            item = QListWidgetItem(note["content"])
            item.setData(Qt.UserRole, note["id"])
            self._note_list.addItem(item)

    def _add_category(self):
        from qfluentwidgets import InputDialog
        name, ok = QInputDialog.getText(self, "添加分类", "请输入分类名称：")
        if ok and name.strip():
            NoteCategoryDAO.add(self._vt_id, name.strip())
            self._load_categories()

    def _delete_category(self):
        item = self._category_list.currentItem()
        if not item:
            return
        w = MessageBox("确认删除", f"确定要删除分类「{item.text()}」吗？\n删除后该分类下的备注将变为无分类状态。", self)
        if w.exec():
            cat_id = item.data(Qt.UserRole)
            NoteCategoryDAO.delete(cat_id)
            self._load_categories()
            self._note_list.clear()

    def _add_notes(self):
        text = self._batch_input.text().strip()
        if not text:
            InfoBar.warning(
                title="提示", content="请输入备注内容",
                orient=Qt.Horizontal, isClosable=True,
                position=InfoBarPosition.TOP, duration=2000, parent=self,
            )
            return

        item = self._category_list.currentItem()
        cat_id = item.data(Qt.UserRole) if item else None

        contents = []
        if "," in text:
            contents = [c.strip() for c in text.split(",") if c.strip()]
        else:
            contents = [line.strip() for line in text.split("\n") if line.strip()]

        if not contents:
            contents = [text]

        NoteDAO.batch_add(self._vt_id, cat_id, contents)
        self._batch_input.clear()

        if item:
            self._on_category_changed(self._category_list.currentRow())

        InfoBar.success(
            title="成功", content=f"已添加 {len(contents)} 条备注",
            orient=Qt.Horizontal, isClosable=True,
            position=InfoBarPosition.TOP, duration=2000, parent=self,
        )

    def _delete_notes(self):
        selected = self._note_list.selectedItems()
        if not selected:
            return
        w = MessageBox("确认删除", f"确定要删除选中的 {len(selected)} 条备注吗？", self)
        if w.exec():
            for item in selected:
                NoteDAO.delete(item.data(Qt.UserRole))
            if self._category_list.currentItem():
                self._on_category_changed(self._category_list.currentRow())

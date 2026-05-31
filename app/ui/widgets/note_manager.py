from PyQt5.QtCore import Qt
from PyQt5.QtWidgets import (
    QVBoxLayout, QHBoxLayout, QLabel, QListWidget, QListWidgetItem,
    QDialog, QInputDialog, QSplitter, QWidget, QMessageBox
)
from qfluentwidgets import (
    PushButton, PrimaryPushButton, LineEdit,
    MessageBox, InfoBar, InfoBarPosition
)

from app.models import NoteCategoryDAO, NoteDAO


class NoteManager(QDialog):
    def __init__(self, violation_type_id, violation_name, parent=None):
        super().__init__(parent)
        self.setWindowTitle(f"备注管理 - {violation_name}")
        self._vt_id = violation_type_id
        self.resize(700, 500)
        self.setModal(True)

        self._setup_ui()
        self._load_categories()

    def _setup_ui(self):
        layout = QVBoxLayout(self)

        splitter = QSplitter(Qt.Horizontal)

        left_widget = QWidget()
        left = QVBoxLayout(left_widget)
        left.setContentsMargins(4, 4, 4, 4)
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
        splitter.addWidget(left_widget)

        right_widget = QWidget()
        right = QVBoxLayout(right_widget)
        right.setContentsMargins(4, 4, 4, 4)
        right.addWidget(QLabel("备注内容"))

        self._note_list = QListWidget()
        self._note_list.setSelectionMode(QListWidget.ExtendedSelection)
        right.addWidget(self._note_list)

        note_btn_layout = QHBoxLayout()
        self._batch_input = LineEdit()
        self._batch_input.setPlaceholderText("输入备注内容（多个用逗号分隔）")
        note_btn_layout.addWidget(self._batch_input)

        add_note_btn = PrimaryPushButton("添加备注")
        add_note_btn.clicked.connect(self._add_notes)
        del_note_btn = PushButton("删除选中")
        del_note_btn.clicked.connect(self._delete_notes)
        note_btn_layout.addWidget(add_note_btn)
        note_btn_layout.addWidget(del_note_btn)
        right.addLayout(note_btn_layout)
        splitter.addWidget(right_widget)

        splitter.setSizes([250, 450])
        layout.addWidget(splitter)

    def _load_categories(self):
        try:
            self._category_list.clear()
            categories = NoteCategoryDAO.get_by_violation_type(self._vt_id)
            for cat in categories:
                item = QListWidgetItem(cat["name"])
                item.setData(Qt.UserRole, cat["id"])
                self._category_list.addItem(item)
        except Exception as e:
            self._show_error(f"加载分类失败: {e}")

    def _on_category_changed(self, row):
        try:
            self._note_list.clear()
            if row < 0:
                return
            cat_id = self._category_list.currentItem().data(Qt.UserRole)
            notes = NoteDAO.get_by_category(cat_id)
            for note in notes:
                item = QListWidgetItem(note["content"])
                item.setData(Qt.UserRole, note["id"])
                self._note_list.addItem(item)
        except Exception as e:
            self._show_error(f"加载备注失败: {e}")

    def _add_category(self):
        try:
            name, ok = QInputDialog.getText(self, "添加分类", "请输入分类名称：")
            if ok and name.strip():
                NoteCategoryDAO.add(self._vt_id, name.strip())
                self._load_categories()
                self._show_info(f"已添加分类: {name.strip()}")
        except Exception as e:
            self._show_error(f"添加分类失败: {e}")

    def _delete_category(self):
        try:
            item = self._category_list.currentItem()
            if not item:
                return
            w = MessageBox("确认删除", f"确定要删除分类「{item.text()}」吗？\n删除后该分类下的备注将变为无分类状态。", self)
            if w.exec():
                cat_id = item.data(Qt.UserRole)
                NoteCategoryDAO.delete(cat_id)
                self._load_categories()
                self._note_list.clear()
                self._show_info("分类已删除")
        except Exception as e:
            self._show_error(f"删除分类失败: {e}")

    def _add_notes(self):
        try:
            text = self._batch_input.text().strip()
            if not text:
                self._show_warning("请输入备注内容")
                return

            item = self._category_list.currentItem()
            cat_id = item.data(Qt.UserRole) if item else None

            contents = [c.strip() for c in text.replace("\n", ",").split(",") if c.strip()]
            if not contents:
                contents = [text]

            count = NoteDAO.batch_add(self._vt_id, cat_id, contents)
            self._batch_input.clear()

            if item:
                self._on_category_changed(self._category_list.currentRow())

            self._show_info(f"已添加 {count} 条备注")
        except Exception as e:
            self._show_error(f"添加备注失败: {e}")

    def _delete_notes(self):
        try:
            selected = self._note_list.selectedItems()
            if not selected:
                self._show_warning("请先选择要删除的备注")
                return
            w = MessageBox("确认删除", f"确定要删除选中的 {len(selected)} 条备注吗？", self)
            if w.exec():
                for item in selected:
                    NoteDAO.delete(item.data(Qt.UserRole))
                if self._category_list.currentItem():
                    self._on_category_changed(self._category_list.currentRow())
                self._show_info(f"已删除 {len(selected)} 条备注")
        except Exception as e:
            self._show_error(f"删除备注失败: {e}")

    def _show_info(self, msg):
        InfoBar.success(title="成功", content=msg, orient=Qt.Horizontal,
                        isClosable=True, position=InfoBarPosition.TOP, duration=2000, parent=self)

    def _show_warning(self, msg):
        InfoBar.warning(title="提示", content=msg, orient=Qt.Horizontal,
                        isClosable=True, position=InfoBarPosition.TOP, duration=2000, parent=self)

    def _show_error(self, msg):
        InfoBar.error(title="错误", content=msg, orient=Qt.Horizontal,
                      isClosable=True, position=InfoBarPosition.TOP, duration=3000, parent=self)

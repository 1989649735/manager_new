from PyQt5.QtCore import Qt
from PyQt5.QtWidgets import (
    QVBoxLayout, QHBoxLayout, QLabel, QListWidget, QListWidgetItem,
    QDialog, QInputDialog, QWidget, QSplitter, QFrame, QSizePolicy,
    QAbstractItemView
)
from PyQt5.QtGui import QFont
from qfluentwidgets import (
    PushButton, PrimaryPushButton, LineEdit, TransparentToolButton,
    MessageBox, InfoBar, InfoBarPosition, FluentIcon
)

from app.models import NoteCategoryDAO, NoteDAO


class NoteManager(QDialog):
    def __init__(self, violation_type_id, violation_name, parent=None):
        super().__init__(parent)
        self.setWindowTitle(f"备注管理 - {violation_name}")
        self._vt_id = violation_type_id
        self._all_notes = []
        self._current_cat_id = None
        self._sort_asc = True
        self._filter_text = ""

        self.resize(780, 520)
        self.setModal(True)
        self.setMinimumSize(650, 400)

        self._setup_ui()
        self._load_data()

    def _setup_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(16, 12, 16, 16)
        layout.setSpacing(10)

        search_row = QHBoxLayout()
        search_icon = QLabel("🔍")
        search_icon.setFixedWidth(24)
        search_row.addWidget(search_icon)
        self._search_input = LineEdit()
        self._search_input.setPlaceholderText("搜索备注内容...")
        self._search_input.textChanged.connect(self._on_search_changed)
        self._search_input.setClearButtonEnabled(True)
        search_row.addWidget(self._search_input)
        layout.addLayout(search_row)

        splitter = QSplitter(Qt.Horizontal)

        left = QWidget()
        left_layout = QVBoxLayout(left)
        left_layout.setContentsMargins(0, 0, 4, 0)
        left_layout.setSpacing(6)

        cat_header = QHBoxLayout()
        cat_label = QLabel("备注分类")
        cat_font = cat_label.font()
        cat_font.setBold(True)
        cat_label.setFont(cat_font)
        cat_header.addWidget(cat_label)
        cat_header.addStretch()
        left_layout.addLayout(cat_header)

        self._category_list = QListWidget()
        self._category_list.setAlternatingRowColors(True)
        self._category_list.currentRowChanged.connect(self._on_category_changed)
        self._category_list.setFrameShape(QFrame.NoFrame)
        left_layout.addWidget(self._category_list, 1)

        cat_btns = QHBoxLayout()
        add_cat_btn = PrimaryPushButton("+ 新建分类")
        add_cat_btn.clicked.connect(self._add_category)
        del_cat_btn = PushButton("✕ 删除")
        del_cat_btn.clicked.connect(self._delete_category)
        cat_btns.addWidget(add_cat_btn)
        cat_btns.addWidget(del_cat_btn)
        left_layout.addLayout(cat_btns)

        splitter.addWidget(left)

        right = QWidget()
        right_layout = QVBoxLayout(right)
        right_layout.setContentsMargins(4, 0, 0, 0)
        right_layout.setSpacing(6)

        note_header = QHBoxLayout()
        self._note_title = QLabel("备注列表")
        note_font = self._note_title.font()
        note_font.setBold(True)
        self._note_title.setFont(note_font)
        note_header.addWidget(self._note_title)
        note_header.addStretch()

        self._sort_btn = TransparentToolButton(FluentIcon.UP)
        self._sort_btn.setToolTip("排序 (点击切换升序/降序)")
        self._sort_btn.clicked.connect(self._toggle_sort)
        note_header.addWidget(self._sort_btn)
        right_layout.addLayout(note_header)

        self._note_list = QListWidget()
        self._note_list.setAlternatingRowColors(True)
        self._note_list.setSelectionMode(QAbstractItemView.ExtendedSelection)
        self._note_list.setFrameShape(QFrame.NoFrame)
        self._note_list.doubleClicked.connect(self._on_note_double_clicked)
        self._note_list.setSpacing(2)
        right_layout.addWidget(self._note_list, 1)

        add_row = QHBoxLayout()
        self._add_input = LineEdit()
        self._add_input.setPlaceholderText("输入新备注内容...")
        self._add_input.returnPressed.connect(self._add_notes)
        add_row.addWidget(self._add_input)
        add_btn = PrimaryPushButton("添加")
        add_btn.clicked.connect(self._add_notes)
        add_row.addWidget(add_btn)
        right_layout.addLayout(add_row)

        splitter.addWidget(right)
        splitter.setSizes([220, 540])
        layout.addWidget(splitter)

    def _load_data(self):
        try:
            self._all_notes = NoteDAO.get_by_violation_type(self._vt_id)

            self._category_list.blockSignals(True)
            self._category_list.clear()

            all_item = QListWidgetItem(f"全部 ({len(self._all_notes)})")
            all_item.setData(Qt.UserRole, None)
            all_font = all_item.font()
            all_font.setBold(True)
            all_item.setFont(all_font)
            self._category_list.addItem(all_item)

            categories = NoteCategoryDAO.get_with_counts(self._vt_id)
            for cat in categories:
                text = f"  {cat['name']} ({cat['count']})"
                item = QListWidgetItem(text)
                item.setData(Qt.UserRole, cat["id"])
                self._category_list.addItem(item)

            no_cat_count = sum(1 for n in self._all_notes if n.get("category_id") is None)
            if no_cat_count >= 0:
                item = QListWidgetItem(f"  无分类 ({no_cat_count})")
                item.setData(Qt.UserRole, -1)
                self._category_list.addItem(item)

            self._category_list.blockSignals(False)
            self._category_list.setCurrentRow(0)
        except Exception as e:
            self._show_error(f"加载数据失败: {e}")

    def _on_category_changed(self, row):
        if row < 0:
            return
        item = self._category_list.item(row)
        if not item:
            return
        self._current_cat_id = item.data(Qt.UserRole)
        self._load_note_list()

    def _load_note_list(self):
        try:
            self._note_list.clear()

            notes = self._all_notes
            if self._current_cat_id is not None:
                if self._current_cat_id == -1:
                    notes = [n for n in notes if n.get("category_id") is None]
                else:
                    notes = [n for n in notes if n.get("category_id") == self._current_cat_id]

            if self._filter_text:
                notes = [n for n in notes if self._filter_text.lower() in n["content"].lower()]

            notes.sort(key=lambda n: n["content"], reverse=not self._sort_asc)

            self._note_title.setText(f"备注列表 ({len(notes)}条)")

            for note in notes:
                self._add_note_item(note)
        except Exception as e:
            self._show_error(f"加载备注失败: {e}")

    def _add_note_item(self, note):
        widget = QWidget()
        layout = QHBoxLayout(widget)
        layout.setContentsMargins(8, 4, 8, 4)
        layout.setSpacing(8)

        content_label = QLabel(note["content"])
        content_label.setWordWrap(True)
        content_label.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Preferred)
        layout.addWidget(content_label, 1)

        edit_btn = TransparentToolButton(FluentIcon.EDIT)
        edit_btn.setToolTip("编辑")
        edit_btn.clicked.connect(lambda checked, n=note: self._edit_note(n))
        layout.addWidget(edit_btn)

        del_btn = TransparentToolButton(FluentIcon.DELETE)
        del_btn.setToolTip("删除")
        del_btn.clicked.connect(lambda checked, n=note: self._delete_single_note(n))
        layout.addWidget(del_btn)

        widget.setProperty("note_id", note["id"])
        container = QListWidgetItem()
        container.setSizeHint(widget.sizeHint())
        self._note_list.addItem(container)
        self._note_list.setItemWidget(container, widget)

    def _on_note_double_clicked(self, index):
        item = self._note_list.item(index.row())
        if not item:
            return
        widget = self._note_list.itemWidget(item)
        if not widget:
            return
        note_id = widget.property("note_id")
        note = next((n for n in self._all_notes if n["id"] == note_id), None)
        if note:
            self._edit_note(note)

    def _edit_note(self, note):
        text, ok = QInputDialog.getText(
            self, "编辑备注", "修改备注内容：", text=note["content"]
        )
        if ok and text.strip() and text.strip() != note["content"]:
            try:
                NoteDAO.update(note["id"], text.strip())
                self._all_notes = NoteDAO.get_by_violation_type(self._vt_id)
                self._load_note_list()
                self._update_category_counts()
                self._show_info("备注已更新")
            except Exception as e:
                self._show_error(f"更新失败: {e}")

    def _delete_single_note(self, note):
        try:
            w = MessageBox("确认删除", f"确定要删除备注「{note['content']}」吗？", self)
            if w.exec():
                NoteDAO.delete(note["id"])
                self._all_notes = NoteDAO.get_by_violation_type(self._vt_id)
                self._load_note_list()
                self._update_category_counts()
                self._show_info("备注已删除")
        except Exception as e:
            self._show_error(f"删除失败: {e}")

    def _toggle_sort(self):
        self._sort_asc = not self._sort_asc
        self._sort_btn.setIcon(FluentIcon.UP if self._sort_asc else FluentIcon.DOWN)
        self._load_note_list()

    def _on_search_changed(self, text):
        self._filter_text = text.strip()
        self._load_note_list()

    def _update_category_counts(self):
        cur_row = self._category_list.currentRow()
        self._category_list.blockSignals(True)
        self._category_list.clear()

        all_item = QListWidgetItem(f"全部 ({len(self._all_notes)})")
        all_item.setData(Qt.UserRole, None)
        all_font = all_item.font()
        all_font.setBold(True)
        all_item.setFont(all_font)
        self._category_list.addItem(all_item)

        categories = NoteCategoryDAO.get_with_counts(self._vt_id)
        for cat in categories:
            item = QListWidgetItem(f"  {cat['name']} ({cat['count']})")
            item.setData(Qt.UserRole, cat["id"])
            self._category_list.addItem(item)

        no_cat_count = sum(1 for n in self._all_notes if n.get("category_id") is None)
        item = QListWidgetItem(f"  无分类 ({no_cat_count})")
        item.setData(Qt.UserRole, -1)
        self._category_list.addItem(item)

        self._category_list.blockSignals(False)
        if cur_row < self._category_list.count():
            self._category_list.setCurrentRow(cur_row)

    def _add_category(self):
        try:
            name, ok = QInputDialog.getText(self, "添加分类", "请输入分类名称：")
            if ok and name.strip():
                NoteCategoryDAO.add(self._vt_id, name.strip())
                self._update_category_counts()
                self._show_info(f"已添加分类「{name.strip()}」")
        except Exception as e:
            self._show_error(f"添加分类失败: {e}")

    def _delete_category(self):
        try:
            item = self._category_list.currentItem()
            if not item:
                self._show_warning("请先选择要删除的分类")
                return
            cat_id = item.data(Qt.UserRole)
            if cat_id is None:
                self._show_warning("不能删除「全部」分类")
                return
            cat_name = item.text().strip().split(" (")[0].strip()
            w = MessageBox("确认删除", f"确定要删除分类「{cat_name}」吗？\n该分类下的备注将变为无分类状态。", self)
            if w.exec():
                NoteCategoryDAO.delete(cat_id)
                self._all_notes = NoteDAO.get_by_violation_type(self._vt_id)
                self._category_list.setCurrentRow(0)
                self._update_category_counts()
                self._load_note_list()
                self._show_info("分类已删除")
        except Exception as e:
            self._show_error(f"删除分类失败: {e}")

    def _add_notes(self):
        try:
            text = self._add_input.text().strip()
            if not text:
                self._show_warning("请输入备注内容")
                return

            contents = [c.strip() for c in text.replace("\n", ",").split(",") if c.strip()]
            if not contents:
                contents = [text]

            cat_id = self._current_cat_id
            if cat_id == -1:
                cat_id = None

            count = NoteDAO.batch_add(self._vt_id, cat_id, contents)
            self._add_input.clear()
            self._all_notes = NoteDAO.get_by_violation_type(self._vt_id)
            self._update_category_counts()
            self._load_note_list()
            self._show_info(f"已添加 {count} 条备注")
        except Exception as e:
            self._show_error(f"添加备注失败: {e}")

    def _show_info(self, msg):
        InfoBar.success(title="成功", content=msg, orient=Qt.Horizontal,
                        isClosable=True, position=InfoBarPosition.TOP, duration=2000, parent=self)

    def _show_warning(self, msg):
        InfoBar.warning(title="提示", content=msg, orient=Qt.Horizontal,
                        isClosable=True, position=InfoBarPosition.TOP, duration=2000, parent=self)

    def _show_error(self, msg):
        InfoBar.error(title="错误", content=msg, orient=Qt.Horizontal,
                      isClosable=True, position=InfoBarPosition.TOP, duration=3000, parent=self)

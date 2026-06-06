from PyQt5.QtCore import Qt
from PyQt5.QtWidgets import (
    QVBoxLayout, QHBoxLayout, QLabel, QHeaderView, QWidget,
    QFileDialog, QDialog, QCheckBox, QTableWidgetItem, QAbstractItemView
)
from datetime import date
from qfluentwidgets import (
    TableWidget, PushButton, PrimaryPushButton, LineEdit, TextEdit,
    MessageBox, InfoBar, InfoBarPosition, CardWidget
)

from app.models import StudentDAO
from app.signals import SignalBus


class StudentPage(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self._signal_bus = SignalBus.get_instance()
        self._setup_ui()
        self.refresh_data()

    def refresh_data(self):
        self._load_table()

    def _setup_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(20, 20, 20, 20)
        layout.setSpacing(16)

        title = QLabel("学生管理")
        title.setStyleSheet("font-size: 22px; font-weight: bold;")
        layout.addWidget(title)

        add_card = CardWidget(self)
        add_layout = QVBoxLayout(add_card)

        row1 = QHBoxLayout()
        row1.addWidget(QLabel("学生姓名:"))
        self._name_input = LineEdit()
        self._name_input.setPlaceholderText("输入学生姓名")
        row1.addWidget(self._name_input)
        add_single_btn = PrimaryPushButton("添加")
        add_single_btn.clicked.connect(self._add_single)
        row1.addWidget(add_single_btn)
        add_layout.addLayout(row1)

        row2 = QHBoxLayout()
        batch_btn = PushButton("批量添加")
        batch_btn.clicked.connect(self._batch_add)
        import_btn = PushButton("Excel导入")
        import_btn.clicked.connect(self._import_excel)
        template_btn = PushButton("导出模板")
        template_btn.clicked.connect(self._export_template)
        row2.addWidget(batch_btn)
        row2.addWidget(import_btn)
        row2.addWidget(template_btn)
        row2.addStretch()
        add_layout.addLayout(row2)

        layout.addWidget(add_card)

        table_card = CardWidget(self)
        table_layout = QVBoxLayout(table_card)

        tb_header = QHBoxLayout()
        tb_header.addWidget(QLabel("学生列表"))
        tb_header.addStretch()

        self._check_all_btn = PushButton("全选")
        self._check_all_btn.clicked.connect(self._toggle_select_all)
        self._select_all = False
        tb_header.addWidget(self._check_all_btn)

        self._batch_delete_btn = PushButton("批量删除")
        self._batch_delete_btn.clicked.connect(self._batch_delete)
        tb_header.addWidget(self._batch_delete_btn)

        table_layout.addLayout(tb_header)

        self._table = TableWidget(self)
        self._table.setBorderVisible(True)
        self._table.setEditTriggers(QAbstractItemView.NoEditTriggers)
        self._table.setBorderRadius(8)
        self._table.setWordWrap(False)
        self._table.setColumnCount(3)
        self._table.setHorizontalHeaderLabels(["选择", "姓名", "总扣分"])
        self._table.horizontalHeader().setSectionResizeMode(0, QHeaderView.Fixed)
        self._table.setColumnWidth(0, 60)
        self._table.horizontalHeader().setSectionResizeMode(1, QHeaderView.Stretch)
        self._table.horizontalHeader().setSectionResizeMode(2, QHeaderView.Fixed)
        self._table.setColumnWidth(2, 100)

        table_layout.addWidget(self._table)
        layout.addWidget(table_card)

    def _load_table(self):
        self._table.setRowCount(0)
        data = StudentDAO.get_all()
        for row_idx, student in enumerate(data):
            self._table.insertRow(row_idx)

            check_widget = QWidget()
            check_layout = QHBoxLayout(check_widget)
            check_layout.setContentsMargins(0, 0, 0, 0)
            check_layout.setAlignment(Qt.AlignCenter)
            cb = QCheckBox()
            check_layout.addWidget(cb)
            self._table.setCellWidget(row_idx, 0, check_widget)

            item_name = QTableWidgetItem(student["name"])
            item_name.setTextAlignment(Qt.AlignCenter)
            self._table.setItem(row_idx, 1, item_name)

            points = StudentDAO.get_total_points(student["id"])
            item_pts = QTableWidgetItem(str(points))
            item_pts.setTextAlignment(Qt.AlignCenter)
            self._table.setItem(row_idx, 2, item_pts)

    def _add_single(self):
        name = self._name_input.text().strip()
        if not name:
            InfoBar.warning(title="提示", content="请输入学生姓名", orient=Qt.Horizontal,
                            isClosable=True, position=InfoBarPosition.TOP, duration=2000, parent=self.window())
            return
        StudentDAO.add(name)
        self._name_input.clear()
        self._load_table()
        self._signal_bus.data_changed.emit()
        if self.window() and hasattr(self.window(), "show_notification"):
            self.window().show_notification("成功", f"已添加学生：{name}")

    def _batch_add(self):
        dialog = QDialog(self)
        dialog.setWindowTitle("批量添加学生")
        dialog.resize(400, 300)
        layout = QVBoxLayout(dialog)
        layout.addWidget(QLabel("每行输入一个学生姓名："))
        text_edit = TextEdit()
        text_edit.setPlaceholderText("张三\n李四\n王五")
        layout.addWidget(text_edit)
        btn_layout = QHBoxLayout()
        btn_layout.addStretch()
        cancel_btn = PushButton("取消")
        cancel_btn.clicked.connect(dialog.reject)
        confirm_btn = PrimaryPushButton("确认添加")
        btn_layout.addWidget(cancel_btn)
        btn_layout.addWidget(confirm_btn)
        layout.addLayout(btn_layout)

        def on_confirm():
            text = text_edit.toPlainText().strip()
            if not text:
                return
            names = [line.strip() for line in text.split("\n") if line.strip()]
            if names:
                count = StudentDAO.batch_add(names)
                self._load_table()
                self._signal_bus.data_changed.emit()
                if self.window() and hasattr(self.window(), "show_notification"):
                    self.window().show_notification("成功", f"已添加 {count} 名学生")
            dialog.accept()

        confirm_btn.clicked.connect(on_confirm)
        dialog.exec_()

    def _import_excel(self):
        filepath, _ = QFileDialog.getOpenFileName(
            self, "选择Excel文件", "", "Excel文件 (*.xlsx *.xls)"
        )
        if not filepath:
            return
        try:
            from app.utils.excel_handler import ExcelHandler
            names = ExcelHandler.import_students(filepath)
            if names:
                count = StudentDAO.batch_add(names)
                self._load_table()
                self._signal_bus.data_changed.emit()
                if self.window() and hasattr(self.window(), "show_notification"):
                    self.window().show_notification("成功", f"已导入 {count} 名学生")
            else:
                InfoBar.warning(title="提示", content="未识别到有效数据", orient=Qt.Horizontal,
                                isClosable=True, position=InfoBarPosition.TOP, duration=2000, parent=self.window())
        except Exception as e:
            InfoBar.error(title="导入失败", content=str(e), orient=Qt.Horizontal,
                          isClosable=True, position=InfoBarPosition.TOP, duration=3000, parent=self.window())

    def _export_template(self):
        filepath, _ = QFileDialog.getSaveFileName(
            self, "保存模板", f"学生导入模板_{date.today().strftime('%Y%m%d')}.xlsx", "Excel文件 (*.xlsx)"
        )
        if not filepath:
            return
        from app.utils.excel_handler import ExcelHandler
        ExcelHandler.export_students_template(filepath)
        if self.window() and hasattr(self.window(), "show_notification"):
            self.window().show_notification("成功", "模板已导出")

    def _toggle_select_all(self):
        self._select_all = not self._select_all
        self._check_all_btn.setText("取消全选" if self._select_all else "全选")
        for row in range(self._table.rowCount()):
            widget = self._table.cellWidget(row, 0)
            if widget:
                cb = widget.findChild(QCheckBox)
                if cb:
                    cb.setChecked(self._select_all)

    def _get_selected_ids(self):
        ids = []
        data = StudentDAO.get_all()
        for row in range(self._table.rowCount()):
            widget = self._table.cellWidget(row, 0)
            if widget:
                cb = widget.findChild(QCheckBox)
                if cb and cb.isChecked() and row < len(data):
                    ids.append(data[row]["id"])
        return ids

    def _batch_delete(self):
        ids = self._get_selected_ids()
        if not ids:
            InfoBar.warning(title="提示", content="请先选择要删除的学生", orient=Qt.Horizontal,
                            isClosable=True, position=InfoBarPosition.TOP, duration=2000, parent=self.window())
            return

        w = MessageBox("确认删除", f"确定要删除选中的 {len(ids)} 名学生吗？\n删除后，其关联的扣分记录也将被删除，且不可恢复。", self)
        if w.exec():
            count = StudentDAO.batch_delete(ids)
            self._select_all = False
            self._check_all_btn.setText("全选")
            self._load_table()
            self._signal_bus.data_changed.emit()
            if self.window() and hasattr(self.window(), "show_notification"):
                self.window().show_notification("成功", f"已删除 {count} 名学生")

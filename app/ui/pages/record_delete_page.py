from PyQt5.QtCore import Qt
from PyQt5.QtWidgets import (
    QVBoxLayout, QHBoxLayout, QLabel, QHeaderView, QWidget, QCheckBox,
    QTableWidgetItem, QDialog, QPushButton, QAbstractItemView
)
from qfluentwidgets import (
    TableWidget, PushButton, PrimaryPushButton, MessageBox,
    InfoBar, InfoBarPosition, CardWidget
)

from app.models import RecordDAO, RecordGroupDAO
from app.signals import SignalBus


class RecordDeletePage(QWidget):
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

        layout.addWidget(QLabel("记录删除"))

        table_card = CardWidget(self)
        table_layout = QVBoxLayout(table_card)

        tb_header = QHBoxLayout()
        tb_header.addWidget(QLabel("扣分记录列表"))
        tb_header.addStretch()

        self._check_all_btn = PushButton("全选")
        self._check_all_btn.clicked.connect(self._toggle_select_all)
        self._select_all = False
        tb_header.addWidget(self._check_all_btn)

        self._delete_btn = PushButton("删除选中记录")
        self._delete_btn.clicked.connect(self._batch_delete)
        tb_header.addWidget(self._delete_btn)

        table_layout.addLayout(tb_header)

        self._table = TableWidget(self)
        self._table.setBorderVisible(True)
        self._table.setEditTriggers(QAbstractItemView.NoEditTriggers)
        self._table.setBorderRadius(8)
        self._table.setWordWrap(False)
        self._table.setColumnCount(7)
        self._table.setHorizontalHeaderLabels(["选择", "ID", "学生", "违规类型", "扣分值", "备注", "关联"])
        self._table.horizontalHeader().setSectionResizeMode(0, QHeaderView.Fixed)
        self._table.setColumnWidth(0, 60)
        self._table.horizontalHeader().setSectionResizeMode(1, QHeaderView.Fixed)
        self._table.setColumnWidth(1, 60)
        self._table.horizontalHeader().setSectionResizeMode(2, QHeaderView.Fixed)
        self._table.setColumnWidth(2, 100)
        self._table.horizontalHeader().setSectionResizeMode(3, QHeaderView.Stretch)
        self._table.horizontalHeader().setSectionResizeMode(4, QHeaderView.Fixed)
        self._table.setColumnWidth(4, 80)
        self._table.horizontalHeader().setSectionResizeMode(5, QHeaderView.Stretch)
        self._table.horizontalHeader().setSectionResizeMode(6, QHeaderView.Fixed)
        self._table.setColumnWidth(6, 60)

        table_layout.addWidget(self._table)
        layout.addWidget(table_card)

    def _load_table(self):
        self._table.setRowCount(0)
        self._records = RecordDAO.get_all()
        for row_idx, rec in enumerate(self._records):
            self._table.insertRow(row_idx)
            check_widget = QWidget()
            check_layout = QHBoxLayout(check_widget)
            check_layout.setContentsMargins(0, 0, 0, 0)
            check_layout.setAlignment(Qt.AlignCenter)
            cb = QCheckBox()
            check_layout.addWidget(cb)
            self._table.setCellWidget(row_idx, 0, check_widget)
            self._table.setItem(row_idx, 1, self._make_item(str(rec["id"])))
            self._table.setItem(row_idx, 2, self._make_item(rec["student_name"]))
            self._table.setItem(row_idx, 3, self._make_item(rec["violation_name"]))
            self._table.setItem(row_idx, 4, self._make_item(str(rec["points"])))
            self._table.setItem(row_idx, 5, self._make_item(rec.get("note", "")))
            if rec.get("group_id"):
                link_item = self._make_item("🔗")
                link_item.setToolTip(f"关联记录 (组ID: {rec['group_id']})")
                self._table.setItem(row_idx, 6, link_item)
            else:
                self._table.setItem(row_idx, 6, self._make_item(""))

    def _make_item(self, text):
        item = QTableWidgetItem(str(text))
        item.setTextAlignment(Qt.AlignCenter)
        return item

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
        for row in range(self._table.rowCount()):
            widget = self._table.cellWidget(row, 0)
            if widget:
                cb = widget.findChild(QCheckBox)
                if cb and cb.isChecked() and row < len(self._records):
                    ids.append(self._records[row]["id"])
        return ids

    def _batch_delete(self):
        ids = self._get_selected_ids()
        if not ids:
            InfoBar.warning(title="提示", content="请选择要删除的记录", orient=Qt.Horizontal,
                            isClosable=True, position=InfoBarPosition.TOP, duration=2000, parent=self.window())
            return

        grouped_map = {}
        ungrouped_ids = []
        for rec in self._records:
            if rec["id"] in ids:
                gid = rec.get("group_id")
                if gid:
                    if gid not in grouped_map:
                        grouped_map[gid] = {"ids": [], "info": ""}
                    grouped_map[gid]["ids"].append(rec["id"])
                    if not grouped_map[gid]["info"]:
                        grp = RecordGroupDAO.get_by_id(gid)
                        if grp:
                            grouped_map[gid]["info"] = (
                                f"【{grp.get('student_name', '')} - {grp.get('violation_name', '')} "
                                f"共 {grp.get('member_count', len(RecordGroupDAO.get_members(gid)))} 条，"
                                f"合计 -{grp.get('total_points', 0)} 分】"
                            )
                else:
                    ungrouped_ids.append(rec["id"])

        if not grouped_map:
            w = MessageBox("确认删除", f"确定要删除选中的 {len(ids)} 条扣分记录吗？\n此操作不可恢复。", self)
            if w.exec():
                self._do_delete(ids)
            return

        self._show_grouped_delete_dialog(grouped_map, ungrouped_ids)

    def _show_grouped_delete_dialog(self, grouped_map, ungrouped_ids):
        dialog = QDialog(self)
        dialog.setWindowTitle("关联记录删除确认")
        dialog.setMinimumWidth(480)
        dialog.setModal(True)

        layout = QVBoxLayout(dialog)
        layout.setContentsMargins(20, 16, 20, 16)
        layout.setSpacing(14)

        title = QLabel("⚠ 选中的记录中包含关联记录")
        title.setStyleSheet("font-size: 15px; font-weight: bold; color: #e74856;")
        layout.addWidget(title)

        desc = QLabel("以下关联组中的记录将被影响，请选择删除方式：")
        desc.setStyleSheet("font-size: 13px; color: #555555;")
        desc.setWordWrap(True)
        layout.addWidget(desc)

        for gid, gdata in grouped_map.items():
            info = gdata["info"]
            detail_parts = ["  • 选中了该组中以下记录："]
            for rid in gdata["ids"]:
                rec = next((r for r in self._records if r["id"] == rid), None)
                if rec:
                    detail_parts.append(f"      ID:{rid}  -{rec.get('points',0)}分 {rec.get('note','')[:20]}")
            detail_parts.append(f"  {info}")
            detail_text = "\n".join(detail_parts)
            info_label = QLabel(detail_text)
            info_label.setStyleSheet(
                "font-size: 12px; color: #333333; background-color: #fff3cd; "
                "border-radius: 6px; padding: 8px;"
            )
            info_label.setWordWrap(True)
            layout.addWidget(info_label)

        if ungrouped_ids:
            lbl = QLabel(f"另选中 {len(ungrouped_ids)} 条非关联记录（将按所选方式一并处理）")
            lbl.setStyleSheet("font-size: 12px; color: #666666;")
            lbl.setWordWrap(True)
            layout.addWidget(lbl)

        layout.addStretch()

        btn_layout = QHBoxLayout()
        btn_layout.addStretch()

        cancel_btn = PushButton("取消")
        cancel_btn.clicked.connect(dialog.reject)
        btn_layout.addWidget(cancel_btn)

        only_btn = PrimaryPushButton("仅删选中记录")
        only_btn.setToolTip("删除选中的记录，保留其关联组中其他记录")

        def do_only():
            dialog.accept()
            all_ids = list(ungrouped_ids)
            for gdata in grouped_map.values():
                all_ids.extend(gdata["ids"])
            for gdata in grouped_map.values():
                for rid in gdata["ids"]:
                    RecordGroupDAO.remove_record_from_group(rid)
            count = RecordDAO.batch_delete(all_ids)
            self._finish_delete(count)

        only_btn.clicked.connect(do_only)
        btn_layout.addWidget(only_btn)

        all_btn = QPushButton("删除全部关联")
        all_btn.setStyleSheet(
            "QPushButton { background-color: #e74856; color: white; border: none; "
            "border-radius: 6px; padding: 8px 16px; font-size: 13px; font-weight: bold; }"
            "QPushButton:hover { background-color: #d6303a; }"
            "QPushButton:pressed { background-color: #c12e36; }"
        )
        all_btn.setToolTip("删除选中记录所在关联组的所有记录（含未选中的关联记录）")

        def do_all():
            dialog.accept()
            all_ids = list(ungrouped_ids)
            processed_groups = set()
            for gid in grouped_map:
                if gid not in processed_groups:
                    processed_groups.add(gid)
                    RecordGroupDAO.delete_group(gid)
            for gdata in grouped_map.values():
                all_ids.extend(gdata["ids"])

            remaining_ids = []
            for rid in all_ids:
                gid = RecordDAO.get_group_id(rid)
                if not gid or gid in processed_groups:
                    remaining_ids.append(rid)
            count = RecordDAO.batch_delete(remaining_ids)
            self._finish_delete(count)

        all_btn.clicked.connect(do_all)
        btn_layout.addWidget(all_btn)

        layout.addLayout(btn_layout)
        dialog.exec()

    def _do_delete(self, ids):
        count = RecordDAO.batch_delete(ids)
        self._finish_delete(count)

    def _finish_delete(self, count):
        self._select_all = False
        self._check_all_btn.setText("全选")
        self._load_table()
        self._signal_bus.data_changed.emit()
        if self.window() and hasattr(self.window(), "show_notification"):
            self.window().show_notification("成功", f"已删除 {count} 条记录")

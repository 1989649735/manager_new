from PyQt5.QtCore import Qt, QTimer, QDate
from PyQt5.QtWidgets import (
    QVBoxLayout, QHBoxLayout, QLabel, QHeaderView, QWidget,
    QTableWidgetItem, QFileDialog, QAbstractItemView
)
from datetime import date
from qfluentwidgets import (
    TableWidget, PushButton, PrimaryPushButton, CalendarPicker, CardWidget
)

from app.models import RecordDAO
from app.signals import SignalBus
from app.ui.utils_notifications import show_info_bar


class RankingPage(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self._signal_bus = SignalBus.get_instance()
        self._dirty = True
        self._timer = QTimer(self)
        self._timer.timeout.connect(self._refresh_ranking)
        self._timer.setInterval(5000)
        self._setup_ui()
        self.refresh_data()

    def refresh_data(self):
        self._dirty = True
        self._refresh_ranking()
        self._timer.start()

    def _setup_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(20, 20, 20, 20)
        layout.setSpacing(16)

        title = QLabel("班级排名")
        title.setStyleSheet("font-size: 22px; font-weight: bold;")
        layout.addWidget(title)

        filter_card = CardWidget(self)
        filter_layout = QHBoxLayout(filter_card)
        filter_layout.addWidget(QLabel("起始日期:"))
        self._start_date = CalendarPicker()
        self._start_date.setDate(QDate.currentDate().addDays(-30))
        filter_layout.addWidget(self._start_date)
        filter_layout.addWidget(QLabel("结束日期:"))
        self._end_date = CalendarPicker()
        self._end_date.setDate(QDate.currentDate())
        filter_layout.addWidget(self._end_date)

        query_btn = PrimaryPushButton("查询")
        query_btn.clicked.connect(self._on_query)
        filter_layout.addWidget(query_btn)

        export_btn = PushButton("导出排名表")
        export_btn.clicked.connect(self._export_ranking)
        filter_layout.addWidget(export_btn)
        filter_layout.addStretch()
        layout.addWidget(filter_card)

        self._table = TableWidget(self)
        self._table.setBorderVisible(True)
        self._table.setEditTriggers(QAbstractItemView.NoEditTriggers)
        self._table.setBorderRadius(8)
        self._table.setColumnCount(3)
        self._table.setHorizontalHeaderLabels(["排名", "姓名", "总扣分"])
        self._table.horizontalHeader().setSectionResizeMode(0, QHeaderView.Fixed)
        self._table.setColumnWidth(0, 80)
        self._table.horizontalHeader().setSectionResizeMode(1, QHeaderView.Stretch)
        self._table.horizontalHeader().setSectionResizeMode(2, QHeaderView.Fixed)
        self._table.setColumnWidth(2, 120)
        self._table.doubleClicked.connect(self._on_double_click)
        layout.addWidget(self._table)

        self._ranking_data = []

    def _refresh_ranking(self):
        if not self.isVisible():
            return
        start = self._start_date.getDate().toString("yyyy-MM-dd")
        end = self._end_date.getDate().toString("yyyy-MM-dd")
        self._ranking_data = RecordDAO.get_ranking(start, end)
        self._show_ranking()

    def _on_query(self):
        self._dirty = True
        self._refresh_ranking()

    def _show_ranking(self):
        self._table.setRowCount(0)
        for rank, item in enumerate(self._ranking_data, 1):
            row = rank - 1
            self._table.insertRow(row)
            rank_item = QTableWidgetItem(str(rank))
            rank_item.setTextAlignment(Qt.AlignCenter)
            self._table.setItem(row, 0, rank_item)
            name_item = QTableWidgetItem(item["name"])
            name_item.setTextAlignment(Qt.AlignCenter)
            self._table.setItem(row, 1, name_item)
            pts_item = QTableWidgetItem(str(item["total_points"]))
            pts_item.setTextAlignment(Qt.AlignCenter)
            self._table.setItem(row, 2, pts_item)

    def _on_double_click(self, index):
        row = index.row()
        if row < len(self._ranking_data):
            self._signal_bus.navigate_to_query.emit(self._ranking_data[row]["name"])

    def _export_ranking(self):
        if not self._ranking_data:
            show_info_bar(self, "提示", "没有可导出的排名数据", success=False)
            return
        filepath, _ = QFileDialog.getSaveFileName(self, "导出排名表", f"班级排名_{date.today().strftime('%Y%m%d')}.xlsx", "Excel (*.xlsx)")
        if not filepath:
            return
        from app.utils.excel_handler import ExcelHandler
        ExcelHandler.export_ranking(self._ranking_data, filepath)
        show_info_bar(self, "成功", "排名表已导出", success=True)

    def hideEvent(self, event):
        self._timer.stop()
        super().hideEvent(event)

    def showEvent(self, event):
        self._timer.start()
        super().showEvent(event)

import openpyxl
import logging
from datetime import date
from openpyxl.styles import Font, Alignment, PatternFill, Border, Side

_logger = logging.getLogger(__name__)


class ExcelHandler:
    HEADER_FONT = Font(bold=True, size=11)
    HEADER_FILL = PatternFill(start_color="4472C4", end_color="4472C4", fill_type="solid")
    HEADER_FONT_WHITE = Font(bold=True, size=11, color="FFFFFF")
    THIN_BORDER = Border(
        left=Side(style="thin"), right=Side(style="thin"),
        top=Side(style="thin"), bottom=Side(style="thin"),
    )
    CENTER = Alignment(horizontal="center", vertical="center")

    @staticmethod
    def export_students_template(filepath):
        wb = openpyxl.Workbook()
        ws = wb.active
        ws.title = "学生名单"
        ws.append(["姓名"])
        ws.column_dimensions["A"].width = 20
        for cell in ws[1]:
            cell.font = ExcelHandler.HEADER_FONT
            cell.fill = ExcelHandler.HEADER_FILL
            cell.font = ExcelHandler.HEADER_FONT_WHITE
            cell.alignment = ExcelHandler.CENTER
            cell.border = ExcelHandler.THIN_BORDER
        ws.append(["张三"])
        ws.append(["李四"])
        wb.save(filepath)

    @staticmethod
    def import_students(filepath):
        try:
            wb = openpyxl.load_workbook(filepath, read_only=True)
            ws = wb.active
            names = []
            for row in ws.iter_rows(min_row=2, values_only=True):
                if row[0] and str(row[0]).strip():
                    names.append(str(row[0]).strip())
            wb.close()
            return names
        except Exception as e:
            _logger.error(f"Failed to import students: {e}", exc_info=True)
            raise RuntimeError(f"导入学生失败: {e}") from e

    @staticmethod
    def export_violation_template(filepath):
        wb = openpyxl.Workbook()
        ws = wb.active
        ws.title = "违规类型"
        ws.append(["违规名称", "扣分值"])
        ws.column_dimensions["A"].width = 25
        ws.column_dimensions["B"].width = 10
        for cell in ws[1]:
            cell.font = ExcelHandler.HEADER_FONT_WHITE
            cell.fill = ExcelHandler.HEADER_FILL
            cell.alignment = ExcelHandler.CENTER
            cell.border = ExcelHandler.THIN_BORDER
        ws.append(["迟到", 1])
        ws.append(["未交作业", 2])
        wb.save(filepath)

    @staticmethod
    def import_violation_types(filepath):
        try:
            wb = openpyxl.load_workbook(filepath, read_only=True)
            ws = wb.active
            items = []
            for row in ws.iter_rows(min_row=2, values_only=True):
                if row[0] and row[1] and str(row[0]).strip():
                    try:
                        name = str(row[0]).strip()
                        points = int(row[1])
                        if points >= 1:
                            items.append((name, points))
                    except (ValueError, TypeError):
                        pass
            wb.close()
            return items
        except Exception as e:
            _logger.error(f"Failed to import violation types: {e}", exc_info=True)
            raise RuntimeError(f"导入违规类型失败: {e}") from e

    @staticmethod
    def export_records(records, filepath):
        wb = openpyxl.Workbook()
        ws = wb.active
        ws.title = "扣分记录"
        headers = ["ID", "时间", "学生", "违规类型", "扣分值", "备注"]
        ws.append(headers)
        for cell in ws[1]:
            cell.font = ExcelHandler.HEADER_FONT_WHITE
            cell.fill = ExcelHandler.HEADER_FILL
            cell.alignment = ExcelHandler.CENTER
            cell.border = ExcelHandler.THIN_BORDER
        widths = [8, 20, 12, 15, 8, 30]
        for i, w in enumerate(widths):
            ws.column_dimensions[openpyxl.utils.get_column_letter(i + 1)].width = w
        for rec in records:
            ws.append([
                rec.get("id", ""),
                str(rec.get("record_date", rec.get("created_at", ""))),
                rec.get("student_name", ""),
                rec.get("violation_name", ""),
                rec.get("points", ""),
                rec.get("note", ""),
            ])
        wb.save(filepath)

    @staticmethod
    def export_ranking(ranking, filepath):
        wb = openpyxl.Workbook()
        ws = wb.active
        ws.title = "班级排名"
        headers = ["排名", "姓名", "总扣分"]
        ws.append(headers)
        for cell in ws[1]:
            cell.font = ExcelHandler.HEADER_FONT_WHITE
            cell.fill = ExcelHandler.HEADER_FILL
            cell.alignment = ExcelHandler.CENTER
            cell.border = ExcelHandler.THIN_BORDER
        ws.column_dimensions["A"].width = 8
        ws.column_dimensions["B"].width = 15
        ws.column_dimensions["C"].width = 10
        for rank, item in enumerate(ranking, 1):
            ws.append([rank, item.get("name", ""), item.get("total_points", 0)])
        wb.save(filepath)

    @staticmethod
    def export_all_data(db, dirpath):
        try:
            import os
            filepath = os.path.join(dirpath, f"全部数据_{date.today().strftime('%Y%m%d')}.xlsx")
            wb = openpyxl.Workbook()

            tables = {
                "students": (["ID", "姓名", "创建时间"], [20, 15, 20]),
                "violation_types": (["ID", "违规名称", "扣分值", "创建时间"], [8, 25, 10, 20]),
                "note_categories": (["ID", "违规类型ID", "分类名称"], [8, 12, 20]),
                "notes": (["ID", "违规类型ID", "分类ID", "备注内容"], [8, 12, 12, 30]),
                "records": (["ID", "学生ID", "违规类型ID", "扣分值", "备注", "记录日期", "创建时间"],
                            [8, 10, 12, 8, 30, 15, 20]),
            }

            wb.remove(wb.active)
            for table_name, (headers, widths) in tables.items():
                ws = wb.create_sheet(title=table_name)
                ws.append(headers)
                for cell in ws[1]:
                    cell.font = ExcelHandler.HEADER_FONT_WHITE
                    cell.fill = ExcelHandler.HEADER_FILL
                    cell.alignment = ExcelHandler.CENTER
                    cell.border = ExcelHandler.THIN_BORDER
                for i, w in enumerate(widths):
                    ws.column_dimensions[openpyxl.utils.get_column_letter(i + 1)].width = w

                cur = db.connection.execute(f"SELECT * FROM {table_name}")
                for row in cur.fetchall():
                    ws.append([str(v) if v is not None else "" for v in tuple(row)])

            wb.save(filepath)
            return filepath
        except Exception as e:
            _logger.error(f"Failed to export all data: {e}", exc_info=True)
            raise RuntimeError(f"导出数据失败: {e}") from e

    @staticmethod
    def import_all_data(db, filepath):
        try:
            wb = openpyxl.load_workbook(filepath, read_only=True)
            stats = {}

            table_map = {
                "students": ("INSERT OR IGNORE INTO students (id, name, created_at) VALUES (?, ?, ?)", 3),
                "violation_types": ("INSERT OR IGNORE INTO violation_types (id, name, points, created_at) VALUES (?, ?, ?, ?)", 4),
                "note_categories": ("INSERT OR IGNORE INTO note_categories (id, violation_type_id, name) VALUES (?, ?, ?)", 3),
                "notes": ("INSERT OR IGNORE INTO notes (id, violation_type_id, category_id, content) VALUES (?, ?, ?, ?)", 4),
                "records": ("INSERT OR IGNORE INTO records (id, student_id, violation_type_id, points, note, record_date, created_at) VALUES (?, ?, ?, ?, ?, ?, ?)", 7),
            }

            for sheet_name, (sql, col_count) in table_map.items():
                if sheet_name not in wb.sheetnames:
                    continue
                ws = wb[sheet_name]
                rows = []
                for row in ws.iter_rows(min_row=2, values_only=True):
                    values = tuple(row[:col_count])
                    if any(v is not None for v in values):
                        rows.append(values)
                if rows:
                    db.connection.executemany(sql, rows)
                    db.connection.commit()
                    stats[sheet_name] = len(rows)

            wb.close()
            return stats
        except Exception as e:
            _logger.error(f"Failed to import all data: {e}", exc_info=True)
            raise RuntimeError(f"导入数据失败: {e}") from e

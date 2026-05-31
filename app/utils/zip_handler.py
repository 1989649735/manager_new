import os
import zipfile
import tempfile
import logging

from app.utils.excel_handler import ExcelHandler

_logger = logging.getLogger(__name__)


class ZipHandler:
    @staticmethod
    def export_to_zip(db, filepath):
        try:
            with tempfile.TemporaryDirectory() as tmpdir:
                excel_path = ExcelHandler.export_all_data(db, tmpdir)
                with zipfile.ZipFile(filepath, "w", zipfile.ZIP_DEFLATED) as zf:
                    zf.write(excel_path, os.path.basename(excel_path))
        except Exception as e:
            _logger.error(f"Export to ZIP failed: {e}", exc_info=True)
            raise RuntimeError(f"导出ZIP失败: {e}") from e

    @staticmethod
    def import_from_zip(db, filepath):
        try:
            with tempfile.TemporaryDirectory() as tmpdir:
                with zipfile.ZipFile(filepath, "r") as zf:
                    zf.extractall(tmpdir)
                excel_files = [f for f in os.listdir(tmpdir) if f.endswith(".xlsx")]
                if not excel_files:
                    raise FileNotFoundError("压缩包中未找到Excel数据文件")
                excel_path = os.path.join(tmpdir, excel_files[0])
                return ExcelHandler.import_all_data(db, excel_path)
        except FileNotFoundError:
            raise
        except Exception as e:
            _logger.error(f"Import from ZIP failed: {e}", exc_info=True)
            raise RuntimeError(f"导入ZIP失败: {e}") from e

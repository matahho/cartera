from xtra.exporters.base_excel_exporter import BaseExcelExporter
from receivables.exporters.receivable_data_export_mixin import ReceivableDataExportMixin


class ReceivableExcelExporter(ReceivableDataExportMixin, BaseExcelExporter):
    pass

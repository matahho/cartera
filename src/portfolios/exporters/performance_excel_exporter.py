from xtra.exporters.base_excel_exporter import BaseExcelExporter
from portfolios.exporters.performance_data_export_mixin import (
    PerformanceDataExportMixin,
)


class PerformanceExcelExporter(PerformanceDataExportMixin, BaseExcelExporter):
    pass

from xtra.exporters.base_excel_exporter import BaseExcelExporter
from portfolios.exporters.performance_data_export_mixin import (
    PerformanceDataExportMixin,
)


class PerformanceExcelExporter(PerformanceDataExportMixin, BaseExcelExporter):
    def __init__(self, serialized_data, title, return_rate_formula: str):
        super().__init__(
            serialized_data=serialized_data,
            title=title,
        )
        self.return_rate_formula = return_rate_formula

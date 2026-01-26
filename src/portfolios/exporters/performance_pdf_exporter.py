from django.utils.translation import gettext_lazy as _
from xtra.exporters.base_pdf_exporter import BasePDFExporter
from xtra.exporters.pdf_table_exporter_mixin import PDFTableExportMixin
from portfolios.exporters.performance_data_export_mixin import (
    PerformanceDataExportMixin,
)


class PerformancePDFExporter(
    PerformanceDataExportMixin, PDFTableExportMixin, BasePDFExporter
):
    template_name = 'pdf_exports/performance_report.html'
    table_title = _('Performances Table')

    def __init__(self, serialized_data, title, return_rate_formula: str):
        super().__init__(
            serialized_data=serialized_data,
            title=title,
        )
        self.return_rate_formula = return_rate_formula

from django.utils.translation import gettext_lazy as _
from xtra.exporters.base_pdf_exporter import BasePDFExporter
from xtra.exporters.pdf_table_exporter_mixin import PDFTableExportMixin
from portfolios.exporters.performance_data_export_mixin import (
    PerformanceDataExportMixin,
)


class PerformancePDFExporter(
    PerformanceDataExportMixin, PDFTableExportMixin, BasePDFExporter
):
    template_name = 'pdf_exports/table_report_landscape.html'
    table_title = _('Performances Table')

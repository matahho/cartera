from django.utils.translation import gettext_lazy as _
from xtra.exporters.base_pdf_exporter import BasePDFExporter
from xtra.exporters.pdf_table_exporter_mixin import PDFTableExportMixin
from receivables.exporters.receivable_data_export_mixin import ReceivableDataExportMixin


class ReceivablePDFExporter(
    ReceivableDataExportMixin, PDFTableExportMixin, BasePDFExporter
):
    template_name = 'pdf_exports/table_report_portrait.html'
    table_title = _('Receivable')

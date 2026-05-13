from django.utils.translation import gettext_lazy as _
from xtra.exporters.base_pdf_exporter import BasePDFExporter
from receivables.exporters.receivable_data_export_mixin import ReceivableDataExportMixin


class ReceivablePDFExporter(ReceivableDataExportMixin, BasePDFExporter):
    template_name = 'pdf_exports/table_report_portrait.html'
    table_title = _('Receivable')

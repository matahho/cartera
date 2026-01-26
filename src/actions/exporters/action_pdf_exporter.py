from xtra.exporters.base_pdf_exporter import BasePDFExporter
from xtra.exporters.pdf_table_exporter_mixin import PDFTableExportMixin
from django.utils.translation import gettext_lazy as _
from actions.exporters.action_data_export_mixin import ActionDataExportMixin


class ActionPDFExporter(ActionDataExportMixin, PDFTableExportMixin, BasePDFExporter):
    template_name = 'pdf_exports/table_report_landscape.html'
    table_title = _('Actions')

    def _get_pdf_options(self) -> dict:
        return {
            'format': 'A4',
            'landscape': True,
            'scale': 1,
            'print_background': True,
        }

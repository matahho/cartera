from django.utils.translation import gettext_lazy as _

from securities.exporters.kardex_data_export_mixin import KardexDataExportMixin
from xtra.exporters.base_pdf_exporter import BasePDFExporter
import logging

logger = logging.getLogger('django')


class KardexPDFExporter(KardexDataExportMixin, BasePDFExporter):
    template_name = 'pdf_exports/expanded_table_report_landscape.html'
    table_title = _('Kardex')

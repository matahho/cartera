from django.utils.translation import gettext_lazy as _

from securities.exporters.ptd_trades_data_export_mixin import PTDTadesDataExportMixin
from xtra.exporters.base_pdf_exporter import BasePDFExporter
import logging

logger = logging.getLogger('django')


class PTDTradesPDFExporter(PTDTadesDataExportMixin, BasePDFExporter):
    template_name = 'pdf_exports/expanded_table_report_landscape.html'
    table_title = _('PTD Trades')

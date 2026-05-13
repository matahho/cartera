from django.utils.translation import gettext_lazy as _

from securities.exporters.value_trend_data_export_mixin import ValueTrendDataExportMixin
from xtra.exporters.base_pdf_exporter import BasePDFExporter
import logging

logger = logging.getLogger('django')


class ValueTrendPDFExporter(ValueTrendDataExportMixin, BasePDFExporter):
    template_name = 'pdf_exports/expanded_table_report_landscape.html'
    table_title = _('Value Trend')

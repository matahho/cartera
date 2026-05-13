from django.utils.translation import gettext_lazy as _
from securities.exporters.volume_trend_data_export_mixin import (
    VolumeTrendDataExportMixin,
)
from xtra.exporters.base_pdf_exporter import BasePDFExporter
import logging

logger = logging.getLogger('django')


class VolumeTrendPDFExporter(VolumeTrendDataExportMixin, BasePDFExporter):
    template_name = 'pdf_exports/expanded_table_report_landscape.html'
    table_title = _('Volume Trend')

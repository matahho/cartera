import logging

from securities.exporters.volume_trend_data_export_mixin import (
    VolumeTrendDataExportMixin,
)
from xtra.exporters.base_excel_exporter import BaseExcelExporter

logger = logging.getLogger('django')


class VolumeTrendExcelExporter(VolumeTrendDataExportMixin, BaseExcelExporter):
    pass

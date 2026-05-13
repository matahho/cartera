import logging

from securities.exporters.value_trend_data_export_mixin import ValueTrendDataExportMixin
from xtra.exporters.base_excel_exporter import BaseExcelExporter

logger = logging.getLogger('django')


class ValueTrendExcelExporter(ValueTrendDataExportMixin, BaseExcelExporter):
    pass

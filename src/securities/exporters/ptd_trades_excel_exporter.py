import logging

from securities.exporters.ptd_trades_data_export_mixin import PTDTadesDataExportMixin
from xtra.exporters.base_excel_exporter import BaseExcelExporter

logger = logging.getLogger('django')


class PTDTradesExcelExporter(PTDTadesDataExportMixin, BaseExcelExporter):
    pass

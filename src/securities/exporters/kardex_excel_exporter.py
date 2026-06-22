import logging

from securities.exporters.kardex_data_export_mixin import KardexDataExportMixin
from xtra.exporters.base_excel_exporter import BaseExcelExporter

logger = logging.getLogger('django')


class KardexExcelExporter(KardexDataExportMixin, BaseExcelExporter):
    pass

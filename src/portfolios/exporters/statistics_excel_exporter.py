from xtra.exporters.base_excel_exporter import BaseExcelExporter
from portfolios.exporters.statistics_data_export_mixin import StatisticsDataExportMixin


class StatisticsExcelExporter(StatisticsDataExportMixin, BaseExcelExporter):
    def get_formatted_data(self):
        return [self._get_formatted_row(self.serialized_data)]

from xtra.exporters.base_excel_exporter import BaseExcelExporter
from securities.exporters.option_data_export_mixin import OptionDataExportMixin


class OptionExcelExporter(OptionDataExportMixin, BaseExcelExporter):
    def __init__(
        self,
        serialized_data,
        value_of_stocks_minus_commission,
        aum_minus_commission,
        total_nav_minus_commission,
        title,
    ):
        super().__init__(
            serialized_data=serialized_data,
            title=title,
        )
        self.value_of_stocks_minus_commission = value_of_stocks_minus_commission
        self.aum_minus_commission = aum_minus_commission
        self.total_nav_minus_commission = total_nav_minus_commission

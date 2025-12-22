import logging
from xtra.exporters.base_excel_exporter import BaseExcelExporter
from securities.exporters.security_data_export_mixin import SecurityDataExportMixin


logger = logging.getLogger('django')


class SecurityExcelExporter(SecurityDataExportMixin, BaseExcelExporter):
    def __init__(
        self,
        serialized_data,
        value_of_securities_minus_commission,
        aum_minus_commission,
        total_nav_minus_commission,
        title,
    ):
        super().__init__(
            serialized_data=serialized_data,
            title=title,
        )
        self.value_of_securities_minus_commission = value_of_securities_minus_commission
        self.aum_minus_commission = aum_minus_commission
        self.total_nav_minus_commission = total_nav_minus_commission

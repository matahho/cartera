from django.utils.translation import gettext_lazy as _
from xtra.exporters.base_pdf_exporter import BasePDFExporter
from securities.exporters.security_data_export_mixin import SecurityDataExportMixin
import logging

logger = logging.getLogger('django')


class SecurityPDFExporter(SecurityDataExportMixin, BasePDFExporter):
    template_name = 'pdf_exports/expanded_table_report_landscape.html'
    table_title = _('Stock Portfolio')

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

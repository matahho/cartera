from django.utils.translation import gettext_lazy as _
from xtra.exporters.base_pdf_exporter import BasePDFExporter
from xtra.exporters.pdf_table_exporter_mixin import PDFTableExportMixin
from securities.exporters.option_data_export_mixin import OptionDataExportMixin


class OptionPDFExporter(OptionDataExportMixin, PDFTableExportMixin, BasePDFExporter):
    template_name = 'pdf_exports/table_report_landscape.html'
    table_title = _('Options Portfolio')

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

    def _get_pdf_options(self) -> dict:
        options = super()._get_pdf_options()
        options['landscape'] = True
        return options

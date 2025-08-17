from django.utils.translation import gettext_lazy as _
from xtra.base_pdf_exporter import BasePDFExporter
from xtra.pdf_table_exporter_mixin import PDFTableExportMixin
import logging

logger = logging.getLogger('django')


class SecurityPDFExporter(PDFTableExportMixin, BasePDFExporter):
    template_name = 'pdf_exports/stock_portfolio_report.html'
    table_title = _('Stock Portfolio')

    def __init__(
        self,
        serialized_data,
        value_of_securities_minus_commission,
        aum_minus_commission,
        total_nav_minus_commission,
        file_name,
    ):
        self.value_of_securities_minus_commission = value_of_securities_minus_commission
        self.aum_minus_commission = aum_minus_commission
        self.total_nav_minus_commission = total_nav_minus_commission
        self.file_name = file_name
        super().__init__(serialized_data=serialized_data)

    def _get_headers(self) -> list:
        return [
            _('Symbol'),
            _('Name'),
            _('Total Volume'),
            _('Close Price'),
            _('Value Minus Commission'),
            _('Percent Of Portfolio'),
            _('Percent Of Total Assets'),
            _('Percent Of Net Assets'),
            _('Break Even Price'),
            _('Cost'),
            _('Cost Per Share'),
            _('Held Security Profit'),
            _('Profit From Held Securities Percentage'),
            _('Average Sold Price Since Start'),
            _('Sold Volume Since Start'),
            _('Profit From Sold Securities Minus Commission Since Start'),
            _('Sold Value Minus Commission Since Start'),
            _('Today Profit'),
            _('Total Profit'),
        ]

    def get_title(self):
        return self.file_name

    def _calculate_percentage(self, numerator, denominator):
        if not denominator or denominator == 0:
            return '-'
        return round((numerator / denominator) * 100, 2)

    def _get_formatted_row(self, data_row):
        return [
            data_row['symbol'],
            data_row['name'],
            data_row['total_volume'],
            data_row['close_price'],
            data_row['performance']['value_minus_commission'],
            self._calculate_percentage(
                data_row['performance']['value_minus_commission'],
                self.value_of_securities_minus_commission,
            ),
            self._calculate_percentage(
                data_row['performance']['value_minus_commission'],
                self.aum_minus_commission,
            ),
            self._calculate_percentage(
                data_row['performance']['value_minus_commission'],
                self.total_nav_minus_commission,
            ),
            data_row['performance']['break_even_price'],
            data_row['performance']['cost'],
            data_row['performance']['cost_per_share'],
            data_row['performance']['held_security_profit'],
            data_row['performance']['profit_from_held_securities_percentage'],
            data_row['performance']['average_sold_price_since_start'],
            data_row['performance']['sold_volume_since_start'],
            data_row['performance'][
                'profit_from_sold_securities_minus_commission_since_start'
            ],
            data_row['performance']['sold_value_minus_commission_since_start'],
            data_row['performance']['today_profit'],
            data_row['performance']['total_profit'],
        ]

import datetime
from django.utils.translation import gettext_lazy as _
from core.utils.jalali import jalali_date
from securities.models.option_details import OptionTypeChoices
from securities.price_v2 import Price
from xtra.base_pdf_exporter import BasePDFExporter
from xtra.pdf_table_exporter_mixin import PDFTableExportMixin


class OptionPDFExporter(PDFTableExportMixin, BasePDFExporter):
    template_name = 'pdf_exports/table_report_landscape.html'
    table_title = _('Options Portfolio')

    def __init__(
        self,
        value_of_stocks_minus_commission,
        aum_minus_commission,
        total_nav_minus_commission,
        serialized_data,
    ):
        super().__init__(serialized_data=serialized_data)
        self.value_of_stocks_minus_commission = value_of_stocks_minus_commission
        self.aum_minus_commission = aum_minus_commission
        self.total_nav_minus_commission = total_nav_minus_commission

    def _calculate_percentage(self, cost, base_value):
        if not base_value or base_value == 0:
            return '-'
        return round((cost / base_value) * 100, 2)

    def _calculate_percentage_of_portfolio(self, cost):
        return self._calculate_percentage(cost, self.value_of_stocks_minus_commission)

    def _calculate_percentage_of_total_asset(self, cost):
        return self._calculate_percentage(cost, self.aum_minus_commission)

    def _calculate_percentage_of_net_asset(self, cost):
        return self._calculate_percentage(cost, self.total_nav_minus_commission)

    def _get_close_price(self, id):
        price = Price()
        yesterday = datetime.date.today() - datetime.timedelta(days=1)
        return price.get_price_of_security_for_a_date(id, yesterday)

    def _get_headers(self) -> list:
        return [
            _('Symbol'),
            _('Name'),
            _('Option Type'),
            _('Volume'),
            _('Cost'),
            _('Value'),
            _('Percentage Of Portfolio'),
            _('Percentage Of Total Asset'),
            _('Percentage Of Net Asset'),
            _('Close Price'),
            _('Cost Per Share'),
            _('Strike Price'),
            _('Expiration Date'),
        ]

    def _get_formatted_row(self, data_row):
        return [
            data_row['symbol'],
            data_row['name'],
            OptionTypeChoices(data_row['option_type']).label,
            '{:,}'.format(data_row['volume']),
            '{:,}'.format(data_row['cost']),
            '{:,}'.format(data_row['value']),
            '{}%'.format(self._calculate_percentage_of_portfolio(data_row['cost'])),
            '{}%'.format(self._calculate_percentage_of_total_asset(data_row['cost'])),
            '{}%'.format(self._calculate_percentage_of_net_asset(data_row['cost'])),
            '{:,}'.format(self._get_close_price(data_row['id']))
            if self._get_close_price(data_row['id'])
            else '-',
            '{:,}'.format(data_row['cost_per_share']),
            '{:,}'.format(data_row['strike_price']),
            jalali_date(data_row['expiration_date']).replace('-', '/'),
        ]

    def get_title(self):
        return _('Portfolio options PDF export')

    def _get_pdf_options(self) -> dict:
        options = super()._get_pdf_options()
        options['landscape'] = True
        return options

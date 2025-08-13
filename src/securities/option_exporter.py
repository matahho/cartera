from django.utils.translation import gettext_lazy as _
from xtra.base_exporter import BaseExcelExporter
from securities.api.v1.serializers.option_analyzer import OptionAnalyzerSerializer


class OptionExcelExporter(BaseExcelExporter):
    def __init__(
        self,
        value_of_stocks_minus_commission,
        aum_minus_commission,
        total_nav_minus_commission,
        queryset,
    ):
        super().__init__(queryset=queryset)
        self.value_of_stocks_minus_commission = value_of_stocks_minus_commission
        self.aum_minus_commission = aum_minus_commission
        self.total_nav_minus_commission = total_nav_minus_commission

    def _calculate_percentage_of_portfolio(self, cost):
        return round(cost * 100 / self.value_of_stocks_minus_commission, 2)

    def _calculate_percentage_of_total_asset(self, cost):
        return round(cost * 100 / self.aum_minus_commission, 2)

    def _calculate_percentage_of_net_asset(self, cost):
        return round(cost * 100 / self.total_nav_minus_commission, 2)

    serializer_class = OptionAnalyzerSerializer
    headers = [
        'نماد',
        'نام',
        'نوع اختیار',
        'موقعیت های باز',
        'بهای تمام شده',
        'ارزش روز',
        'درصد از پورتفولیو',
        'درصد از کل دارایی',
        'درصد از خالص دارایی',
        'قیمت پایانی',
        'بهای تمام شده هر سهم',
    ]

    def _get_row_data_for_worksheet(self, data):
        return [
            data['symbol'],
            data['name'],
            data['option_type'],
            data['position'],
            data['cost'],
            data['value'],
            self._calculate_percentage_of_portfolio(data['cost']),
            self._calculate_percentage_of_total_asset(data['cost']),
            self._calculate_percentage_of_net_asset(data['cost']),
            data['strike_price'],
            data['cost_per_share'],
        ]

    def get_title(self):
        return str(_('Portfolio options export'))

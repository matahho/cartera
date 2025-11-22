from django.db.models import QuerySet
from django.utils import timezone
from core.utils.jalali import jalali_date

from xtra.base_exporter import BaseExcelExporter
from django.utils.translation import gettext_lazy as _
from securities.api.v1.serializers import SecuritySerializer
from securities.price_v2 import Price
from securities.models import Security
import logging


logger = logging.getLogger('django')


class SecurityExcelExporter(BaseExcelExporter):
    serializer_class = SecuritySerializer
    headers = [
        'نماد',
        'نام',
        'تعداد سهم',
        'قیمت پایانی',
        'درصد تغییر قیمت پایانی',
        'ارزش روز',
        'درصد از پورتفو',
        'درصد از کل دارایی',
        'درصد از خالص دارایی',
        'قیمت سر به سر',
        'بهای تمام شده',
        'بهای تمام شده هر سهم',
        'سود و زیان حاصل از مانده دارایی',
        'درصد سود حاصل از مانده دارایی',
        'میانگین قیمت فروش رفته',
        'تعداد فروش رفته',
        'سود و زیان حاصل از فروش رفته',
        'خالص ارزش فروش رفته',
        'سود و زیان امروز',
        'سود و زیان کل',
    ]

    def __init__(
        self,
        queryset: QuerySet,
        value_of_securities_minus_commission,
        aum_minus_commission,
        total_nav_minus_commission,
        target_date,
    ):
        self.value_of_securities_minus_commission = value_of_securities_minus_commission
        self.aum_minus_commission = aum_minus_commission
        self.total_nav_minus_commission = total_nav_minus_commission
        self.target_date = target_date
        super().__init__(queryset=queryset)

    @staticmethod
    def _safe_percentage(numerator, denominator, precision=2):
        if not denominator or denominator == 0:
            return '-'
        return round((numerator / denominator) * 100, precision)

    def _calculate_close_price_change_percent(self, data):
        yesterday_price = data.get('yesterday_price')
        close_price = data.get('close_price')
        return self._safe_percentage(close_price - yesterday_price, yesterday_price)

    def _calculate_percent_of_portfolio(self, data):
        value_minus_commission = data['performance']['value_minus_commission']
        return self._safe_percentage(
            value_minus_commission, self.value_of_securities_minus_commission
        )

    def _calculate_percent_of_total_assets(self, data):
        value_minus_commission = data['performance']['value_minus_commission']
        return self._safe_percentage(value_minus_commission, self.aum_minus_commission)

    def _calculate_percent_of_net_assets(self, data):
        value_minus_commission = data['performance']['value_minus_commission']
        return self._safe_percentage(
            value_minus_commission, self.total_nav_minus_commission
        )

    def _get_row_data_for_worksheet(self, data):
        return [
            data['name'],
            data['symbol'],
            data['total_volume'],
            data['close_price'],
            self._calculate_close_price_change_percent(data),
            data['performance']['value_minus_commission'],
            self._calculate_percent_of_portfolio(data),
            self._calculate_percent_of_total_assets(data),
            self._calculate_percent_of_net_assets(data),
            data['performance']['break_even_price'],
            data['performance']['cost'],
            data['performance']['cost_per_share'],
            data['performance']['held_security_profit'],
            data['performance']['profit_from_held_securities_percentage'],
            data['performance']['average_sold_price_since_start'],
            data['performance']['sold_volume_since_start'],
            data['performance'][
                'profit_from_sold_securities_minus_commission_since_start'
            ],
            data['performance']['sold_value_minus_commission_since_start'],
            data['performance']['today_profit'],
            data['performance']['total_profit'],
        ]

    def get_data(self):
        serializer = self.get_serializer(self.queryset, many=True)
        data = serializer.data

        price = Price()
        for item in data:
            close_price = price.get_price_of_security_for_a_date(
                item['id'], self.target_date
            )
            if close_price is None:
                logger.info(
                    f'No \'close_price\' found for security {item["symbol"]} in cache, used '
                    f'SECURITY_NOMINAL_PRICE: {Security.SECURITY_NOMINAL_PRICE} instead '
                )
                close_price = Security.SECURITY_NOMINAL_PRICE

            item['close_price'] = close_price

            yesterday_price = price.get_yesterday_price_of_security_for_a_date(
                item['id'], self.target_date
            )

            if yesterday_price is None:
                logger.info(
                    f'No \'yesterday_price\' found for security {item["symbol"]} in cache, used '
                    f'SECURITY_NOMINAL_PRICE: {Security.SECURITY_NOMINAL_PRICE} instead '
                )
                yesterday_price = Security.SECURITY_NOMINAL_PRICE
            item['yesterday_price'] = yesterday_price

        return data

    def get_serializer(self, *args, **kwargs):
        context = {'datetime': timezone.now()}
        kwargs.setdefault('context', context)
        return self.serializer_class(*args, **kwargs)

    def get_title(self):
        return str(
            _('Detailed portfolio security report to {target_date}').format(
                target_date=jalali_date(self.target_date)
            )
        )

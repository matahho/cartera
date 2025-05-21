from portfolios.api.v1.serializers.portfolio_statistics import (
    PortfolioStatisticsSerializer,
)
from django.utils.translation import gettext as _
from xtra.base_exporter import BaseExcelExporter


class StatisticsExcelExporter(BaseExcelExporter):
    serializer_class = PortfolioStatisticsSerializer
    headers = [
        'سرمایه گذاری در اوراق بهادار',
        'حساب‌های دریافتنی',
        'نقد کارگزاری‌ها',
        'جمع دارایی‌ها',
        'جاری کارگزاران',
        'سایر بدهی‌ها',
        'جمع بدهی‌ها',
        'ارزش خالص دارایی',
        'بازده از ابتدا به روش twrr',
        'بازده از ابتدا به روش mwrr',
        'سود و زیان از ابتدا',
        'بازده یک سال گذشته به روش twrr',
        'بازده یک سال گذشته به روش mwrr',
        'سود و زیان یک سال گذشته',
        'بازده یک ماه گذشته به روش twrr',
        'بازده یک ماه گذشته به روش mwrr',
        'سود و زیان یک ماه گذشته',
        'بازده روز به روش twrr',
        'بازده روز به روش mwrr',
        'سود و زیان روز',
    ]

    def get_data(self):
        instance = self.queryset[0]
        serializer = self.get_serializer(
            instance=instance,
            target_date=instance.date,
        )
        return [serializer.data]

    def _get_row_data_for_worksheet(self, data):
        return [
            data['value_of_securities_minus_commission'],
            data['value_of_receivables'],
            data['balance'],
            data['total_nav_minus_commission'],
            abs(data['balance']) if data['balance'] < 0 else 0,
            0,  # other debts
            abs(data['balance']) if data['balance'] < 0 else 0,  # debts summation
            data['total_nav_minus_commission'],
            data['twrr'],
            data['mwrr'],
            data['gain'],
            data['annual_twrr'],
            data['annual_mwrr'],
            data['annual_gain'],
            data['monthly_twrr'],
            data['monthly_mwrr'],
            data['monthly_gain'],
            data['daily_twrr'],
            data['daily_mwrr'],
            data['daily_gain'],
        ]

    def get_title(self):
        return _('Portfolio statistics export')

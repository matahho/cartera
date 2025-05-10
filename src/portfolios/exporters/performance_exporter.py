from datetime import timedelta, datetime
from django.conf import settings

from django.utils import timezone

from core.utils.jalali import jalali_date
from portfolios.api.v1.serializers.portfolio_performance import (
    PortfolioPerformanceSerializer,
)
from portfolios.exporters.base_portfolio_exporter import BasePortfolioExcelExporter
from django.utils.translation import gettext_lazy as _


class PerformanceExcelExporter(BasePortfolioExcelExporter):
    serializer_class = PortfolioPerformanceSerializer
    date_field_name = 'date'
    headers = [
        'تاریخ',
        'دارایی تحت مدیریت',
        'بازده از ابتدا به روش TWRR',
        'بازده طی دوره به روش TWRR',
        'بازده از ابتدا به روش MWRR',
        'بازده طی دوره به روش MWRR',
    ]

    def _get_row_data_for_worksheet(self, data):
        def as_percent(value):
            return f'{round(float(value) * 100, 2)}%' if value is not None else '-'

        return [
            jalali_date(datetime.strptime(data['date'], settings.DATE_STR_FORMAT)),
            data['aum'],
            as_percent(data['twrr']),
            as_percent(data['twrr_of_period']),
            as_percent(data['mwrr']),
            as_percent(data['mwrr_of_period']),
        ]

    def get_title(self):
        qs = self.get_queryset().order_by('date')
        start_date = jalali_date(qs.last().date if qs.last() else timezone.now().date())
        end_date = jalali_date(
            qs.first().date
            if qs.first()
            else timezone.now().date() - timedelta(days=365)
        )

        return _('Performance-Export-from-({end_date})-to-({start_date})').format(
            start_date=start_date,
            end_date=end_date,
        )

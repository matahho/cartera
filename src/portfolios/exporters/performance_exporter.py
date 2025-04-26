from datetime import timedelta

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
        return [
            data['date'],
            data['aum'],
            data['twrr'],
            data['twrr_of_period'],
            data['mwrr'],
            data['mwrr_of_period'],
        ]

    def get_title(self):
        qs = self.get_queryset().order_by('date')
        start_date = jalali_date(qs.last().date if qs.last() else timezone.now().date())
        end_date = jalali_date(
            qs.first().date
            if qs.first()
            else timezone.now().date() - timedelta(days=365)
        )
        return str(
            _(
                'Performance Export from({end_date}) to({start_date})'.format(
                    start_date=start_date,
                    end_date=end_date,
                )
            )
        )

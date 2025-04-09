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
        return str(
            _(
                'Portfolio performances export since {start_date} to {end_date}'.format(
                    start_date=jalali_date(self.start_date),
                    end_date=jalali_date(self.end_date),
                )
            )
        )

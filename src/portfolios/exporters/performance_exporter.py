from core.utils.jalali import jalali_date
from portfolios.api.v1.serializers.portfolio_performance import (
    PortfolioPerformanceSerializer,
)
from portfolios.exporters.base_portfolio_exporter import BasePortfolioExcelExporter
from portfolios.models import PortfolioStatistics


class PerformanceExcelExporter(BasePortfolioExcelExporter):
    serializer_class = PortfolioPerformanceSerializer
    headers = [
        'تاریخ',
        'دارایی تحت مدیریت',
        'بازده از ابتدا به روش TWRR',
        'بازده طی دوره به روش TWRR',
        'بازده از ابتدا به روش MWRR',
        'بازده طی دوره به روش MWRR',
    ]

    def get_queryset(self):
        return PortfolioStatistics.objects.filter(
            portfolio=self.portfolio,
            date__gte=self.start_date,
            date__lte=self.end_date,
        )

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
        return (
            f'گزارش بازدهی پرتفوی {self.portfolio} از تاریخ '
            f'{jalali_date(self.start_date)} تا {jalali_date(self.end_date)}'
        )

from core.utils.jalali import jalali_date
from django.utils.translation import gettext_lazy as _
from portfolios.exporters.base_portfolio_exporter import BasePortfolioExcelExporter
from receivables.api.v1.serializers import ReceivableSerializer
from receivables.models import Receivable, ReceivableTypeChoice


class ReceivableExcelExporter(BasePortfolioExcelExporter):
    serializer_class = ReceivableSerializer
    headers = [
        'نماد',
        'تاریخ',
        'نوع',
        'مبلغ واحد',
        'تعداد',
        'مبلغ',
        'تاریخ دریافت',
        'تعیین وضعیت شده',
    ]

    def get_queryset(self):
        return Receivable.objects.filter(
            portfolio=self.portfolio,
            datetime__date__gte=self.start_date,
            datetime__date__lte=self.end_date,
        )

    def _get_row_data_for_worksheet(self, data):
        return [
            data['security']['symbol'],
            data['datetime'],
            str(_(ReceivableTypeChoice(data['type']).label)),
            data['amount_per_share'],
            data['share_count'],
            data['amount'],
            data['checkout_datetime'] or '-',
            'بله' if data['is_checked_out'] else 'خیر',
        ]

    def get_title(self):
        return (
            f'گزارش حساب های دریافتنی پرتفوی {self.portfolio} از تاریخ '
            f'{jalali_date(self.start_date)} تا {jalali_date(self.end_date)}'
        )

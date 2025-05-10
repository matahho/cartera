from datetime import timedelta, datetime

from django.utils import timezone

from actions.api.v1.serializers.general_action_serializers import (
    GeneralPortfolioActionSerializer,
)
from actions.models import ActionTypeChoice
from core.utils.jalali import jalali_date, jalali_datetime
from portfolios.exporters.base_portfolio_exporter import BasePortfolioExcelExporter
from django.utils.translation import gettext_lazy as _


class ActionExcelExporter(BasePortfolioExcelExporter):
    serializer_class = GeneralPortfolioActionSerializer
    headers = [
        'نوع رویداد',
        'توضیحات',
        'تاریخ',
        'بدهکار',
        'بستانکار',
        'مانده',
    ]

    def _get_row_data_for_worksheet(self, data):
        datetime_obj = datetime.strptime(data['datetime'], '%Y-%m-%dT%H:%M:%SZ')

        return [
            str(ActionTypeChoice(data['action_type']).label),
            data['description'],
            jalali_datetime(datetime_obj),
            abs(data['balance_change']) if data['balance_change'] < 0 else 0,
            data['balance_change'] if data['balance_change'] > 0 else 0,
            data['remaining_balance'],
        ]

    def get_title(self):
        qs = self.get_queryset().order_by('datetime')
        start_date = jalali_date(
            qs.last().datetime if qs.last() else timezone.now().date()
        )
        end_date = jalali_date(
            qs.first().datetime
            if qs.first()
            else timezone.now().date() - timedelta(days=365)
        )

        return _('Portfolio-actions-export-from-({end_date})-to-({start_date})').format(
            start_date=start_date,
            end_date=end_date,
        )

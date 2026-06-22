from xtra.exporters.utils.formatters import date_str_to_jalali_date_str, format_number
from django.utils.translation import gettext
from receivables.models import ReceivableTypeChoice
from xtra.exporters.base_exporter import Column


class ReceivableDataExportMixin:
    def get_columns(self) -> list[Column]:
        return [
            Column(
                name='symbol',
                verbose_name=gettext('Symbol'),
                getter=lambda row: row['security']['symbol'],
            ),
            Column(
                name='date',
                verbose_name=gettext('Date'),
                getter=lambda row: date_str_to_jalali_date_str(row['datetime']),
            ),
            Column(
                name='type',
                verbose_name=gettext('Type'),
                getter=lambda row: str(ReceivableTypeChoice(row['type']).label),
            ),
            Column(
                name='amount_per_share',
                verbose_name=gettext('Amount Per Share'),
                formatter=format_number,
                getter=lambda row: row['amount_per_share'],
            ),
            Column(
                name='share_count',
                verbose_name=gettext('Share Count'),
                formatter=format_number,
                getter=lambda row: row['share_count'],
            ),
            Column(
                name='amount',
                verbose_name=gettext('Amount'),
                formatter=format_number,
                getter=lambda row: row['amount'],
            ),
            Column(
                name='checkout_date',
                verbose_name=gettext('Checkout Date'),
                getter=lambda row: date_str_to_jalali_date_str(
                    str(row['checkout_datetime'])
                ),
            ),
            Column(
                name='is_checked_out',
                verbose_name=gettext('Is CheckedOut'),
                getter=lambda row: (
                    gettext('Yes') if row['is_checked_out'] else gettext('No')
                ),
            ),
        ]

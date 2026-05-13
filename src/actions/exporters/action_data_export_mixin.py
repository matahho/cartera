from django.utils.translation import gettext
from actions.models import ActionTypeChoice
from xtra.exporters.utils.formatters import safe_jalali_date, format_number
from xtra.exporters.base_exporter import Column


class ActionDataExportMixin:
    def get_columns(self) -> list[Column]:
        return [
            Column(
                name='action_type',
                verbose_name=gettext('Action Type'),
                getter=lambda row: str(ActionTypeChoice(row['action_type']).label),
            ),
            Column(
                name='description',
                verbose_name=gettext('Description'),
                getter=lambda row: row['description'],
            ),
            Column(
                name='action_date',
                verbose_name=gettext('Action Date'),
                getter=lambda row: safe_jalali_date(row['datetime']),
            ),
            Column(
                name='debtor',
                verbose_name=gettext('Debtor'),
                formatter=format_number,
                getter=lambda row: (
                    abs(row['balance_change']) if row['balance_change'] < 0 else 0
                ),
            ),
            Column(
                name='creditor',
                verbose_name=gettext('Creditor'),
                formatter=format_number,
                getter=lambda row: (
                    row['balance_change'] if row['balance_change'] >= 0 else 0
                ),
            ),
            Column(
                name='remaining_balance',
                verbose_name=gettext('Remaining Balance'),
                formatter=format_number,
                getter=lambda row: row['remaining_balance'],
            ),
        ]

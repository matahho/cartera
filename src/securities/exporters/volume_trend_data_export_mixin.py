from actions.models import ActionTypeChoice
from xtra.exporters.utils.formatters import (
    format_number,
    round_and_format_number,
    format_percent,
    safe_jalali_datetime,
)
from django.utils.translation import gettext
from xtra.exporters.base_exporter import Column


class VolumeTrendDataExportMixin:
    def get_columns(self) -> list[Column]:
        return [
            Column(
                name='action_type',
                verbose_name=gettext('Action Type'),
                getter=lambda row: str(ActionTypeChoice(row['action_type']).label),
            ),
            Column(
                name='datetime',
                verbose_name=gettext('Datetime'),
                getter=lambda row: safe_jalali_datetime(row['performance']['datetime']),
            ),
            Column(
                name='volume_change',
                verbose_name=gettext('Volume Change'),
                formatter=format_number,
                getter=lambda row: row['volume_change'],
            ),
            Column(
                name='total_volume',
                verbose_name=gettext('Total Volume'),
                formatter=format_number,
                getter=lambda row: row['performance']['total_volume'],
            ),
            Column(
                name='close_price',
                verbose_name=gettext('Close Price'),
                formatter=format_number,
                getter=lambda row: row['performance']['close_price'],
            ),
            Column(
                name='value_minus_commission',
                verbose_name=gettext('Value Minus Commission'),
                formatter=round_and_format_number,
                getter=lambda row: row['performance']['value_minus_commission'],
            ),
            Column(
                name='break_even_price',
                verbose_name=gettext('Break Even Price'),
                formatter=format_number,
                getter=lambda row: row['performance']['break_even_price'],
            ),
            Column(
                name='cost',
                verbose_name=gettext('Cost'),
                formatter=format_number,
                getter=lambda row: row['performance']['cost'],
            ),
            Column(
                name='cost_per_share',
                verbose_name=gettext('Cost Per Share'),
                formatter=round_and_format_number,
                getter=lambda row: row['performance']['cost_per_share'],
            ),
            Column(
                name='held_security_profit',
                verbose_name=gettext('Held Security Profit'),
                formatter=round_and_format_number,
                getter=lambda row: row['performance']['held_security_profit'],
            ),
            Column(
                name='profit_from_held_securities_percentage',
                verbose_name=gettext('Profit From Held Securities Percentage'),
                formatter=format_percent,
                getter=lambda row: row['performance'][
                    'profit_from_held_securities_percentage'
                ],
            ),
            Column(
                name='average_sold_price',
                verbose_name=gettext('Average Sold Price'),
                formatter=format_number,
                getter=lambda row: row['performance']['average_sold_price'],
            ),
            Column(
                name='sold_volume',
                verbose_name=gettext('Sold Volume'),
                formatter=format_number,
                getter=lambda row: row['performance']['sold_volume'],
            ),
            Column(
                name='dps',
                verbose_name=gettext('DPS'),
                formatter=format_number,
                getter=lambda row: row['performance']['dps'],
            ),
            Column(
                name='profit_from_sold_securities_minus_commission_since_start',
                verbose_name=gettext(
                    'Profit From Sold Securities Minus Commission Since Start'
                ),
                formatter=format_number,
                getter=lambda row: row['performance'][
                    'profit_from_sold_securities_minus_commission_since_start'
                ],
            ),
            Column(
                name='sold_value_minus_commission',
                verbose_name=gettext('Sold Value Minus Commission'),
                formatter=format_number,
                getter=lambda row: row['performance']['sold_value_minus_commission'],
            ),
            Column(
                name='today_profit',
                verbose_name=gettext('Today Profit'),
                formatter=round_and_format_number,
                getter=lambda row: row['performance']['today_profit'],
            ),
            Column(
                name='total_profit',
                verbose_name=gettext('Total Profit'),
                formatter=round_and_format_number,
                getter=lambda row: row['performance']['total_profit'],
            ),
            Column(
                name='total_profit_percentage',
                verbose_name=gettext('Total Profit Percentage'),
                formatter=format_percent,
                getter=lambda row: row['performance']['total_profit_percentage'],
            ),
        ]

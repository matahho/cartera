from django.utils.translation import gettext

from xtra.exporters.base_exporter import Column
from xtra.exporters.utils.formatters import (
    format_number,
    round_and_format_number,
    format_percent,
    date_str_to_jalali_date_str,
)


class ValueTrendDataExportMixin:
    def get_columns(self) -> list[Column]:
        return [
            Column(
                name='date',
                verbose_name=gettext('Date'),
                getter=lambda row: date_str_to_jalali_date_str(row['date']),
            ),
            Column(
                name='total_volume',
                verbose_name=gettext('Total Volume'),
                formatter=format_number,
                getter=lambda row: row['total_volume'],
            ),
            Column(
                name='close_price',
                verbose_name=gettext('Close Price'),
                formatter=format_number,
                getter=lambda row: row['close_price'],
            ),
            Column(
                name='value_minus_commission',
                verbose_name=gettext('Value Minus Commission'),
                formatter=round_and_format_number,
                getter=lambda row: row['value_minus_commission'],
            ),
            Column(
                name='break_even_price',
                verbose_name=gettext('Break Even Price'),
                formatter=format_number,
                getter=lambda row: row['break_even_price'],
            ),
            Column(
                name='cost',
                verbose_name=gettext('Cost'),
                formatter=format_number,
                getter=lambda row: row['cost'],
            ),
            Column(
                name='sold_volume',
                verbose_name=gettext('Sold Volume'),
                formatter=format_number,
                getter=lambda row: row['sold_volume'],
            ),
            Column(
                name='cost_per_share',
                verbose_name=gettext('cost_per_share'),
                formatter=round_and_format_number,
                getter=lambda row: row['cost_per_share'],
            ),
            Column(
                name='held_security_profit',
                verbose_name=gettext('held_security_profit'),
                formatter=round_and_format_number,
                getter=lambda row: row['held_security_profit'],
            ),
            Column(
                name='profit_from_held_securities_percentage',
                verbose_name=gettext('Profit From Held Securities Percentage'),
                formatter=format_percent,
                getter=lambda row: row['profit_from_held_securities_percentage'],
            ),
            Column(
                name='average_sold_price',
                verbose_name=gettext('Average Sold Price'),
                formatter=format_number,
                getter=lambda row: row['average_sold_price'],
            ),
            Column(
                name='sold_volume',
                verbose_name=gettext('Sold Volume'),
                formatter=format_number,
                getter=lambda row: row['sold_volume'],
            ),
            Column(
                name='dps',
                verbose_name=gettext('DPS'),
                formatter=format_number,
                getter=lambda row: row['dps'],
            ),
            Column(
                name='profit_from_sold_securities_minus_commission_since_start',
                verbose_name=gettext(
                    'Profit From Sold Securities Minus Commission Since Start'
                ),
                formatter=format_number,
                getter=lambda row: row[
                    'profit_from_sold_securities_minus_commission_since_start'
                ],
            ),
            Column(
                name='sold_value_minus_commission',
                verbose_name=gettext('Sold Value Minus Commission'),
                formatter=format_number,
                getter=lambda row: row['sold_value_minus_commission'],
            ),
            Column(
                name='today_profit',
                verbose_name=gettext('Today Profit'),
                formatter=round_and_format_number,
                getter=lambda row: row['today_profit'],
            ),
            Column(
                name='total_profit',
                verbose_name=gettext('Total Profit'),
                formatter=round_and_format_number,
                getter=lambda row: row['total_profit'],
            ),
            Column(
                name='total_profit_percentage',
                verbose_name=gettext('Total Profit Percentage'),
                formatter=format_percent,
                getter=lambda row: row['total_profit_percentage'],
            ),
        ]

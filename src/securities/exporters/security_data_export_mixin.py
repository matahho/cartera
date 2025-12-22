from xtra.exporters.base_exporter import Column
from xtra.exporters.utils.formatters import (
    round_and_format_number,
    calculate_safe_percent,
    format_percent,
    format_number,
)
from django.utils.translation import gettext


class SecurityDataExportMixin:
    def get_columns(self) -> list[Column]:
        return [
            Column(
                name='symbol',
                verbose_name=gettext('Symbol'),
                getter=lambda row: row['symbol'],
            ),
            Column(
                name='total_volume',
                verbose_name=gettext('Total Volume'),
                formatter=format_number,
                getter=lambda row: row['total_volume'],
            ),
            Column(
                name='name',
                verbose_name=gettext('Name'),
                getter=lambda row: row['name'],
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
                getter=lambda row: row['performance']['value_minus_commission'],
                summable=True,
            ),
            Column(
                name='percent_of_portfolio',
                verbose_name=gettext('Percent of Portfolio'),
                formatter=format_percent,
                getter=lambda row: calculate_safe_percent(
                    row['performance']['value_minus_commission'],
                    self.value_of_securities_minus_commission,
                ),
                summable=True,
            ),
            Column(
                name='percent_of_total_assets',
                verbose_name=gettext('Percent of Total Assets'),
                formatter=format_percent,
                getter=lambda row: calculate_safe_percent(
                    row['performance']['value_minus_commission'],
                    self.aum_minus_commission,
                ),
                summable=True,
            ),
            Column(
                name='percent_of_net_assets',
                verbose_name=gettext('Percent of Net Assets'),
                formatter=format_percent,
                getter=lambda row: calculate_safe_percent(
                    row['performance']['value_minus_commission'],
                    self.total_nav_minus_commission,
                ),
                summable=True,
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
                summable=True,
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
                summable=True,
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
                name='average_sold_price_since_start',
                verbose_name=gettext('Average Sold Price Since Start'),
                formatter=format_number,
                getter=lambda row: row['performance']['average_sold_price_since_start'],
            ),
            Column(
                name='sold_volume_since_start',
                verbose_name=gettext('Sold Volume Since Start'),
                formatter=format_number,
                getter=lambda row: row['performance']['sold_volume_since_start'],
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
                summable=True,
            ),
            Column(
                name='sold_value_minus_commission_since_start',
                verbose_name=gettext('Sold Value Minus Commission Since Start'),
                formatter=format_number,
                getter=lambda row: row['performance'][
                    'sold_value_minus_commission_since_start'
                ],
                summable=True,
            ),
            Column(
                name='today_profit',
                verbose_name=gettext('Today Profit'),
                formatter=round_and_format_number,
                getter=lambda row: row['performance']['today_profit'],
                summable=True,
            ),
            Column(
                name='total_profit_since_start',
                verbose_name=gettext('Total Profit Since Start'),
                formatter=round_and_format_number,
                getter=lambda row: row['performance']['total_profit_since_start'],
                summable=True,
            ),
        ]

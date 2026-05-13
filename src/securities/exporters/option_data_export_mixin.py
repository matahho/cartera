from xtra.exporters.utils.formatters import (
    round_and_format_number,
    calculate_safe_percent,
    format_percent,
    format_number,
)
from django.utils.translation import gettext
from securities.models.option_details import OptionTypeChoices
from core.utils.jalali import jalali_date
from xtra.exporters.base_exporter import Column


class OptionDataExportMixin:
    def get_columns(self) -> list[Column]:
        return [
            Column(
                name='symbol',
                verbose_name=gettext('Symbol'),
                getter=lambda row: row['symbol'],
            ),
            Column(
                name='name',
                verbose_name=gettext('Name'),
                getter=lambda row: row['name'],
            ),
            Column(
                name='option_type',
                verbose_name=gettext('Option Type'),
                getter=lambda row: str(OptionTypeChoices(row['option_type']).label),
            ),
            Column(
                name='volume',
                verbose_name=gettext('Volume'),
                formatter=format_number,
                getter=lambda row: row['volume'],
            ),
            Column(
                name='cost',
                verbose_name=gettext('Cost'),
                formatter=format_number,
                getter=lambda row: row['cost'],
                summable=True,
            ),
            Column(
                name='value',
                verbose_name=gettext('Current Value'),
                formatter=format_number,
                getter=lambda row: row['value'],
                summable=True,
            ),
            Column(
                name='percent_of_portfolio',
                verbose_name=gettext('Percent of Portfolio'),
                formatter=format_percent,
                getter=lambda row: calculate_safe_percent(
                    row['cost'], self.value_of_stocks_minus_commission
                ),
                summable=True,
            ),
            Column(
                name='percent_of_total_assets',
                verbose_name=gettext('Percent of Total Assets'),
                formatter=format_percent,
                getter=lambda row: calculate_safe_percent(
                    row['cost'], self.aum_minus_commission
                ),
                summable=True,
            ),
            Column(
                name='percent_of_net_assets',
                verbose_name=gettext('Percent of Net Assets'),
                formatter=format_percent,
                getter=lambda row: calculate_safe_percent(
                    row['cost'], self.total_nav_minus_commission
                ),
                summable=True,
            ),
            Column(
                name='close_price',
                verbose_name=gettext('Close Price'),
                formatter=format_number,
                getter=lambda row: row.get('close_price'),
            ),
            Column(
                name='cost_per_share',
                verbose_name=gettext('Cost Per Share'),
                formatter=round_and_format_number,
                getter=lambda row: row['cost_per_share'],
            ),
            Column(
                name='strike_price',
                verbose_name=gettext('Strike Price'),
                formatter=format_number,
                getter=lambda row: row['strike_price'],
            ),
            Column(
                name='expiration_date',
                verbose_name=gettext('Expiration Date'),
                getter=lambda row: (
                    jalali_date(row['expiration_date'])
                    if row['expiration_date']
                    else '-'
                ),
            ),
        ]

from xtra.exporters.utils.formatters import (
    format_percent,
    format_number,
    as_percent,
)
from xtra.exporters.base_exporter import Column
from django.utils.translation import gettext


class StatisticsDataExportMixin:
    def get_columns(self) -> list[Column]:
        return [
            Column(
                name='value_of_securities_minus_commission',
                verbose_name=gettext('Value Of Securities Minus Commission'),
                formatter=format_number,
                getter=lambda row: row['value_of_securities_minus_commission'],
            ),
            Column(
                name='broker_current_balance',
                verbose_name=gettext('Broker Current Balance'),
                formatter=format_number,
                getter=lambda row: abs(row['balance']),
            ),
            Column(
                name='value_of_receivables',
                verbose_name=gettext('Value Of Receivables'),
                formatter=format_number,
                getter=lambda row: row['value_of_receivables'],
            ),
            Column(
                name='other_debt',
                verbose_name=gettext('Other Debt'),
                getter=lambda row: 0,
            ),
            Column(
                name='brokerage_cash',
                verbose_name=gettext('Brokerage Cash'),
                formatter=format_number,
                getter=lambda row: abs(row['balance']) if row['balance'] > 0 else 0,
            ),
            Column(
                name='total_debt',
                verbose_name=gettext('Total Debt'),
                formatter=format_number,
                getter=lambda row: abs(row['balance']),
            ),
            Column(
                name='aum_minus_commission',
                verbose_name=gettext('AUM Minus Commission'),
                formatter=format_number,
                getter=lambda row: row['aum_minus_commission'],
            ),
            Column(
                name='total_nav_minus_commission',
                verbose_name=gettext('Total Nav Minus Commission'),
                formatter=format_number,
                getter=lambda row: row['total_nav_minus_commission'],
            ),
            Column(
                name='twrr',
                verbose_name=gettext('TWRR'),
                formatter=format_percent,
                getter=lambda row: as_percent(row['twrr']),
            ),
            Column(
                name='mwrr',
                verbose_name=gettext('MWRR'),
                formatter=format_percent,
                getter=lambda row: as_percent(row['mwrr']),
            ),
            Column(
                name='gain',
                verbose_name=gettext('Gain'),
                formatter=format_number,
                getter=lambda row: row['gain'],
            ),
            Column(
                name='annual_twrr',
                verbose_name=gettext('Annual TWRR'),
                formatter=format_percent,
                getter=lambda row: as_percent(row['annual_twrr']),
            ),
            Column(
                name='annual_mwrr',
                verbose_name=gettext('Annual MWRR'),
                formatter=format_percent,
                getter=lambda row: as_percent(row['annual_mwrr']),
            ),
            Column(
                name='annual_gain',
                verbose_name=gettext('Annual Gain'),
                formatter=format_number,
                getter=lambda row: row['annual_gain'],
            ),
            Column(
                name='monthly_twrr',
                verbose_name=gettext('Monthly TWRR'),
                formatter=format_percent,
                getter=lambda row: as_percent(row['monthly_twrr']),
            ),
            Column(
                name='monthly_mwrr',
                verbose_name=gettext('Monthly MWRR'),
                formatter=format_percent,
                getter=lambda row: as_percent(row['monthly_mwrr']),
            ),
            Column(
                name='monthly_gain',
                verbose_name=gettext('Monthly Gain'),
                formatter=format_number,
                getter=lambda row: row['monthly_gain'],
            ),
            Column(
                name='daily_twrr',
                verbose_name=gettext('Daily TWRR'),
                formatter=format_percent,
                getter=lambda row: as_percent(row['daily_twrr']),
            ),
            Column(
                name='daily_mwrr',
                verbose_name=gettext('Daily MWRR'),
                formatter=format_percent,
                getter=lambda row: as_percent(row['daily_mwrr']),
            ),
            Column(
                name='daily_gain',
                verbose_name=gettext('Daily Gain'),
                formatter=format_number,
                getter=lambda row: row['daily_gain'],
            ),
        ]

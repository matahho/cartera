from xtra.exporters.utils.formatters import (
    round_and_format_number,
    format_percent,
    safe_jalali_date,
    format_number,
    as_percent,
)
from django.utils.translation import gettext
from xtra.exporters.base_exporter import Column


class PerformanceDataExportMixin:
    def get_columns(self) -> list[Column]:
        return [
            Column(
                name='date',
                verbose_name=gettext('Date'),
                getter=lambda row: safe_jalali_date(row['date']),
            ),
            Column(
                name='aum',
                verbose_name=gettext('AUM'),
                formatter=round_and_format_number,
                getter=lambda row: row['aum'],
            ),
            Column(
                name='average_capital',
                verbose_name=gettext('Average Capital'),
                formatter=format_number,
                getter=lambda row: row['average_capital'],
            ),
            Column(
                name='twrr',
                verbose_name=gettext('TWRR'),
                formatter=format_percent,
                getter=lambda row: as_percent(row['twrr']),
            ),
            Column(
                name='twrr_of_period',
                verbose_name=gettext('TWRR Of Period'),
                formatter=format_percent,
                getter=lambda row: as_percent(row['twrr_of_period']),
            ),
            Column(
                name='mwrr',
                verbose_name=gettext('MWRR'),
                formatter=format_percent,
                getter=lambda row: as_percent(row['mwrr']),
            ),
            Column(
                name='mwrr_of_period',
                verbose_name=gettext('MWRR Of Period'),
                formatter=format_percent,
                getter=lambda row: as_percent(row['mwrr_of_period']),
            ),
            Column(
                name='market_overall_index_return',
                verbose_name=gettext('Market Overall Index Return'),
                formatter=format_percent,
                getter=lambda row: as_percent(row['market_overall_index_return']),
            ),
            Column(
                name='market_enigma_indicator_return',
                verbose_name=gettext('Market Enigma Indicator Return'),
                formatter=format_percent,
                getter=lambda row: as_percent(row['market_enigma_indicator_return']),
            ),
            Column(
                name='market_equal_weighted_index_return',
                verbose_name=gettext('Market Equal Weighted Index Return'),
                formatter=format_percent,
                getter=lambda row: as_percent(
                    row['market_equal_weighted_index_return']
                ),
            ),
            Column(
                name='market_free_float_indicator_return',
                verbose_name=gettext('Market Free Float Indicator Return'),
                formatter=format_percent,
                getter=lambda row: as_percent(
                    row['market_free_float_indicator_return']
                ),
            ),
            Column(
                name='market_no_duplicate_indicator_return',
                verbose_name=gettext('Market No Duplicate Indicator Return'),
                formatter=format_percent,
                getter=lambda row: as_percent(
                    row['market_no_duplicate_indicator_return']
                ),
            ),
            Column(
                name='free_usd_return',
                verbose_name=gettext('Free USD Return'),
                formatter=format_percent,
                getter=lambda row: as_percent(row['free_usd_return']),
            ),
            Column(
                name='nima_usd_return',
                verbose_name=gettext('Nima USD Return'),
                formatter=format_percent,
                getter=lambda row: as_percent(row['nima_usd_return']),
            ),
            Column(
                name='bahar_azadi_coin_return',
                verbose_name=gettext('Bahar Azadi Coin Return'),
                formatter=format_percent,
                getter=lambda row: as_percent(row['bahar_azadi_coin_return']),
            ),
        ]

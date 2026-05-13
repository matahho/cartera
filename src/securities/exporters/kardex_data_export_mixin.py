from xtra.exporters.utils.formatters import (
    format_number,
)
from django.utils.translation import gettext
from xtra.exporters.base_exporter import Column


class KardexDataExportMixin:
    def get_columns(self) -> list[Column]:
        return [
            Column(
                name='symbol',
                verbose_name=gettext('Symbol'),
                getter=lambda row: row['security']['symbol'],
            ),
            Column(
                name='start_volume',
                verbose_name=gettext('Start Volume'),
                formatter=format_number,
                getter=lambda row: row['start_volume'],
            ),
            Column(
                name='start_cost',
                verbose_name=gettext('Start Cost'),
                formatter=format_number,
                getter=lambda row: row['start_cost'],
            ),
            Column(
                name='start_gross_value',
                verbose_name=gettext('Start Gross Value'),
                formatter=format_number,
                getter=lambda row: row['start_gross_value'],
            ),
            Column(
                name='start_net_value',
                verbose_name=gettext('Start Net Value'),
                formatter=format_number,
                getter=lambda row: row['start_net_value'],
            ),
            Column(
                name='start_dps',
                verbose_name=gettext('Start DPS'),
                formatter=format_number,
                getter=lambda row: row['start_dps'],
            ),
            Column(
                name='bought_volume',
                verbose_name=gettext('Bought Volume'),
                formatter=format_number,
                getter=lambda row: row['bought_volume'],
            ),
            Column(
                name='bought_value',
                verbose_name=gettext('Bought Value'),
                formatter=format_number,
                getter=lambda row: row['bought_value'],
            ),
            Column(
                name='sold_volume',
                verbose_name=gettext('Sold Volume'),
                formatter=format_number,
                getter=lambda row: row['sold_volume'],
            ),
            Column(
                name='sold_value',
                verbose_name=gettext('Sold Value'),
                formatter=format_number,
                getter=lambda row: row['sold_value'],
            ),
            Column(
                name='sold_cost',
                verbose_name=gettext('Sold Cost'),
                formatter=format_number,
                getter=lambda row: row['sold_cost'],
            ),
            Column(
                name='bonus_shares',
                verbose_name=gettext('Bonus Shares'),
                formatter=format_number,
                getter=lambda row: row['bonus_shares'],
            ),
            Column(
                name='received_stock_rights',
                verbose_name=gettext('Received Stock Rights'),
                formatter=format_number,
                getter=lambda row: row['received_stock_rights'],
            ),
            Column(
                name='bought_stock_rights',
                verbose_name=gettext('Bought Stock Rights'),
                formatter=format_number,
                getter=lambda row: row['bought_stock_rights'],
            ),
            Column(
                name='dps',
                verbose_name=gettext('DPS'),
                formatter=format_number,
                getter=lambda row: row['dps'],
            ),
            Column(
                name='checked_out_dps',
                verbose_name=gettext('Checked Out DPS'),
                formatter=format_number,
                getter=lambda row: row['checked_out_dps'],
            ),
            Column(
                name='unrealized_pnl',
                verbose_name=gettext('Unrealized PNL'),
                formatter=format_number,
                getter=lambda row: row['unrealized_pnl'],
            ),
            Column(
                name='sale_net_pnl',
                verbose_name=gettext('Sale Net PNL'),
                formatter=format_number,
                getter=lambda row: row['sale_net_pnl'],
            ),
            Column(
                name='realized_pnl',
                verbose_name=gettext('Realized PNL'),
                formatter=format_number,
                getter=lambda row: row['realized_pnl'],
            ),
            Column(
                name='unrealized_pnl',
                verbose_name=gettext('Unrealized PNL'),
                formatter=format_number,
                getter=lambda row: row['unrealized_pnl'],
            ),
            Column(
                name='total_pnl',
                verbose_name=gettext('Total PNL'),
                formatter=format_number,
                getter=lambda row: row['total_pnl'],
            ),
            Column(
                name='end_volume',
                verbose_name=gettext('End Volume'),
                formatter=format_number,
                getter=lambda row: row['end_volume'],
            ),
            Column(
                name='end_cost',
                verbose_name=gettext('End Cost'),
                formatter=format_number,
                getter=lambda row: row['end_cost'],
            ),
            Column(
                name='end_gross_value',
                verbose_name=gettext('End Gross Value'),
                formatter=format_number,
                getter=lambda row: row['end_gross_value'],
            ),
            Column(
                name='end_net_value',
                verbose_name=gettext('End Net Value'),
                formatter=format_number,
                getter=lambda row: row['end_net_value'],
            ),
            Column(
                name='end_break_even_price',
                verbose_name=gettext('End Break Even Price'),
                formatter=format_number,
                getter=lambda row: row['end_break_even_price'],
            ),
        ]

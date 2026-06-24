from actions.models import ActionTypeChoice
from securities.models.market_change_log import MarketChoice
from securities.models.security import SecurityTypeChoices
from xtra.exporters.utils.formatters import (
    format_number,
    date_str_to_jalali_date_str,
)
from django.utils.translation import gettext
from xtra.exporters.base_exporter import Column


class PTDTadesDataExportMixin:
    def get_columns(self) -> list[Column]:
        return [
            Column(
                name='symbol',
                verbose_name=gettext('Symbol'),
                getter=lambda row: row['symbol'],
            ),
            Column(
                name='action_type',
                verbose_name=gettext('Action Type'),
                getter=lambda row: str(ActionTypeChoice(row['action_type']).label),
            ),
            Column(
                name='security_name',
                verbose_name=gettext('Security Name'),
                getter=lambda row: row['security_name'],
            ),
            Column(
                name='broker_name',
                verbose_name=gettext('Broker Name'),
                getter=lambda row: row['broker_name'],
            ),
            Column(
                name='cost_before_sale',
                verbose_name=gettext('Cost Before Sale'),
                formatter=format_number,
                getter=lambda row: row['cost_before_sale'],
            ),
            Column(
                name='net_pnl',
                verbose_name=gettext('Net PNL'),
                formatter=format_number,
                getter=lambda row: row['net_pnl'],
            ),
            Column(
                name='gross_pnl',
                verbose_name=gettext('Gross PNL'),
                formatter=format_number,
                getter=lambda row: row['gross_pnl'],
            ),
            Column(
                name='jalali_date',
                verbose_name=gettext('Date'),
                getter=lambda row: date_str_to_jalali_date_str(row['datetime']),
            ),
            Column(
                name='security_type',
                verbose_name=gettext('Security Type'),
                getter=lambda row: str(SecurityTypeChoices(row['security_type']).label),
            ),
            Column(
                name='trading_market_name',
                verbose_name=gettext('Trading Market Name'),
                getter=lambda row: str(MarketChoice(row['trading_market_name']).label),
            ),
            Column(
                name='industry_name',
                verbose_name=gettext('Industry Name'),
                getter=lambda row: row['industry_name'],
            ),
            Column(
                name='volume',
                verbose_name=gettext('Trade Volume'),
                formatter=format_number,
                getter=lambda row: row['volume'],
            ),
            Column(
                name='broker_fee',
                verbose_name=gettext('Broker Fee'),
                formatter=format_number,
                getter=lambda row: row['broker_fee'],
            ),
            Column(
                name='exchange_fee',
                verbose_name=gettext('Exchange Fee'),
                formatter=format_number,
                getter=lambda row: row['exchange_fee'],
            ),
            Column(
                name='tax_fee',
                verbose_name=gettext('Tax Fee'),
                formatter=format_number,
                getter=lambda row: row['tax_fee'],
            ),
            Column(
                name='total_fee',
                verbose_name=gettext('Total Fee'),
                formatter=format_number,
                getter=lambda row: row['total_fee'],
            ),
            Column(
                name='cashback_amount',
                verbose_name=gettext('Cashback'),
                formatter=format_number,
                getter=lambda row: row['cashback_amount'],
            ),
            Column(
                name='net_value',
                verbose_name=gettext('Net Value'),
                formatter=format_number,
                getter=lambda row: row['net_value'],
            ),
            Column(
                name='gross_value',
                verbose_name=gettext('Gross Value'),
                formatter=format_number,
                getter=lambda row: row['gross_value'],
            ),
            Column(
                name='gross_average_value',
                verbose_name=gettext('Gross Average Value'),
                formatter=format_number,
                getter=lambda row: row['gross_average_value'],
            ),
            Column(
                name='net_average_value',
                verbose_name=gettext('Net Average Value'),
                formatter=format_number,
                getter=lambda row: row['net_average_value'],
            ),
        ]

from django.db import models
from django.utils.translation import gettext_lazy as _
from model_utils.models import TimeStampedModel

from actions.models import TradeTypeChoices
from securities.exceptions import NegativeTradeValue
from securities.models.fund_details import FundTypeChoices
from securities.models.market_change_log import MarketChoice
from securities.models.security import SecurityTypeChoices


class CommodityMarketCommodityChoices(models.TextChoices):
    NON_GOLD_COIN_COMMODITY = ('non_gold_coin_commodity', _('None Gold Coin Commodity'))
    GOLD_COIN_COMMODITY = ('gold_coin_commodity', _('Gold Coin Commodity'))


class EnergyMarketCommodityChoices(models.TextChoices):
    NORMAL_ENERGY_COMMODITY = ('normal_energy', _('Normal Energy Commodity'))
    CAPACITY_ENERGY_COMMODITY = ('capacity_energy', _('Capacity Energy Commodity'))


underwrite_asset_type = ('underwrite', _('Underwrite'))

CommissionChoices = [
    *SecurityTypeChoices.choices,
    *FundTypeChoices.choices,
    *CommodityMarketCommodityChoices.choices,
    *EnergyMarketCommodityChoices.choices,
    underwrite_asset_type,
]


class TradeCommission(TimeStampedModel):
    commission_rate_fields = [
        'brokers',
        'bourse_retail_trades',
        'central_depository',
        'IT_management',
        'bourse_supervision',
    ]
    trade_type = models.CharField(
        _('Trade Type'),
        choices=TradeTypeChoices.choices,
        max_length=30,
    )
    trade_market = models.CharField(_('Trade Market'), choices=MarketChoice.choices)
    start_date = models.DateField(_('Start Exercise Date'))
    asset_type = models.CharField(
        _('Asset Type'),
        choices=CommissionChoices,
        max_length=30,
    )

    brokers_rate = models.DecimalField(
        _('Brokers Rate'), max_digits=12, decimal_places=10
    )
    brokers_cap = models.BigIntegerField(
        _('Brokers Commission Cap'),
        help_text=_(
            'You can use comma for ease of use, commas are ignored while saving'
        ),
    )

    bourse_retail_trades_rate = models.DecimalField(
        'Bourse Retail Trades Rate', max_digits=12, decimal_places=10
    )
    bourse_retail_trades_cap = models.BigIntegerField(
        'Bourse Retail Trades Commission Cap',
        help_text=_(
            'You can use comma for ease of use, commas are ignored while saving'
        ),
    )

    central_depository_rate = models.DecimalField(
        _('Central Depository Rate'), max_digits=12, decimal_places=10
    )
    central_depository_cap = models.BigIntegerField(
        _('Central Depository Commission Cap'),
        help_text=_(
            'You can use comma for ease of use, commas are ignored while saving'
        ),
    )

    IT_management_rate = models.DecimalField(
        _('IT Management Rate'), max_digits=12, decimal_places=10
    )
    IT_management_cap = models.BigIntegerField(
        _('IT Management Commission Cap'),
        help_text=_(
            'You can use comma for ease of use, commas are ignored while saving'
        ),
    )

    bourse_supervision_rate = models.DecimalField(
        _('Bourse Supervision Rate'), max_digits=12, decimal_places=10
    )
    bourse_supervision_cap = models.BigIntegerField(
        _('Bourse Supervision Commission Cap'),
        help_text=_(
            'You can use comma for ease of use, commas are ignored while saving'
        ),
    )

    tax_rate = models.DecimalField(_('Tax Rate'), max_digits=12, decimal_places=10)

    def get_total_commission_amount(
        self, trade_total_value, today_trade_value_before_this_trade
    ):
        total_commission = 0
        if trade_total_value < 0 or today_trade_value_before_this_trade < 0:
            raise NegativeTradeValue

        for rate, cap in self._get_rate_and_caps():
            today_sub_commission_before_this_trade = (
                today_trade_value_before_this_trade * rate
            )
            this_trade_sub_commission = trade_total_value * rate
            if this_trade_sub_commission + today_sub_commission_before_this_trade > cap:
                this_trade_sub_commission = max(
                    cap - today_sub_commission_before_this_trade, 0
                )
            total_commission += this_trade_sub_commission

        total_commission += trade_total_value * self.tax_rate
        return int(total_commission)

    def get_total_rate(self):
        return float(sum(rate for rate, _ in self._get_rate_and_caps()) + self.tax_rate)

    def _get_rate_and_caps(self):
        return [
            (getattr(self, f'{item}_rate'), getattr(self, f'{item}_cap'))
            for item in self.commission_rate_fields
        ]

    def save(self, *args, **kwargs):
        self.full_clean()
        super().save(*args, **kwargs)

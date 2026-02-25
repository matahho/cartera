from django.db import models
from django.utils.translation import gettext_lazy as _
from model_utils.models import TimeStampedModel

from actions.models import TradeTypeChoices
from commissions.models.commission_rate_model_mixin import CommissionRateAbstractModel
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

COMMISSION_FIELDS = [
    'brokers',
    'bourse_retail_trades',
    'central_depository',
    'IT_management',
    'bourse_supervision',
    'rayan',
]


class TradeCommission(TimeStampedModel, CommissionRateAbstractModel):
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

    brokers_cap = models.BigIntegerField(
        _('Brokers Commission Cap'),
        help_text=_(
            'You can use comma for ease of use, commas are ignored while saving'
        ),
    )

    bourse_retail_trades_cap = models.BigIntegerField(
        'Bourse Retail Trades Commission Cap',
        help_text=_(
            'You can use comma for ease of use, commas are ignored while saving'
        ),
    )

    central_depository_cap = models.BigIntegerField(
        _('Central Depository Commission Cap'),
        help_text=_(
            'You can use comma for ease of use, commas are ignored while saving'
        ),
    )

    IT_management_cap = models.BigIntegerField(
        _('IT Management Commission Cap'),
        help_text=_(
            'You can use comma for ease of use, commas are ignored while saving'
        ),
    )

    bourse_supervision_cap = models.BigIntegerField(
        _('Bourse Supervision Commission Cap'),
        help_text=_(
            'You can use comma for ease of use, commas are ignored while saving'
        ),
    )

    rayan_cap = models.BigIntegerField(
        _('Rayan Cap'),
        help_text=_(
            'You can use comma for ease of use, commas are ignored while saving'
        ),
    )

    def get_total_rate(self):
        return float(sum(rate for rate, _ in self._get_rate_and_caps()) + self.tax_rate)

    def _get_rate_and_caps(self):
        return [
            (getattr(self, f'{item}_rate'), getattr(self, f'{item}_cap'))
            for item in COMMISSION_FIELDS
        ]

    def save(self, *args, **kwargs):
        self.full_clean()
        super().save(*args, **kwargs)

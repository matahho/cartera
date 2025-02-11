from django.db import models
from django.utils.translation import gettext_lazy as _
from model_utils.models import TimeStampedModel


class FundTypeChoices(models.TextChoices):
    FIXED_INCOME_FUND = ('fixed_income_fund', _('Fixed income fund'))
    COMMODITY_FUND = (
        'exchange_traded_commodity',
        _('Commodity fund'),
    )
    MUTUAL_FUND = ('mutual_fund', _('Mutual fund'))
    MIXED_FUND = ('mixed_fund', _('Mixed fund'))
    MARKET_MAKING_FUND = ('market_making_fund', _('Market making fund'))
    VENTURE_CAPITAL_FUND = ('venture_capital_fund', _('Venture capital fund'))
    PROJECT_FINANCE_FUND = ('project_finance_fund', _('Project finance fund'))
    LAND_AND_CONSTRUCTION_FUND = (
        'land_and_construction_fund',
        _('Land and construction fund'),
    )
    PRIVATE_EQUITY_FUND = ('private_equity_fund', _('Private equity fund'))
    FUND_OF_FUND = ('fund_of_fund', _('Fund of fund'))
    REAL_ESTATE_FUND = ('real_estate_fund', _('Real estate fund'))
    SECTORAL_EQUITY_FUND = ('sectoral_equity_fund', _('Sectoral equity fund'))
    LEVERAGED_EQUITY_FUND = ('leveraged_equity_fund', _('Leveraged equity fund'))
    INDEX_EQUITY_FUND = ('index_equity_fund', _('Index equity fund'))
    PRINCIPAL_GUARANTEED_FUND = (
        'principal_guaranteed_fund',
        _('Principal guaranteed fund'),
    )
    SUPPLEMENTARY_RETIREMENT_FUND = (
        'supplementary_retirement_fund',
        _('Supplementary retirement fund'),
    )


class FundDetail(TimeStampedModel):
    security = models.OneToOneField(
        'securities.Security', on_delete=models.CASCADE, related_name='fund_detail'
    )
    fund_type = models.CharField(max_length=30, choices=FundTypeChoices.choices)

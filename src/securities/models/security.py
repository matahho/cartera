from django.db import models
from django.utils.translation import gettext_lazy as _
from model_utils.models import TimeStampedModel


class SecurityTypeChoices(models.TextChoices):
    STOCK = ('stock', _('Stock'))
    OUT_OF_EXCHANGE_STOCK = ('out_of_exchange_stock', _('Out of exchange stock'))
    BOND = ('bond', _('Bond'))
    OPTION = ('option', _('Option'))
    FUND = ('fund', _('Fund'))
    FUTURE = ('future', _('Future'))
    COMMODITY = ('commodity', _('Commodity'))
    LOAN = ('loan', _('Loan'))
    INTANGIBLE = ('intangible', _('Intangible'))
    STOCK_RIGHT = ('stock_right', _('Stock right'))
    OUT_OF_EXCHANGE_FUND = ('out_of_exchange_fund', _('Out of exchange fund'))
    INSURER_OPTION = ('insurer_option', _('Insurer option'))


OPTION_TYPES = (SecurityTypeChoices.OPTION, SecurityTypeChoices.INSURER_OPTION)


class Security(TimeStampedModel):
    STOCK_SALE_DEFAULT_COMMISSION_RATE = 0.0088
    SECURITY_NOMINAL_PRICE = 1_000
    name = models.CharField(max_length=256)
    symbol = models.CharField(max_length=256)
    security_type = models.CharField(
        _('Security Type'),
        choices=SecurityTypeChoices.choices,
        max_length=30,
    )
    industry_code = models.CharField(
        max_length=100, null=True, blank=True, default=None
    )
    enigma_id = models.CharField(max_length=256)
    symbol_12chars = models.CharField(
        _('ISIN Sherkat'), max_length=12, null=True, blank=True, default=None
    )

    objects = models.Manager()

    def __str__(self):
        return f'{self.name} ({self.symbol})'

    class Meta:
        verbose_name = 'securities'
        verbose_name_plural = 'securities'
        ordering = ['id']
        constraints = (
            models.UniqueConstraint(
                fields=['enigma_id'], name='enigma_id_unique_constraint'
            ),
        )

    def save(self, *args, **kwargs):
        self.full_clean()
        return super().save(*args, **kwargs)

    def get_industry_name(self):
        from securities.models.industry import Industry

        try:
            industry = Industry.objects.get(industry_code=self.industry_code)
            return industry.name
        except Industry.DoesNotExist:
            return 'سایر'

from django.db import models
from django.utils.translation import gettext_lazy as _
from model_utils.models import TimeStampedModel


class MarketChoice(models.TextChoices):
    BOURSE = ('bourse', _('Bourse'))
    FARA_BOURSE = ('fara_bourse', _('Fara Bourse'))
    COMMODITY = ('commodity', _('Commodity'))
    ENERGY = ('energy', _('Energy'))
    DERIVATIVE = ('derivative', _('Derivative'))


class SecurityMarketChangeLog(TimeStampedModel):
    security = models.ForeignKey(
        'securities.Security',
        on_delete=models.CASCADE,
        verbose_name=_('Security'),
        related_name='market_change_logs',
    )
    date = models.DateField(
        _('Date'),
    )
    active_market = models.CharField(_('Active Market'), choices=MarketChoice.choices)

    def save(self, *args, **kwargs):
        self.full_clean()
        super().save(*args, **kwargs)

    class Meta:
        constraints = (
            models.UniqueConstraint(
                fields=('security', 'date'),
                name='security_market_change_log_unique_constraint',
            ),
        )

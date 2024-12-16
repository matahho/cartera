from django.db import models
from actions.models import BaseAction, ActionTypeChoice
from actions.underwrites.exception import UnderwriteConversionAlreadyExistsError
from securities.models import Security, SecurityChange
from django.utils.translation import gettext_lazy as _


class UnderwriteConversion(BaseAction):
    underwrite_security = models.ForeignKey(
        Security,
        verbose_name=_('Underwrite Security'),
        on_delete=models.PROTECT,
        related_name='+',
    )

    underlying_asset = models.ForeignKey(
        Security,
        verbose_name='Original Security',
        on_delete=models.PROTECT,
        related_name='+',
    )
    volume = models.PositiveBigIntegerField(_('Volume'))

    def _apply_changes(self):
        SecurityChange.objects.create(
            security=self.underwrite_security,
            volume_change=self.volume * -1,
            portfolio=self.portfolio,
            action=self,
            datetime=self.datetime,
        )
        SecurityChange.objects.create(
            security=self.underlying_asset,
            volume_change=self.volume,
            portfolio=self.portfolio,
            action=self,
            datetime=self.datetime,
        )

    def _set_type(self):
        self.action_type = ActionTypeChoice.UNDERWRITE_CONVERSION

    def get_converted_value(self):
        return self.volume * Security.SECURITY_NOMINAL_PRICE

    def clean(self):
        if UnderwriteConversion.objects.filter(
            portfolio=self.portfolio, underwrite_security=self.underwrite_security
        ).exists():
            raise UnderwriteConversionAlreadyExistsError

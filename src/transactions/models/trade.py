import operator

from compositefk.fields import CompositeForeignKey
from django.db import models, transaction
from django.utils.translation import gettext_lazy as _
from django.core.exceptions import ValidationError
from django.core.validators import MinValueValidator

from securities.models import Security
from transactions.models import Transaction
from portfolio.models import PortfolioItem


class Trade(Transaction):
    class TradeChoices(models.TextChoices):
        BUY = 'B', _('Buy')
        SELL = 'S', _('Sell')

        def operator(self):
            if self.name == 'BUY':
                return operator.pos
            elif self.name == 'SELL':
                return operator.neg

    transaction_type = models.CharField(max_length=1, choices=TradeChoices.choices)

    price = models.FloatField(validators=[MinValueValidator(0)])
    volume = models.IntegerField()

    security_id = models.IntegerField()
    security = CompositeForeignKey(
        Security,
        on_delete=models.CASCADE,
        related_name='Trade',
        to_fields={'id': 'security_id'},
    )

    def __str__(self):
        return f'{self.get_transaction_type_display()}_{self.security} (volume:{self.volume}, price:{self.price})'

    @property
    def operator(self):
        return self.TradeChoices(self.transaction_type).operator()

    @property
    def value(self):
        return self.price * self.volume

    @property
    def _old_value(self):
        if getattr(self, '_old_values'):
            return self._old_values['volume'] * self._old_values['price']

    def _update_portfolio(self, value):
        self.portfolio.change_balance(-value)
        self.portfolio.save()

    def _update_portfolio_item_on_save(self):
        """Update portfolio object's volume and is_sold switch or create the object after a trade transaction saved"""
        portfolio_item = self.portfolio.portfolio_items.not_sold(
            security=self.security
        ).first()
        if not portfolio_item:
            if self.transaction_type == Trade.TradeChoices.BUY:
                portfolio_item = PortfolioItem.objects.create(
                    security_id=self.security.id,
                    volume=self.volume,
                    portfolio=self.portfolio,
                )
                changed_volume = portfolio_item.volume
            else:
                raise ValidationError(_('You cannot sell a not owned security'))
        else:
            changed_volume = portfolio_item.change_volume(self.volume)
            if changed_volume == 0:
                portfolio_item.activate_is_sold()

            portfolio_item.save()

        value = self.value

        return changed_volume, value

    def _update_portfolio_item_on_delete(self, update=False):
        """Update portfolio object's volume and is_sold switch or delete the object after a trade transaction deleted"""
        value = self.value
        volume = self.volume
        if update:
            value = self._old_value
            volume = self._old_values['volume']

        portfolio_item = self.portfolio.portfolio_items.not_sold(
            security=self.security
        ).first()
        if not portfolio_item:
            if self.transaction_type == Trade.TradeChoices.BUY:
                raise ValidationError(_('No active item exist'))
            else:
                sold_portfolio_item = self.portfolio.portfolio_items.filter(
                    security_id=self.security_id, is_sold=True
                ).first()
                if not sold_portfolio_item:
                    raise ValidationError(_('No sold item exists'))
                changed_volume = sold_portfolio_item.change_volume(volume)
                sold_portfolio_item.deactivate_is_sold()
                sold_portfolio_item.save()
        else:
            changed_volume = portfolio_item.change_volume(-1 * volume)

            if changed_volume == 0:
                portfolio_item.delete()
            elif changed_volume < 0:
                raise ValidationError(
                    _(
                        'You cannot delete this buy transaction, hint: delete sells first'
                    )
                )
            else:
                portfolio_item.save()

        value = -1 * value

        return changed_volume, value

    def save(self, *args, **kwargs):
        with transaction.atomic():
            volume_delete, value_delete = 0, 0
            self.volume = self.operator(abs(self.volume))
            if self.pk:
                (
                    volume_delete,
                    value_delete,
                ) = self._update_portfolio_item_on_delete(update=True)
            volume_save, value_save = self._update_portfolio_item_on_save()

            self._update_portfolio(value_save + value_delete)

            if volume_save + volume_delete < 0:
                raise ValidationError(_('You cannot sell more than owned volume'))

            super().save(*args, **kwargs)

    def delete(self, using=None, keep_parents=False):
        with transaction.atomic():
            volume, value = self._update_portfolio_item_on_delete()
            self._update_portfolio(value)

            super().delete(using, keep_parents)

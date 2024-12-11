import uuid

from django.db import models
from django.db.models.functions import Lower
from django.utils.translation import gettext_lazy as _
from model_utils.models import TimeStampedModel

from accounts.models import User


class PortfolioStatusChoice(models.TextChoices):
    ACTIVE = ('active', 'Active')
    INACTIVE = ('inactive', 'Inactive')
    CHECKOUT_IN_PROGRESS = ('checkout_in_progress', 'Checkout in Progress')


class Portfolio(TimeStampedModel):
    uuid = models.UUIDField(default=uuid.uuid4, editable=False, db_index=True)
    name = models.CharField(max_length=256, verbose_name=_('Portfolio Name'))
    status = models.CharField(
        max_length=20,
        choices=PortfolioStatusChoice.choices,
        default=PortfolioStatusChoice.ACTIVE,
    )
    portfolio_manager = models.ForeignKey(
        User,
        on_delete=models.PROTECT,
        related_name='portfolios',
        to_field='enigma_id',
        verbose_name=_('Portfolio Manager'),
    )
    bourse_code = models.CharField(
        max_length=100,
        null=True,
        blank=True,
    )
    last_action_deletion_datetime = models.DateTimeField(
        _('Last Action Deletion datetime'), null=True, blank=True
    )

    def __str__(self):
        return self.name

    class Meta:
        ordering = [
            '-created',
        ]
        constraints = [
            models.UniqueConstraint(
                Lower('name'),
                'portfolio_manager',
                name='portfolio_manager_name_unique_together',
                violation_error_message=_('Portfolio with this name already exists.'),
            )
        ]

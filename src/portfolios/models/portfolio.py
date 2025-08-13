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
        related_name='+',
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
    users = models.ManyToManyField(
        User,
        through='PortfolioAccess',
        related_name='portfolios',
        verbose_name=_('Users'),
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


class PortfolioAccess(models.Model):
    portfolio = models.ForeignKey(
        Portfolio, on_delete=models.CASCADE, related_name='user_accesses'
    )
    user = models.ForeignKey(
        User, on_delete=models.CASCADE, related_name='portfolio_accesses'
    )
    has_view_access = models.BooleanField(_('Has View Access'), default=True)
    has_edit_access = models.BooleanField(_('Has Edit Access'), default=False)

    class Meta:
        unique_together = ('portfolio', 'user')

    def __str__(self):
        return f'{self.user} - {self.portfolio} - view: {self.has_view_access} - edit: {self.has_edit_access}'

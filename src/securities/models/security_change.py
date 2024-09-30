from django.contrib.postgres.indexes import HashIndex
from django.db import models, transaction
from django.db.models.signals import post_delete
from django.dispatch import receiver
from django.utils.translation import gettext_lazy as _
from model_utils.models import TimeStampedModel

from actions.models import BaseAction, ActorChoice
from securities.tasks import update_security_aggregation_task


class SecurityChange(TimeStampedModel):
    portfolio = models.ForeignKey(
        to='portfolios.Portfolio',
        verbose_name=_('Portfolio'),
        on_delete=models.CASCADE,
        related_name='security_changes',
    )
    security = models.ForeignKey(
        to='securities.Security',
        verbose_name=_('Security'),
        related_name='security_changes',
        on_delete=models.PROTECT,
    )
    action = models.ForeignKey(
        to=BaseAction,
        verbose_name=_('Action'),
        on_delete=models.CASCADE,
        related_name='security_changes',
        editable=False,
    )
    volume_change = models.IntegerField(
        _('Volume Change'),
    )
    is_tradable = models.BooleanField(_('Is Tradable'), default=True)
    datetime = models.DateTimeField(
        _('Time of Change'),
    )

    class Meta:
        indexes = (HashIndex(fields=['portfolio']),)

    def save(self, *args, **kwargs):
        super().save(*args, **kwargs)
        if self.action.actor is not ActorChoice.DDN_IMPORTER:
            transaction.on_commit(
                lambda: update_security_aggregation_task.delay(
                    self.portfolio.id, self.security.id
                )
            )


@receiver(post_delete, sender=SecurityChange)
def update_security_aggregation_after_deletion(sender, instance, **kwargs):
    """
    DISCLAIMER :(
     Unfortunately we have to use this signal in order to update security aggregations if a security is deleted in
     case of cascade deletion of an action.
     delete() method is not called in that case, and we use this signal to apply the logic.
     related issue ticket: https://code.djangoproject.com/ticket/12034
    """
    update_security_aggregation_task.delay(instance.portfolio.id, instance.security.id)

    from securities.models import SecurityAggregation

    if not SecurityChange.objects.filter(
        portfolio=instance.portfolio.id, security=instance.security.id
    ).exists():
        SecurityAggregation.objects.filter(
            security=instance.security.id, portfolio=instance.portfolio.id
        ).delete()

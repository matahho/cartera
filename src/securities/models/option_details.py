from django.db import models
from django.utils.translation import gettext_lazy as _
from model_utils.models import TimeStampedModel


class OptionPositionChoices(models.TextChoices):
    Long = ('long', 'Long')
    Short = ('short', 'Short')


class OptionTypeChoices(models.TextChoices):
    CALL = ('call', 'Call')
    PUT = ('put', 'Put')


class OptionDetail(TimeStampedModel):
    security = models.OneToOneField(
        'securities.Security', on_delete=models.CASCADE, related_name='option_detail'
    )
    underlying_asset = models.ForeignKey(
        'securities.Security',
        on_delete=models.CASCADE,
        related_name='options_option_details',
    )
    contract_size = models.IntegerField()
    expiration_date = models.DateField()
    strike_price = models.IntegerField()
    option_type = models.CharField(max_length=10, choices=OptionTypeChoices.choices)

    def __str__(self):
        return _(
            f'{self.security}, {self.option_type} option of {self.underlying_asset}'
        )

    class Meta:
        verbose_name_plural = 'Option details'

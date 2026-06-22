from django.db import migrations, models
from django.db.models import Q


class Migration(migrations.Migration):

    dependencies = [
        (
            'option_settlements',
            '0006_optionsettlement_defaulted_commission_amount_and_more',
        ),
    ]

    operations = [
        migrations.AddConstraint(
            model_name='optionsettlement',
            constraint=models.CheckConstraint(
                name='option_settlement_volumes_must_have_same_sign',
                check=(
                    Q(dismissed_volume__gte=0)
                    & Q(cash_settlement_volume__gte=0)
                    & Q(physical_settlement_volume__gte=0)
                    & Q(defaulted_volume__gte=0)
                )
                | (
                    Q(dismissed_volume__lte=0)
                    & Q(cash_settlement_volume__lte=0)
                    & Q(physical_settlement_volume__lte=0)
                    & Q(defaulted_volume__lte=0)
                ),
            ),
        ),
    ]

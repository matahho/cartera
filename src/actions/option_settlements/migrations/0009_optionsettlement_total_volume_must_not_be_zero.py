from django.db import migrations, models
from django.db.models import F
from django.db.models.lookups import Exact


class Migration(migrations.Migration):

    dependencies = [
        (
            'option_settlements',
            '0008_remove_optionsettlement_defaulted_commission_amount_and_more',
        ),
    ]

    operations = [
        migrations.AddConstraint(
            model_name='optionsettlement',
            constraint=models.CheckConstraint(
                name='option_settlement_total_volume_must_not_be_zero',
                check=~Exact(
                    F('dismissed_volume')
                    + F('cash_settlement_volume')
                    + F('physical_settlement_volume')
                    + F('defaulted_volume'),
                    0,
                ),
            ),
        ),
    ]

from django.db import transaction
from django.db.models import Q

from actions.underwrites.utils import (
    create_underwrite_conversion_for_respective_portfolios,
)
from securities.models import Security
from securities.models.underwrite_details import UnderwriteDetails


class UnderwriteConversionApplier:
    def __init__(self, portfolio, securities: list[Security], tracing_number, actor):
        self.securities = securities
        self.portfolio = portfolio
        self.tracing_number = tracing_number
        self.actor = actor

    create_applier_actions_static_function = staticmethod(
        create_underwrite_conversion_for_respective_portfolios
    )

    def apply(self):
        corresponding_underwrite_details = UnderwriteDetails.objects.filter(
            Q(security__in=self.securities) | Q(underlying_asset__in=self.securities)
        )
        with transaction.atomic():
            for underwrite_detail in corresponding_underwrite_details:
                self.create_applier_actions_static_function(
                    underwrite_detail,
                    portfolio_qs=[self.portfolio],
                    tracing_number=self.tracing_number,
                    actor=self.actor,
                )

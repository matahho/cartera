from django.db.models import Sum, Q

from securities.models import SecurityChange
from securities.models.security import OPTION_TYPES
from securities.repository import SecurityRepository


class SecurityAggregation:
    def __init__(
        self, security, total_tradable_volume, total_non_tradable_volume, portfolio=None
    ):
        self.portfolio = portfolio
        self.security = security
        self.total_tradable_volume = total_tradable_volume
        self.total_non_tradable_volume = total_non_tradable_volume

    @property
    def total_volume(self):
        return self.total_tradable_volume + self.total_non_tradable_volume

    @staticmethod
    def get_total_tradable_shares_count_for_a_datetime(security, filter_kwargs):
        return SecurityAggregation.get_total_shares_count_of_a_security(
            security, filter_kwargs
        ) - SecurityAggregation.get_total_non_tradable_shares_count_for_a_datetime(
            security, filter_kwargs
        )

    @staticmethod
    def get_total_non_tradable_shares_count_for_a_datetime(security, filter_kwargs):
        total = (
            SecurityChange.objects.filter(
                security=security, is_tradable=False, **filter_kwargs
            ).aggregate(total=Sum('volume_change'))['total']
            or 0
        )
        return total

    @staticmethod
    def get_total_shares_count_of_a_security(security, filter_kwargs):
        total = (
            SecurityChange.objects.filter(security=security, **filter_kwargs)
        ).aggregate(total=Sum('volume_change'))['total'] or 0
        return total

    @staticmethod
    def get_traded_stocks_for_a_datetime(
        datetime, filter_kwargs, include_sold
    ) -> dict[str, int]:
        owned_stocks = (
            SecurityChange.objects.filter(datetime__lte=datetime, **filter_kwargs)
            .exclude(security__security_type__in=OPTION_TYPES)
            .values('security__enigma_id')
            .order_by('security__enigma_id')
            .annotate(total_volume=Sum('volume_change'))
        )
        stocks_dict = {}
        for item in owned_stocks:
            stocks_dict[item['security__enigma_id']] = item['total_volume']
        if include_sold:
            return stocks_dict
        return {k: volume for k, volume in stocks_dict.items() if volume != 0}

    @staticmethod
    def get_traded_securities_for_a_datetime(
        datetime, filter_kwargs, include_sold
    ) -> dict[str, int]:
        owned_securities = (
            SecurityChange.objects.filter(datetime__lte=datetime, **filter_kwargs)
            .values('security__enigma_id')
            .order_by('security__enigma_id')
            .annotate(total_volume=Sum('volume_change'))
        )
        stocks_dict = {}
        for item in owned_securities:
            stocks_dict[item['security__enigma_id']] = item['total_volume']
        if include_sold:
            return stocks_dict
        return {k: volume for k, volume in stocks_dict.items() if volume != 0}

    @staticmethod
    def get_tradable_and_non_tradable_stocks_of_a_portfolio_for_a_datetime(
        portfolio, datetime, include_sold
    ):
        qs = (
            SecurityChange.objects.filter(portfolio=portfolio, datetime__lte=datetime)
            .exclude(security__security_type__in=OPTION_TYPES)
            .values('security_id')
            .annotate(
                tradable_volume=Sum('volume_change', filter=Q(is_tradable=True)),
                non_tradable_volume=Sum('volume_change', filter=Q(is_tradable=False)),
            )
        )
        return {
            item['security_id']: {
                'tradable_volume': item['tradable_volume'] or 0,
                'non_tradable_volume': item['non_tradable_volume'] or 0,
            }
            for item in qs
            if include_sold or item['tradable_volume'] or item['non_tradable_volume']
        }

    @staticmethod
    def get_volume_of_options_of_a_portfolio_for_a_datetime(
        portfolio, datetime, include_sold
    ):
        qs = (
            SecurityChange.objects.filter(
                portfolio=portfolio,
                datetime__lte=datetime,
                security__security_type__in=OPTION_TYPES,
            )
            .values('security_id')
            .annotate(
                volume=Sum('volume_change', filter=Q(is_tradable=True)),
            )
        )
        return {
            item['security_id']: {
                'volume': item['volume'] or 0,
            }
            for item in qs
            if include_sold or item['volume']
        }

    @staticmethod
    def get_tradable_and_non_tradable_of_a_security_for_portfolio_for_a_datetime(
        portfolio, security_id, datetime
    ):
        data = (
            SecurityChange.objects.filter(
                portfolio=portfolio, datetime__lte=datetime, security_id=security_id
            )
            .order_by('security_id')
            .values('security_id')
            .aggregate(
                tradable_volume=Sum('volume_change', filter=Q(is_tradable=True)),
                non_tradable_volume=Sum('volume_change', filter=Q(is_tradable=False)),
            )
        )
        if data is None:
            return 0, 0

        return data['tradable_volume'], data['non_tradable_volume']

    @staticmethod
    def get_all_time_owned_securities_of_a_portfolio(
        portfolio,
    ):
        owned_securities = SecurityChange.objects.filter(
            portfolio=portfolio,
        ).distinct('security')
        return SecurityRepository().get_many_by_id(
            [sec_change.security_id for sec_change in owned_securities]
        )

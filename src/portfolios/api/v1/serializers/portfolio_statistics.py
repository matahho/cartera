import datetime

from django.conf import settings
from django.db.models import Sum
from rest_framework import serializers
from core.utils.time import get_timezone_adjusted_max_datetime_of_a_date
from portfolios.api.v1.serializers.mixins import DistributionMixin
from portfolios.models import PortfolioStatistics
from portfolios.preferences_utils import get_portfolio_preferences
from securities.models import SecurityAggregation, SecurityChange, Security


class PortfolioStatisticsSerializer(serializers.ModelSerializer, DistributionMixin):
    value_of_securities_minus_commission = serializers.SerializerMethodField()
    value_of_securities = serializers.SerializerMethodField()
    nav_per_unit = serializers.SerializerMethodField()
    nav_minus_commission_per_unit = serializers.SerializerMethodField()

    class Meta:
        fields = (
            'units',
            'nav_per_unit',
            'nav_minus_commission_per_unit',
            'aum',
            'aum_minus_commission',
            'industry_distribution',
            'security_distribution',
            'security_type_distribution',
            'balance',
            'daily_twrr',
            'monthly_twrr',
            'annual_twrr',
            'monthly_mwrr',
            'annual_mwrr',
            'daily_mwrr',
            'mwrr',
            'twrr',
            'total_nav',
            'total_nav_minus_commission',
            'value_of_securities',
            'value_of_securities_minus_commission',
            'gain',
            'daily_gain',
            'monthly_gain',
            'annual_gain',
            'value_of_receivables',
        )
        model = PortfolioStatistics

    def __init__(self, target_date, *args, **kwargs):
        self.target_date = target_date
        super().__init__(*args, **kwargs)

    def _get_distribution_target_date(self) -> datetime.date:
        return self.target_date

    def _get_aggregation_queryset(self):
        max_datetime = get_timezone_adjusted_max_datetime_of_a_date(
            self.instance.date.strftime(settings.DATE_STR_FORMAT)
        )
        owned_security_ids = (
            SecurityChange.objects.filter(
                portfolio=self.instance.portfolio, datetime__lte=max_datetime
            )
            .values('security')
            .order_by('security_id')
            .annotate(total=Sum('volume_change'))
            .filter(total__gt=0)
            .values('security', 'total')
        )
        securities = Security.objects.filter(
            id__in=[item['security'] for item in owned_security_ids]
        )
        security_volume_map = {
            item['security']: item['total'] for item in owned_security_ids
        }

        return [
            SecurityAggregation(
                portfolio=self.instance.portfolio,
                security=security,
                total_tradable_volume=security_volume_map[security.id],
                total_non_tradable_volume=0,
            )
            for security in securities
        ]

    def get_value_of_securities_minus_commission(self, obj) -> int:
        return int(
            (
                obj.value_of_securities
                - obj.value_of_stocks
                * get_portfolio_preferences(
                    portfolio=self.instance.portfolio, date=self.instance.date
                ).stock_sale_commission_rate
            )
        )

    def get_value_of_securities(self, obj: PortfolioStatistics) -> int:
        return obj.value_of_securities

    def get_nav_per_unit(self, obj: PortfolioStatistics) -> float:
        return obj.total_nav / obj.units if obj.units else obj.INITIAL_NAV_PER_UNIT

    def get_nav_minus_commission_per_unit(self, obj: PortfolioStatistics) -> float:
        return (
            obj.total_nav_minus_commission / obj.units
            if obj.units
            else obj.INITIAL_NAV_PER_UNIT
        )


class PortfolioStatisticsMinimalSerializer(serializers.ModelSerializer):
    class Meta:
        model = PortfolioStatistics
        fields = (
            'aum',
            'total_nav',
            'total_nav_minus_commission',
            'twrr',
            'monthly_twrr',
            'annual_twrr',
            'daily_twrr',
            'daily_mwrr',
            'mwrr',
            'monthly_mwrr',
            'annual_mwrr',
            'balance',
        )

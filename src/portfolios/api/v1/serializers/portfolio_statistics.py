import datetime

from django.conf import settings
from django.db.models import Sum
from drf_spectacular.utils import extend_schema_serializer
from rest_framework import serializers

from core.utils.time import get_timezone_adjusted_max_datetime_of_a_date
from portfolios.api.v1.serializers.mixins import DistributionMixin
from portfolios.models import PortfolioStatistics
from securities.models import (
    SecurityChange,
    Security,
)
from securities.security_aggregation import SecurityAggregation


class PortfolioStatisticsSerializer(serializers.ModelSerializer, DistributionMixin):
    nav_per_unit = serializers.SerializerMethodField()
    nav_minus_commission_per_unit = serializers.SerializerMethodField()
    aum = serializers.IntegerField()
    aum_minus_commission = serializers.IntegerField()
    total_nav = serializers.IntegerField()
    total_nav_minus_commission = serializers.IntegerField()
    value_of_securities = serializers.IntegerField()
    value_of_securities_minus_commission = serializers.IntegerField()
    gain = serializers.IntegerField()
    daily_gain = serializers.IntegerField()
    monthly_gain = serializers.IntegerField()
    annual_gain = serializers.IntegerField()
    fiscal_year_gain = serializers.IntegerField()
    value_of_receivables = serializers.IntegerField()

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
            'average_capital',
            'fiscal_year_gain',
            'fiscal_year_twrr',
            'fiscal_year_mwrr',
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

    def get_nav_per_unit(self, obj: PortfolioStatistics) -> int:
        return int(obj.total_nav / obj.units if obj.units else obj.INITIAL_NAV_PER_UNIT)

    def get_nav_minus_commission_per_unit(self, obj: PortfolioStatistics) -> int:
        return int(
            obj.total_nav_minus_commission / obj.units
            if obj.units
            else obj.INITIAL_NAV_PER_UNIT
        )


@extend_schema_serializer(many=False)
class PortfolioStatisticsForSwaggerSerializer(PortfolioStatisticsSerializer):
    def __init__(self, *args, **kwargs):
        super().__init__(target_date=None, *args, **kwargs)


class PortfolioAUMSummarySerializer(serializers.Serializer):
    aum = serializers.IntegerField(read_only=True)
    aum_changes = serializers.SerializerMethodField()
    aum_changes_percentage = serializers.SerializerMethodField()
    free_usd_aum = serializers.SerializerMethodField()
    free_usd_aum_changes = serializers.SerializerMethodField()
    free_usd_aum_changes_percentage = serializers.SerializerMethodField()
    nima_usd_aum = serializers.SerializerMethodField()
    nima_usd_aum_changes = serializers.SerializerMethodField()
    nima_usd_aum_changes_percentage = serializers.SerializerMethodField()

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.prev_date_aum = self.context.get('prev_date_aum')
        self.target_date_free_usd = self.context.get('target_date_free_usd')
        self.target_date_nima_usd = self.context.get('target_date_nima_usd')
        self.prev_date_free_usd = self.context.get('prev_date_free_usd')
        self.prev_date_nima_usd = self.context.get('prev_date_nima_usd')

    def get_aum_changes(self, obj) -> int:
        return int(self._calculate_changes(obj.aum, self.prev_date_aum))

    def get_aum_changes_percentage(self, obj) -> float:
        return self._calculate_changes_percentage(obj.aum, self.prev_date_aum)

    def get_free_usd_aum(self, obj) -> float:
        return self._calculate_in_currency(obj.aum, self.target_date_free_usd)

    def get_free_usd_aum_changes(self, obj) -> float:
        prev_val = self._calculate_in_currency(
            self.prev_date_aum, self.prev_date_free_usd
        )
        current_val = self.get_free_usd_aum(obj)
        return self._calculate_changes(current_val, prev_val)

    def get_free_usd_aum_changes_percentage(self, obj) -> float:
        prev_val = self._calculate_in_currency(
            self.prev_date_aum, self.prev_date_free_usd
        )
        current_val = self.get_free_usd_aum(obj)
        return self._calculate_changes_percentage(current_val, prev_val)

    def get_nima_usd_aum(self, obj) -> float:
        return self._calculate_in_currency(obj.aum, self.target_date_nima_usd)

    def get_nima_usd_aum_changes(self, obj) -> float:
        prev_val = self._calculate_in_currency(
            self.prev_date_aum, self.prev_date_nima_usd
        )
        current_val = self.get_nima_usd_aum(obj)
        return self._calculate_changes(current_val, prev_val)

    def get_nima_usd_aum_changes_percentage(self, obj) -> float:
        prev_val = self._calculate_in_currency(
            self.prev_date_aum, self.prev_date_nima_usd
        )
        current_val = self.get_nima_usd_aum(obj)
        return self._calculate_changes_percentage(current_val, prev_val)

    def _calculate_in_currency(self, aum_value, rate):
        if aum_value is None or not rate:
            return None
        return aum_value / rate

    def _calculate_changes(self, current_val, prev_val):
        if prev_val is None or current_val is None:
            return None
        return current_val - prev_val

    def _calculate_changes_percentage(self, current_val, prev_val):
        if not prev_val or current_val is None:
            return None
        return (current_val - prev_val) / prev_val * 100


class PortfolioStatisticsMinimalSerializer(serializers.ModelSerializer):
    aum = serializers.IntegerField()
    total_nav = serializers.IntegerField()
    total_nav_minus_commission = serializers.IntegerField()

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
            'fiscal_year_twrr',
            'fiscal_year_mwrr',
            'fiscal_year_gain',
        )

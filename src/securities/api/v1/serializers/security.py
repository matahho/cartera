from typing import Literal
from drf_spectacular.utils import extend_schema_field
from rest_framework import serializers
from rest_framework_dataclasses.serializers import DataclassSerializer

from actions.models import ActionTypeChoice
from portfolios.api.v1.serializers.portfolio import PortfolioMinimalSerializer
from brokers.api.v1.serializers.broker import BrokerSerializer
from commissions.commission_calculator import (
    CommissionCalculatorWithCache,
    DEFAULT_COMMISSIONS,
)
from securities.exceptions import CommissionDoesNotExists
from securities.api.v1.serializers import SecurityPerformanceSerializer
from securities.industry_cache import IndustryRepository
from securities.models import (
    Security,
)
from securities.models.fund_details import FundTypeChoices, FundDetail
from securities.models.security import SecurityTypeChoices
from securities.price_v2 import Price
from securities.repository import SecurityRepository
from securities.security_performance import SecurityPerformance
from securities.reports.brokers_assets import SecurityPerBrokerEntry


class SecurityPerformanceWithPortfolioSerializer(SecurityPerformanceSerializer):
    portfolio = PortfolioMinimalSerializer()

    class Meta(SecurityPerformanceSerializer.Meta):
        fields = SecurityPerformanceSerializer.Meta.fields + [
            'portfolio',
            'total_volume',
            'total_tradable_volume',
            'total_non_tradable_volume',
        ]


class SecurityForPortfolioManagerPerformanceSerializer(serializers.Serializer):
    id = serializers.SerializerMethodField()
    performance = SecurityPerformanceSerializer(source='aggregated_performance')
    children = SecurityPerformanceWithPortfolioSerializer(
        many=True, source='performances', read_only=True
    )
    total_volume = serializers.SerializerMethodField()
    total_tradable_volume = serializers.SerializerMethodField()
    total_non_tradable_volume = serializers.SerializerMethodField()
    is_stock_right = serializers.SerializerMethodField()
    name = serializers.CharField(source='security.name')
    security_type = serializers.CharField(source='security.security_type')
    symbol = serializers.CharField(source='security.symbol')
    industry_code = serializers.CharField(source='security.industry_code')
    industry_name = serializers.SerializerMethodField()

    class Meta:
        fields = (
            'name',
            'symbol',
            'industry_name',
            'industry_code',
            'id',
            'total_tradable_volume',
            'total_non_tradable_volume',
            'is_stock_right',
            'security_type',
        )

    def get_id(self, obj):
        return obj.security.enigma_id

    def get_total_volume(self, obj) -> int:
        return sum(performance.total_volume for performance in obj.performances)

    def get_total_tradable_volume(self, obj) -> int:
        return sum(
            performance.total_tradable_volume for performance in obj.performances
        )

    def get_total_non_tradable_volume(self, obj) -> int:
        return sum(
            performance.total_non_tradable_volume for performance in obj.performances
        )

    def get_is_stock_right(self, obj) -> bool:
        return obj.security.security_type == SecurityTypeChoices.STOCK_RIGHT

    def get_industry_name(self, obj) -> str:
        return IndustryRepository().get_name(obj.security.industry_code)


class SecurityMinimalSerializer(serializers.ModelSerializer):
    id = serializers.CharField(source='enigma_id')

    class Meta:
        model = Security
        fields = ['id', 'name', 'symbol', 'security_type']


class SecurityPerformanceForSummarySerializer(DataclassSerializer):
    id = serializers.CharField(source='security_with_trade_market.enigma_id')
    symbol = serializers.CharField(source='security_with_trade_market.symbol')
    volume = serializers.IntegerField(source='total_volume')

    class Meta:
        dataclass = SecurityPerformance
        fields = ['id', 'symbol', 'volume', 'value']


class PortfolioSummarySerializer(serializers.Serializer):
    aum = serializers.FloatField()
    securities = SecurityPerformanceForSummarySerializer(many=True, read_only=True)
    name = serializers.CharField()


class SecurityPerBrokerSerializer(DataclassSerializer):
    id = serializers.CharField(source='security.enigma_id')
    name = serializers.CharField(source='security.name')
    symbol = serializers.CharField(source='security.symbol')
    security_type = serializers.CharField(source='security.security_type')
    value = serializers.SerializerMethodField()
    value_minus_commission = serializers.SerializerMethodField()

    class Meta:
        dataclass = SecurityPerBrokerEntry
        fields = [
            'id',
            'name',
            'symbol',
            'security_type',
            'total_volume',
            'total_tradable_volume',
            'total_non_tradable_volume',
            'value',
            'value_minus_commission',
        ]

    def get_value(self, obj):
        close_price = (
            Price().get_price_of_security_for_a_date(
                obj.security.enigma_id, obj.target_datetime.date()
            )
            or Security.SECURITY_NOMINAL_PRICE
        )

        return int(obj.total_volume * close_price)

    def get_value_minus_commission(self, obj):
        return self.get_value(obj) * (1 - self._get_sale_commission_rate(obj))

    def _get_close_price(self, obj):
        return (
            Price().get_price_of_security_for_a_date(
                obj.security.enigma_id, obj.target_datetime.date()
            )
            or Security.SECURITY_NOMINAL_PRICE
        )

    def _get_sale_commission_rate(self, obj):
        security = SecurityRepository().get_by_id(obj.security.id)
        try:
            return CommissionCalculatorWithCache().calculate_commission_absolute_rate(
                security_with_trade_market=security,
                action_type=ActionTypeChoice.SALE,
                date=obj.target_datetime.date(),
            )
        except CommissionDoesNotExists:
            return DEFAULT_COMMISSIONS.get(
                security.security_type,
                DEFAULT_COMMISSIONS['default'],
            )[ActionTypeChoice.SALE]


class BrokerAssetsSerializer(serializers.Serializer):
    broker = BrokerSerializer(read_only=True)
    remaining_balance = serializers.IntegerField()
    securities = serializers.SerializerMethodField()

    @extend_schema_field(SecurityPerBrokerSerializer(many=True))
    def get_securities(self, obj):
        securities = sorted(
            obj.securities.values(),
            key=lambda security_entry: security_entry.security.symbol,
        )
        return SecurityPerBrokerSerializer(securities, many=True).data


class SecuritySerializer(DataclassSerializer):
    id = serializers.CharField(source='security_with_trade_market.enigma_id')
    name = serializers.CharField(source='security_with_trade_market.name')
    symbol = serializers.CharField(source='security_with_trade_market.symbol')
    security_type = serializers.ChoiceField(
        source='security_with_trade_market.security_type',
        choices=SecurityTypeChoices.choices,
    )
    performance = serializers.SerializerMethodField()
    industry_code = serializers.CharField(
        source='security_with_trade_market.industry_code'
    )
    industry_name = serializers.SerializerMethodField()
    is_stock_right = serializers.SerializerMethodField()
    fund_type = serializers.SerializerMethodField()

    class Meta:
        dataclass = SecurityPerformance
        fields = [
            'id',
            'name',
            'symbol',
            'total_volume',
            'performance',
            'total_tradable_volume',
            'total_non_tradable_volume',
            'industry_code',
            'industry_name',
            'is_stock_right',
            'security_type',
            'close_price',
            'yesterday_price',
            'fund_type',
        ]

    def get_industry_name(self, obj) -> str:
        return IndustryRepository().get_name(
            obj.security_with_trade_market.industry_code
        )

    def get_is_stock_right(self, obj) -> bool:
        return (
            obj.security_with_trade_market.security_type
            == SecurityTypeChoices.STOCK_RIGHT
        )

    def get_performance(self, obj) -> SecurityPerformanceSerializer:
        data = SecurityPerformanceSerializer(obj).data
        data.pop('total_volume')
        data.pop('close_price')
        data.pop('yesterday_price')
        return data

    def get_fund_type(self, obj) -> Literal[FundTypeChoices.values + [None]]:
        try:
            return obj.security_with_trade_market.fund_detail.fund_type
        except FundDetail.DoesNotExist:
            return None

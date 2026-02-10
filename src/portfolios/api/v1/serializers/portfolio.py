from django.db import transaction
from django.utils import timezone
from django.utils.translation import gettext_lazy as _
from rest_framework import serializers
from rest_framework.fields import CurrentUserDefault
from rest_framework.validators import UniqueTogetherValidator

from portfolios.api.v1.serializers.portfolio_statistics import (
    PortfolioStatisticsMinimalSerializer,
)
from portfolios.models import Portfolio, PortfolioStatistics
from portfolios.models.portfolio import PortfolioAccess
from portfolios.portfolio_analyzer import PortfolioPerformanceAnalyzer


class PortfolioMinimalSerializer(serializers.ModelSerializer):
    class Meta:
        model = Portfolio
        fields = ('uuid', 'name')


class PortfolioSerializer(serializers.ModelSerializer):
    portfolio_manager = serializers.HiddenField(
        default=CurrentUserDefault(),
    )

    class Meta:
        model = Portfolio
        fields = [
            'uuid',
            'name',
            'portfolio_manager',
            'status',
            'bourse_code',
        ]
        read_only_fields = [
            'uuid',
        ]
        validators = [
            UniqueTogetherValidator(
                queryset=Portfolio.objects.all(),
                fields=['name', 'portfolio_manager'],
                message=_('Portfolio with this name already exists.'),
            )
        ]

    def create(self, validated_data):
        with transaction.atomic():
            instance = super().create(validated_data)
            PortfolioAccess.objects.create(
                user=validated_data['portfolio_manager'],
                portfolio=instance,
                has_edit_access=True,
                has_view_access=True,
            )
        return instance


class PortfolioWithStatisticsSerializer(PortfolioSerializer):
    statistics = serializers.SerializerMethodField()

    class Meta(PortfolioSerializer.Meta):
        fields = PortfolioSerializer.Meta.fields + ['statistics']

    def get_statistics(self, obj) -> PortfolioStatisticsMinimalSerializer:
        analyzer = PortfolioPerformanceAnalyzer(obj)
        live_data = {
            'aum': analyzer.nav_calculator.aum,
            'aum_minus_commission': analyzer.nav_calculator.aum_minus_commission,
            'units': analyzer.nav_calculator.units,
            'total_nav': analyzer.nav_calculator.total_nav,
            'total_nav_minus_commission': analyzer.nav_calculator.total_nav_minus_commission,
            'value_of_stocks': analyzer.nav_calculator.value_of_stocks,
            'value_of_derivatives': analyzer.nav_calculator.value_of_derivatives,
            'twrr': analyzer.twrr,
            'mwrr': analyzer.mwrr,
            'monthly_twrr': analyzer.monthly_twrr,
            'monthly_mwrr': analyzer.monthly_mwrr,
            'annual_twrr': analyzer.annual_twrr,
            'annual_mwrr': analyzer.annual_mwrr,
            'daily_twrr': analyzer.daily_twrr,
            'daily_mwrr': analyzer.daily_mwrr,
            'gain': analyzer.gain,
            'daily_gain': analyzer.daily_gain,
            'monthly_gain': analyzer.monthly_gain,
            'annual_gain': analyzer.annual_gain,
            'value_of_receivables': analyzer.nav_calculator.value_of_receivables,
            'fiscal_year_twrr': analyzer.fiscal_year_twrr,
            'fiscal_year_mwrr': analyzer.fiscal_year_mwrr,
            'fiscal_year_gain': analyzer.fiscal_year_gain,
            'date': timezone.now(),
            'portfolio': obj,
        }
        statistics = PortfolioStatistics(**live_data)
        return PortfolioStatisticsMinimalSerializer(instance=statistics).data


class PortfolioAccessSerializer(serializers.ModelSerializer):
    class Meta:
        model = PortfolioAccess
        fields = ['has_view_access', 'has_edit_access']


class PortfolioWithAccessSerializer(PortfolioSerializer):
    portfolio_access = serializers.SerializerMethodField()

    class Meta(PortfolioSerializer.Meta):
        model = Portfolio
        fields = PortfolioSerializer.Meta.fields + ['portfolio_access']

    def get_portfolio_access(self, obj):
        if hasattr(obj, 'current_user_accesses') and obj.current_user_accesses:
            return PortfolioAccessSerializer(obj.current_user_accesses[0]).data
        return None

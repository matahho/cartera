from django.db.models import Sum
from django.utils import timezone

from balance.models import BalanceChange
from portfolio.models.portfolio_statistics import PortfolioStatistics
from receivables.models import ReceivableChange
from securities.models import SecurityAggregation
from units.models import UnitChange


class PortfolioAnalyzer:
    def __init__(self, portfolio):
        self.portfolio = portfolio
        self.units = self._get_units()
        self.balance = self._get_balance()
        self.receivables_total_value = self._get_receivables_total_value()
        self.value_of_securities = self._get_value_of_securities()
        self.aum = self.value_of_securities + self.receivables_total_value
        self.total_nav = self.balance + self.aum
        self.nav_per_unit = self.total_nav / self.units if self.units else 0
        self.portfolio_start_nav_per_unit = self._get_start_nav_per_unit()
        self.return_rate = self.calculate_return_rate(
            self.portfolio_start_nav_per_unit, self.nav_per_unit
        )

    def _get_units(self):
        return (
            UnitChange.objects.filter(
                portfolio=self.portfolio,
            ).aggregate(
                Sum('volume_change')
            )['volume_change__sum']
            or 0
        )

    def _get_balance(self):
        return (
            BalanceChange.objects.filter(
                portfolio=self.portfolio,
            ).aggregate(
                Sum('change_amount')
            )['change_amount__sum']
            or 0
        )

    def _get_receivables_total_value(self):
        return (
            ReceivableChange.objects.filter(
                portfolio=self.portfolio,
            ).aggregate(
                Sum('total_value_change')
            )['total_value_change__sum']
            or 0
        )

    def _get_value_of_securities(self):
        portfolio_security_aggregations = SecurityAggregation.objects.filter(
            portfolio=self.portfolio
        )
        security_values = [
            security_aggregation.total_volume * security_aggregation.security.live_price
            for security_aggregation in portfolio_security_aggregations
        ]
        return sum(security_values)

    def persist_data(self):
        PortfolioStatistics.objects.create(
            portfolio=self.portfolio,
            date=timezone.now().date(),
            units=self.units,
            nav_per_unit=self.nav_per_unit,
            aum=self.aum,
            return_rate=self.return_rate,
        )

    def _get_start_nav_per_unit(self):
        first_statistics = PortfolioStatistics.objects.filter(
            portfolio=self.portfolio
        ).first()
        return first_statistics.nav_per_unit if first_statistics else 100

    @staticmethod
    def calculate_return_rate(start_nav, end_nav):
        return (end_nav - start_nav) / start_nav

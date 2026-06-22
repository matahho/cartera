import pytest
from django.utils import timezone
from portfolios.exporters.statistics_pdf_exporter import StatisticsPDFExporter
from portfolios.models import PortfolioStatistics
from portfolios.api.v1.serializers.portfolio_statistics import (
    PortfolioStatisticsSerializer,
)
from portfolios.portfolio_analyzer import PortfolioPerformanceAnalyzer


class TestStatisticsPDFExporter:
    @pytest.mark.django_db()
    def test_portfolioWithStatistics_tryToExportThemIntoPDF_exportedCorrectly(
        self, single_portfolio, snapshot
    ):
        date = timezone.now().date()
        analyzer = PortfolioPerformanceAnalyzer(
            portfolio=single_portfolio, target_date=date
        )
        analyzer.calculate_all()
        statistics = PortfolioStatistics(
            portfolio=analyzer.portfolio,
            date=date,
            units=analyzer.nav_components.units,
            total_nav=analyzer.nav_components.total_nav,
            total_nav_minus_commission=analyzer.nav_components.total_nav_minus_commission,
            aum=analyzer.nav_components.aum,
            aum_minus_commission=analyzer.nav_components.aum_minus_commission,
            value_of_stocks=analyzer.nav_components.value_of_stocks,
            value_of_derivatives=analyzer.nav_components.value_of_derivatives,
            twrr=analyzer.twrr,
            mwrr=analyzer.mwrr,
            monthly_mwrr=analyzer.monthly_mwrr,
            monthly_twrr=analyzer.monthly_twrr,
            annual_mwrr=analyzer.annual_mwrr,
            annual_twrr=analyzer.annual_twrr,
            daily_twrr=analyzer.daily_twrr,
            daily_mwrr=analyzer.daily_mwrr,
            gain=analyzer.gain,
            daily_gain=analyzer.daily_gain,
            monthly_gain=analyzer.monthly_gain,
            annual_gain=analyzer.annual_gain,
            value_of_receivables=analyzer.nav_components.value_of_receivables,
            value_of_stocks_minus_commission=analyzer.nav_components.value_of_stocks_minus_commission,
            fiscal_year_gain=analyzer.fiscal_year_gain,
            fiscal_year_twrr=analyzer.fiscal_year_twrr,
            fiscal_year_mwrr=analyzer.fiscal_year_mwrr,
        )

        serializer = PortfolioStatisticsSerializer(date, statistics)
        exporter = StatisticsPDFExporter(serialized_data=serializer.data, title='')
        snapshot.assert_match(list(exporter.get_formatted_data()))

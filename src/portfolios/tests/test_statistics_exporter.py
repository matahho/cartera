import pytest
from portfolios.exporters.performance_exporter import PerformanceExcelExporter
from portfolios.models import PortfolioStatistics


class TestStatisticsExporter:
    @pytest.mark.django_db()
    def test_portfolioWithStatisticsDataExists_tryToExportThemIntoExcel_exportedCorrectly(
        self, portfolio_with_a_lot_of_statistics_data, single_portfolio, snapshot
    ):
        exporter = PerformanceExcelExporter(
            queryset=PortfolioStatistics.objects.filter(portfolio=single_portfolio),
        )

        snapshot.assert_match(list(exporter.get_data()))

    @pytest.mark.django_db()
    def test_portfolioWithoutAnyStatistics_tryToExportThemIntoExcel_emptyExcelEportedCorrectly(
        self,
        single_portfolio,
    ):
        exporter = PerformanceExcelExporter(
            queryset=PortfolioStatistics.objects.filter(portfolio=single_portfolio),
        )
        assert exporter.get_data() == []

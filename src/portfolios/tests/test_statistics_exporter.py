import pytest

from portfolios.api.v1.serializers.portfolio_performance import (
    PortfolioPerformanceWithAllMarketIndicesSerializer,
)
from portfolios.exporters.performance_excel_exporter import PerformanceExcelExporter
from portfolios.models import PortfolioStatistics


class TestStatisticsExporter:
    @pytest.mark.django_db()
    def test_portfolioWithStatisticsDataExists_tryToExportThemIntoExcel_exportedCorrectly(
        self, portfolio_with_a_lot_of_statistics_data, single_portfolio, snapshot
    ):
        qs = PortfolioStatistics.objects.filter(portfolio=single_portfolio)
        serializer = PortfolioPerformanceWithAllMarketIndicesSerializer(qs, many=True)
        exporter = PerformanceExcelExporter(serialized_data=serializer.data, title='')

        formatted_data = exporter.get_formatted_data()
        snapshot.assert_match(formatted_data)

    @pytest.mark.django_db()
    def test_portfolioWithoutAnyStatistics_tryToExportThemIntoExcel_emptyExcelEportedCorrectly(
        self,
        single_portfolio,
    ):
        qs = PortfolioStatistics.objects.filter(portfolio=single_portfolio)
        serializer = PortfolioPerformanceWithAllMarketIndicesSerializer(qs, many=True)
        exporter = PerformanceExcelExporter(serialized_data=serializer.data, title='')
        assert exporter.get_formatted_data() == []

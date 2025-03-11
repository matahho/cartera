import datetime

import pytest

from portfolios.exporters.performance_exporter import PerformanceExcelExporter
from django.utils import timezone


class TestPerformanceExcelExporter:
    @pytest.mark.django_db()
    def test_portfolioWithStatisticsDataExists_tryToExportThemIntoExcel_exportedCorrectly(
        self, portfolio_with_a_lot_of_statistics_data, single_portfolio, snapshot
    ):
        exporter = PerformanceExcelExporter(
            portfolio=portfolio_with_a_lot_of_statistics_data,
            start_date=datetime.date(2000, 1, 1),
            end_date=datetime.date(2025, 1, 1),
        )

        snapshot.assert_match(list(exporter.get_data()))

    @pytest.mark.django_db()
    def test_portfolioWithoutAnyStatistics_tryToExportThemIntoExcel_emptyExcelEportedCorrectly(
        self,
        single_portfolio,
    ):
        exporter = PerformanceExcelExporter(
            portfolio=single_portfolio,
        )
        assert exporter.get_data() == []
        assert exporter.end_date == timezone.now().date()
        assert exporter.start_date == timezone.now().date() - datetime.timedelta(
            days=365
        )

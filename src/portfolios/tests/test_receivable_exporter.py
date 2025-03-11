import datetime
import pytest
from django.utils import timezone
from portfolios.exporters.receivable_exporter import ReceivableExcelExporter


class TestReceivableExcelExporter:
    @pytest.mark.django_db()
    def test_portfolioWithSomeReceivables_tryToExportThemIntoExcel_exportedCorrectly(
        self, receivables, single_portfolio, snapshot
    ):
        exporter = ReceivableExcelExporter(
            portfolio=single_portfolio,
            start_date=datetime.date(2020, 1, 1),
            end_date=datetime.date(2025, 1, 1),
        )
        exporter.generate_excel()
        data = exporter.get_data()
        for i, item in enumerate(data):
            item.pop('id')
        snapshot.assert_match(list(data))

    @pytest.mark.django_db()
    def test_portfolioWithoutSomeRecievables_tryToExportThemIntoExcel_EmptyExcelExportedCorrectly(
        self, single_portfolio
    ):
        exporter = ReceivableExcelExporter(portfolio=single_portfolio)
        assert exporter.start_date == timezone.now().date() - datetime.timedelta(
            days=365
        )
        assert exporter.end_date == timezone.now().date()

        assert exporter.get_data() == []

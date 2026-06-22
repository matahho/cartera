from django.utils import timezone
import pytest
from django.db.models import Q
from securities.api.v1.serializers.option_analyzer import (
    OptionSecurityPerformanceSerializer,
)
from portfolios.portfolio_analyzer import PortfolioPerformanceAnalyzer
from securities.analyzer.concrete_analyzers import PortfolioSecurityAnalyzer
from securities.models import SecurityChange
from securities.models.security import SecurityTypeChoices
import datetime
from unittest import mock
import pytz
from rest_framework import status
from rest_framework.reverse import reverse
from securities.exporters.option_pdf_exporter import OptionPDFExporter


class TestOptionPDFExporter:
    @pytest.mark.django_db()
    def test_portfolioWithOptionsExists_tryToExportThemIntoPDF_exportedCorrectly(
        self, single_portfolio, all_actions, snapshot
    ):
        option_filter = Q(
            security__security_type__in=[
                SecurityTypeChoices.OPTION,
                SecurityTypeChoices.INSURER_OPTION,
            ]
        )
        target_date = timezone.now()
        security_changes = (
            SecurityChange.objects.filter(
                option_filter,
                datetime__lte=target_date,
                portfolio=single_portfolio,
            )
            .distinct('security')
            .select_related('security')
            .prefetch_related('security__option_detail')
        )

        owned_options = [change.security for change in security_changes]

        option_analyzers = [
            PortfolioSecurityAnalyzer(
                target_datetime=target_date,
                security=security,
                portfolio=single_portfolio,
            )
            for security in owned_options
        ]
        for analyzer in option_analyzers:
            analyzer.calculate_all()

        serializer = OptionSecurityPerformanceSerializer(
            [analyzer.security_performance for analyzer in option_analyzers], many=True
        )

        portfolio_analyzer = PortfolioPerformanceAnalyzer(
            single_portfolio, target_date=target_date
        )
        portfolio_analyzer.calculate_all()

        exporter = OptionPDFExporter(
            value_of_stocks_minus_commission=portfolio_analyzer.nav_components.value_of_stocks_minus_commission,
            aum_minus_commission=portfolio_analyzer.nav_components.aum_minus_commission,
            total_nav_minus_commission=portfolio_analyzer.nav_components.total_nav_minus_commission,
            serialized_data=serializer.data,
            title='',
        )
        exporter.generate_pdf()
        snapshot.assert_match(exporter.get_formatted_data())

    @pytest.mark.django_db()
    def test_portfolioWithoutAnyOptionsExists_tryToExportThemIntoPDF_emptyPDFEportedCorrectly(
        self, single_portfolio, snapshot
    ):
        option_filter = Q(
            security__security_type__in=[
                SecurityTypeChoices.OPTION,
                SecurityTypeChoices.INSURER_OPTION,
            ]
        )
        target_date = timezone.now()
        security_changes = (
            SecurityChange.objects.filter(
                option_filter,
                datetime__lte=target_date,
                portfolio=single_portfolio,
            )
            .distinct('security')
            .select_related('security')
            .prefetch_related('security__option_detail')
        )

        owned_options = [change.security for change in security_changes]

        option_analyzers = [
            PortfolioSecurityAnalyzer(
                target_datetime=target_date,
                security=security,
                portfolio=single_portfolio,
            )
            for security in owned_options
        ]
        for analyzer in option_analyzers:
            analyzer.calculate_all()

        serializer = OptionSecurityPerformanceSerializer(
            [analyzer.security_performance for analyzer in option_analyzers], many=True
        )

        portfolio_analyzer = PortfolioPerformanceAnalyzer(
            single_portfolio, target_date=target_date
        )
        portfolio_analyzer.calculate_all()

        exporter = OptionPDFExporter(
            value_of_stocks_minus_commission=portfolio_analyzer.nav_components.value_of_stocks_minus_commission,
            aum_minus_commission=portfolio_analyzer.nav_components.aum_minus_commission,
            total_nav_minus_commission=portfolio_analyzer.nav_components.total_nav_minus_commission,
            serialized_data=serializer.data,
            title='',
        )

        snapshot.assert_match(list(exporter.get_formatted_data()))


class TestOptionPDFExporterAPI:
    @pytest.mark.django_db()
    def test_portfolioWithOptionsExists_optionPDFExportAPICalled_correctResponseReturned(
        self,
        api_client_with_auth_header,
        single_portfolio,
        all_actions,
    ):
        response = api_client_with_auth_header.get(
            reverse(
                'portfolios:securities:options-pdf-export',
                kwargs={'portfolio_uuid': single_portfolio.uuid},
            )
            + '?target_date=2030-12-10'
        )
        assert response.status_code == status.HTTP_200_OK
        assert (
            response.get('Content-Disposition')
            == 'attachment; filename="Option-Report-at-1409-09-19.pdf"'
        )

    @pytest.mark.django_db()
    def test_userNotOwnerOfPortfolio_optionPDFExportAPICalled_errorReturned(
        self,
        snapshot,
        random_ass_api_client,
        single_portfolio,
    ):
        response = random_ass_api_client.get(
            reverse(
                'portfolios:securities:options-pdf-export',
                kwargs={'portfolio_uuid': single_portfolio.uuid},
            )
            + '?target_date=2030-12-10'
        )
        assert response.status_code == status.HTTP_404_NOT_FOUND
        snapshot.assert_match(response.content)

    @pytest.mark.django_db()
    def test_portfolioExists_optionPDFExportAPICalledWithWrongUUID_errorReturned(
        self,
        snapshot,
        api_client_with_auth_header,
        single_portfolio,
        all_actions,
    ):
        response = api_client_with_auth_header.get(
            reverse(
                'portfolios:securities:options-pdf-export',
                kwargs={'portfolio_uuid': 'f9a81ad9-3a66-4a30-879d-d2aaa58bd4ff'},
            )
            + '?target_date=2030-12-10'
        )
        assert response.status_code == status.HTTP_404_NOT_FOUND
        snapshot.assert_match(response.content)

    @pytest.mark.django_db()
    @mock.patch('django.utils.timezone.now')
    def test_portfolioWithOptionssExists_optionPDFExportAPICalledWithoutSpecifingDate_responseReturnedWithoutError(
        self,
        mocked_timezone,
        api_client_with_auth_header,
        single_portfolio,
        all_actions,
    ):
        mocked_timezone.return_value = datetime.datetime(
            2023, 11, 1, 12, 0, 0, tzinfo=pytz.utc
        )

        response = api_client_with_auth_header.get(
            reverse(
                'portfolios:securities:options-pdf-export',
                kwargs={'portfolio_uuid': single_portfolio.uuid},
            )
        )
        assert response.status_code == status.HTTP_200_OK
        assert (
            response.get('Content-Disposition')
            == 'attachment; filename="Option-Report-at-1402-08-10.pdf"'
        )

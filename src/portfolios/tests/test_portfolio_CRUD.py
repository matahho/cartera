import zoneinfo
import pytest
from django.utils import timezone
from model_bakery import baker
from rest_framework import status
from rest_framework.reverse import reverse
from actions.deposits.models import Deposit
from portfolios.models import Portfolio
from portfolios.models.portfolio import PortfolioStatusChoice, PortfolioAccess


class TestPortfolioAPI:
    @pytest.mark.django_db()
    def test_getPortfolioList_noCondition_shouldPass(
        self, api_client_with_auth_header, portfolios, snapshot
    ):
        response = api_client_with_auth_header.get(reverse('portfolios:portfolio-list'))
        assert response.status_code == 200
        snapshot.assert_match(response.content)

    @pytest.mark.django_db()
    def test_postPortfolio_createWithName_shouldPass(
        self, api_client_with_auth_header, portfolios
    ):
        response = api_client_with_auth_header.post(
            reverse('portfolios:portfolio-list'),
            data={'name': 'created_portfolio', 'bourse_code': 'someCode'},
        )

        assert response.status_code == 201

        response = api_client_with_auth_header.get(reverse('portfolios:portfolio-list'))
        assert response.status_code == 200
        assert len(response.data) == 6
        assert response.data[0]['name'] == 'created_portfolio'
        assert response.data[0]['bourse_code'] == 'someCode'

    @pytest.mark.django_db()
    def test_postPortfolio_createPortfolioManagerAsInput_portfolioManagerInputIgnored(
        self,
        api_client_with_auth_header,
        snapshot,
        user,
    ):
        response = api_client_with_auth_header.post(
            reverse('portfolios:portfolio-list'),
            data={'name': 'created_portfolio', 'portfolio_manager': 2},
        )

        assert response.status_code == 201

        api_client_with_auth_header.get(reverse('portfolios:portfolio-list'))
        assert Portfolio.objects.first().portfolio_manager == user

    @pytest.mark.django_db()
    def test_postPortfolio_createWithExistingName_errorReturned(
        self, api_client_with_auth_header, portfolios, snapshot
    ):
        response = api_client_with_auth_header.post(
            reverse('portfolios:portfolio-list'), data={'name': portfolios[0].name}
        )

        assert response.status_code == 400
        snapshot.assert_match(response.content)

    @pytest.mark.django_db()
    def test_patchPortfolio_updateWithName_shouldPass(
        self, api_client_with_auth_header, portfolios
    ):
        PortfolioAccess.objects.all().update(has_edit_access=True)
        portfolio_uuid = portfolios[0].uuid
        response = api_client_with_auth_header.patch(
            f'{reverse("portfolios:portfolio-list")}{portfolio_uuid}/',
            data={'name': 'updated_portfolio'},
        )

        assert response.status_code == 200

        response = api_client_with_auth_header.get(reverse('portfolios:portfolio-list'))

        assert response.status_code == 200
        assert len(response.data) == 5
        assert response.data[-1]['name'] == 'updated_portfolio'
        for i, portfo in enumerate(response.data[:-1]):
            assert portfo['name'] == f'porfto{4 - i}'

    @pytest.mark.django_db()
    def test_userWithNoEditPortfolioAccess_updateWithName_errorReturned(
        self, api_client_with_auth_header, portfolios, snapshot
    ):
        PortfolioAccess.objects.all().update(has_edit_access=False)
        portfolio_uuid = portfolios[0].uuid
        response = api_client_with_auth_header.patch(
            f'{reverse("portfolios:portfolio-list")}{portfolio_uuid}/',
            data={'name': 'updated_portfolio'},
        )

        assert response.status_code == status.HTTP_403_FORBIDDEN
        snapshot.assert_match(response.content)

        response = api_client_with_auth_header.get(reverse('portfolios:portfolio-list'))

        assert response.status_code == 200
        assert len(response.data) == 5
        assert response.data[-1]['name'] == 'porfto0'
        for i, portfo in enumerate(response.data[:-1]):
            assert portfo['name'] == f'porfto{4 - i}'

    @pytest.mark.django_db()
    def test_userWithNoEditPortfolioAccess_deleteAPICalled_errorReturned(
        self, api_client_with_auth_header, portfolios, snapshot
    ):
        PortfolioAccess.objects.all().update(has_edit_access=True)
        PortfolioAccess.objects.all().update(has_edit_access=False)
        portfolio_uuid = portfolios[0].uuid
        response = api_client_with_auth_header.delete(
            f'{reverse("portfolios:portfolio-list")}{portfolio_uuid}/',
            data={'name': 'updated_portfolio'},
        )

        assert response.status_code == status.HTTP_403_FORBIDDEN
        snapshot.assert_match(response.content)
        response = api_client_with_auth_header.get(reverse('portfolios:portfolio-list'))

        assert response.status_code == 200
        assert len(response.data) == 5

    @pytest.mark.django_db()
    def test_patchPortfolio_updateWithBourseCode_bourseCodeUpdatedCorrectly(
        self, api_client_with_auth_header, portfolios
    ):
        PortfolioAccess.objects.all().update(has_edit_access=True)
        portfolio_uuid = portfolios[0].uuid
        response = api_client_with_auth_header.patch(
            f'{reverse("portfolios:portfolio-list")}{portfolio_uuid}/',
            data={'bourse_code': 'new_bourse_code'},
        )

        assert response.status_code == 200

        response = api_client_with_auth_header.get(reverse('portfolios:portfolio-list'))

        assert response.status_code == 200
        assert len(response.data) == 5
        assert response.data[-1]['bourse_code'] == 'new_bourse_code'
        for i, portfo in enumerate(response.data[:-1]):
            assert portfo['bourse_code'] == f'bourse_code{4 - i}'

    @pytest.mark.django_db()
    def test_portfolioExists_updatePortfolioAPIWithNewStatusCalled_portfolioUpdatedCorrectly(
        self, api_client_with_auth_header, portfolios, snapshot
    ):
        PortfolioAccess.objects.all().update(has_edit_access=True)
        portfolio_uuid = portfolios[0].uuid
        response = api_client_with_auth_header.patch(
            f'{reverse("portfolios:portfolio-list")}{portfolio_uuid}/',
            data={'status': PortfolioStatusChoice.INACTIVE},
        )
        portfolios[0].refresh_from_db()
        assert response.status_code == status.HTTP_200_OK
        assert portfolios[0].status == PortfolioStatusChoice.INACTIVE
        snapshot.assert_match(response.content)

        portfolio_uuid = portfolios[0].uuid
        response = api_client_with_auth_header.patch(
            f'{reverse("portfolios:portfolio-list")}{portfolio_uuid}/',
            data={'status': PortfolioStatusChoice.CHECKOUT_IN_PROGRESS},
        )
        portfolios[0].refresh_from_db()
        assert response.status_code == status.HTTP_200_OK
        assert portfolios[0].status == PortfolioStatusChoice.CHECKOUT_IN_PROGRESS
        snapshot.assert_match(response.content)

    @pytest.mark.django_db()
    def test_portfolioExists_updatePortfolioGETAPICalledWithFilters_correctReponseReturned(
        self, api_client_with_auth_header, portfolios, snapshot
    ):
        target_portfolio = portfolios[0]
        target_portfolio.status = PortfolioStatusChoice.INACTIVE
        target_portfolio.save(update_fields=['status'])
        response = api_client_with_auth_header.get(
            reverse('portfolios:portfolio-list')
            + f'?status={PortfolioStatusChoice.INACTIVE}',
        )
        assert response.status_code == status.HTTP_200_OK
        assert len(response.json()) == 1

        snapshot.assert_match(response.content)

        target_portfolio.status = PortfolioStatusChoice.CHECKOUT_IN_PROGRESS
        target_portfolio.save(update_fields=['status'])
        response = api_client_with_auth_header.get(
            reverse('portfolios:portfolio-list')
            + f'?status={PortfolioStatusChoice.CHECKOUT_IN_PROGRESS}',
        )
        assert response.status_code == status.HTTP_200_OK
        assert len(response.json()) == 1
        snapshot.assert_match(response.content)

        response = api_client_with_auth_header.get(
            reverse('portfolios:portfolio-list')
            + f'?status={PortfolioStatusChoice.ACTIVE}',
        )
        assert response.status_code == status.HTTP_200_OK
        assert len(response.json()) == len(portfolios) - 1
        snapshot.assert_match(response.content)


class TestPortfolioWithStatisticsAPI:
    @pytest.mark.django_db()
    def test_getPortfolioWithStatisticsList_noCondition_shouldPass(
        self, api_client_with_auth_header, portfolios, snapshot
    ):
        baker.make(
            'portfolios.PortfolioStatistics',
            portfolio=portfolios[0],
            aum=1000,
            monthly_twrr=0.1,
            annual_twrr=0.2,
            units=10,
            total_nav=1990,
        )
        Deposit.objects.create_manual(
            portfolio=portfolios[0],
            datetime=timezone.now().astimezone(tz=zoneinfo.ZoneInfo('Asia/Tehran')),
            issuance_nav_per_unit=100,
            issued_units=90,
        )
        response = api_client_with_auth_header.get(
            reverse('portfolios:with-statistics-list')
        )
        assert response.status_code == 200
        snapshot.assert_match(response.content)

import pytest
from model_bakery import baker
from rest_framework import status
from rest_framework.reverse import reverse

from portfolios.models.portfolio import PortfolioAccess
from securities.models import Security, SecurityFilter


class TestSecurityFilterAPI:
    @staticmethod
    def get_list_url(portfolio):
        return reverse(
            'portfolios:securities:filters-list',
            kwargs={'portfolio_uuid': portfolio.uuid},
        )

    @staticmethod
    def get_detail_url(portfolio, security_filter):
        return reverse(
            'portfolios:securities:filters-detail',
            kwargs={
                'portfolio_uuid': portfolio.uuid,
                'security_filter_uuid': security_filter.uuid,
            },
        )

    @pytest.mark.django_db()
    def test_portfolioExists_securityFilterCreateAPICalled_filterCreated(
        self, single_portfolio, securities, api_client_with_auth_header, snapshot
    ):
        response = api_client_with_auth_header.post(
            self.get_list_url(single_portfolio),
            data={
                'name': 'Growth stocks',
                'securities': [securities[0].enigma_id, securities[1].enigma_id],
            },
            format='json',
        )

        security_filter = SecurityFilter.objects.get()
        assert response.status_code == status.HTTP_201_CREATED
        assert security_filter.portfolio == single_portfolio
        assert security_filter.name == 'Growth stocks'
        assert list(security_filter.securities.order_by('id')) == securities[:2]
        assert response.data == {
            'id': str(security_filter.uuid),
            'name': 'Growth stocks',
            'securities': [securities[0].enigma_id, securities[1].enigma_id],
        }

    @pytest.mark.django_db()
    def test_portfolioExists_securityFilterCreateAPICalledWithoutSecurities_errorReturned(
        self, single_portfolio, api_client_with_auth_header
    ):
        response = api_client_with_auth_header.post(
            self.get_list_url(single_portfolio),
            data={'name': 'Growth stocks'},
            format='json',
        )

        assert response.status_code == status.HTTP_400_BAD_REQUEST
        assert SecurityFilter.objects.count() == 0
        assert 'securities' in response.data

    @pytest.mark.django_db()
    def test_portfolioExists_securityFilterCreateAPICalledWithEmptySecurities_errorReturned(
        self, single_portfolio, api_client_with_auth_header
    ):
        response = api_client_with_auth_header.post(
            self.get_list_url(single_portfolio),
            data={'name': 'Growth stocks', 'securities': []},
            format='json',
        )

        assert response.status_code == status.HTTP_400_BAD_REQUEST
        assert SecurityFilter.objects.count() == 0
        assert response.data == {'securities': ['This list may not be empty.']}

    @pytest.mark.django_db()
    def test_multiplePortfolioFiltersExist_securityFilterListAPICalled_currentPortfolioFiltersReturned(
        self, single_portfolio, securities, api_client_with_auth_header, user
    ):
        current_filter = baker.make(
            'securities.SecurityFilter',
            portfolio=single_portfolio,
            name='Current portfolio filter',
        )
        current_filter.securities.set([securities[0]])
        other_portfolio = baker.make('portfolios.Portfolio', portfolio_manager=user)
        PortfolioAccess.objects.create(
            user=user,
            portfolio=other_portfolio,
            has_edit_access=True,
        )
        other_filter = baker.make(
            'securities.SecurityFilter',
            portfolio=other_portfolio,
            name='Other portfolio filter',
        )
        other_filter.securities.set([securities[1]])

        response = api_client_with_auth_header.get(self.get_list_url(single_portfolio))

        assert response.status_code == status.HTTP_200_OK
        assert response.data == [
            {
                'id': str(current_filter.uuid),
                'name': 'Current portfolio filter',
                'securities': [securities[0].enigma_id],
            }
        ]

    @pytest.mark.django_db()
    def test_portfolioFilterExists_securityFilterRetrieveAPICalled_filterReturned(
        self, single_portfolio, securities, api_client_with_auth_header
    ):
        security_filter = baker.make(
            'securities.SecurityFilter',
            portfolio=single_portfolio,
            name='Growth stocks',
        )
        security_filter.securities.set([securities[0], securities[1]])

        response = api_client_with_auth_header.get(
            self.get_detail_url(single_portfolio, security_filter)
        )

        assert response.status_code == status.HTTP_200_OK
        assert response.data == {
            'id': str(security_filter.uuid),
            'name': 'Growth stocks',
            'securities': [securities[0].enigma_id, securities[1].enigma_id],
        }

    @pytest.mark.django_db()
    def test_portfolioFilterExists_securityFilterPatchAPICalled_securitiesReplaced(
        self, single_portfolio, securities, api_client_with_auth_header
    ):
        security_filter = baker.make(
            'securities.SecurityFilter',
            portfolio=single_portfolio,
            name='Growth stocks',
        )
        security_filter.securities.set([securities[0], securities[1]])

        response = api_client_with_auth_header.patch(
            self.get_detail_url(single_portfolio, security_filter),
            data={'securities': [securities[2].enigma_id]},
            format='json',
        )

        security_filter.refresh_from_db()
        assert response.status_code == status.HTTP_200_OK
        assert list(security_filter.securities.all()) == [securities[2]]
        assert response.data == {
            'id': str(security_filter.uuid),
            'name': 'Growth stocks',
            'securities': [securities[2].enigma_id],
        }

    @pytest.mark.django_db()
    def test_portfolioFilterExists_securityFilterPatchAPICalledWithoutSecurities_nameUpdated(
        self, single_portfolio, securities, api_client_with_auth_header
    ):
        security_filter = baker.make(
            'securities.SecurityFilter',
            portfolio=single_portfolio,
            name='Growth stocks',
        )
        security_filter.securities.set([securities[0], securities[1]])

        response = api_client_with_auth_header.patch(
            self.get_detail_url(single_portfolio, security_filter),
            data={'name': 'Dividend stocks'},
            format='json',
        )

        security_filter.refresh_from_db()
        assert response.status_code == status.HTTP_200_OK
        assert security_filter.name == 'Dividend stocks'
        assert list(security_filter.securities.order_by('id')) == securities[:2]
        assert response.data == {
            'id': str(security_filter.uuid),
            'name': 'Dividend stocks',
            'securities': [securities[0].enigma_id, securities[1].enigma_id],
        }

    @pytest.mark.django_db()
    def test_portfolioFilterExists_securityFilterPatchAPICalledWithEmptySecurities_errorReturned(
        self, single_portfolio, securities, api_client_with_auth_header
    ):
        security_filter = baker.make(
            'securities.SecurityFilter',
            portfolio=single_portfolio,
            name='Growth stocks',
        )
        security_filter.securities.set([securities[0], securities[1]])

        response = api_client_with_auth_header.patch(
            self.get_detail_url(single_portfolio, security_filter),
            data={'securities': []},
            format='json',
        )

        security_filter.refresh_from_db()
        assert response.status_code == status.HTTP_400_BAD_REQUEST
        assert list(security_filter.securities.order_by('id')) == securities[:2]
        assert response.data == {'securities': ['This list may not be empty.']}

    @pytest.mark.django_db()
    def test_portfolioFilterExists_securityFilterDeleteAPICalled_filterDeleted(
        self, single_portfolio, securities, api_client_with_auth_header
    ):
        security_filter = baker.make(
            'securities.SecurityFilter',
            portfolio=single_portfolio,
            name='Growth stocks',
        )
        security_filter.securities.set([securities[0], securities[1]])

        response = api_client_with_auth_header.delete(
            self.get_detail_url(single_portfolio, security_filter)
        )

        assert response.status_code == status.HTTP_204_NO_CONTENT
        assert SecurityFilter.objects.count() == 0
        assert Security.objects.count() == len(securities)

    @pytest.mark.django_db()
    def test_portfolioFilterExists_securityFilterListAPICalled_dataReturned(
        self,
        single_portfolio,
        api_client_with_auth_header,
        security_filter,
        security_filter_2,
        snapshot,
    ):
        response = api_client_with_auth_header.get(self.get_list_url(single_portfolio))

        assert response.status_code == status.HTTP_200_OK
        assert snapshot == response.content

    @pytest.mark.django_db()
    def test_portfolioFilterExists_createFilterWithSameNameForSamePortfolio_errorReturned(
        self,
        single_portfolio,
        api_client_with_auth_header,
        security_filter,
        securities,
        snapshot,
    ):
        response = api_client_with_auth_header.post(
            self.get_list_url(single_portfolio),
            data={
                'name': security_filter.name,
                'securities': [securities[0].enigma_id, securities[1].enigma_id],
            },
            format='json',
        )

        assert response.status_code == status.HTTP_400_BAD_REQUEST
        assert snapshot == response.content
        assert SecurityFilter.objects.count() == 1

    @pytest.mark.django_db()
    def test_portfolioFilterExists_createFilterWithSameNameForDifferentPortfolio_createdOK(
        self,
        portfolios,
        user,
        api_client_with_auth_header,
        security_filter,
        securities,
    ):
        PortfolioAccess.objects.filter(user=user).update(has_edit_access=True)
        response = api_client_with_auth_header.post(
            self.get_list_url(portfolios[0]),
            data={
                'name': security_filter.name,
                'securities': [securities[0].enigma_id, securities[1].enigma_id],
            },
            format='json',
        )

        assert response.status_code == status.HTTP_201_CREATED
        assert SecurityFilter.objects.count() == 2
        assert SecurityFilter.objects.filter(
            portfolio=portfolios[0], name=security_filter.name
        ).exists()

import pytest
from portfolios.api.v1.urls import urlpatterns as portfolios_urls
from drf_spectacular.generators import EndpointEnumerator


@pytest.mark.django_db()
class TestXtraPortfolio:
    def test_portfolioActionsUrlExists_callPUTMethodOnAllActions_noneOfTheActionsProvidedPUTMethod(
        self, api_client_with_auth_header, single_portfolio
    ):
        enumerator = EndpointEnumerator()
        for view_func in enumerator.get_api_endpoints(patterns=portfolios_urls):
            assert (
                view_func[2].lower() != 'put'
            ), f'Found a PUT method in {view_func[3].cls}'

import pytest

from portfolios.api.permissions import BaseAccessPortfolioPermission
from portfolios.api.v1.urls import urlpatterns as portfolios_urls
from drf_spectacular.generators import EndpointEnumerator


@pytest.mark.django_db()
class TestXtraPortfolio:
    def test_no_put_in_portfolio_views(
        self, api_client_with_auth_header, single_portfolio
    ):
        enumerator = EndpointEnumerator()
        for view_func in enumerator.get_api_endpoints(patterns=portfolios_urls):
            assert (
                view_func[2].lower() != 'put'
            ), f'Found a PUT method in {view_func[3].cls}'

    def test_no_forbidden_permission_class_used(
        self, api_client_with_auth_header, single_portfolio
    ):
        enumerator = EndpointEnumerator()
        for view_func in enumerator.get_api_endpoints(patterns=portfolios_urls):
            assert (
                BaseAccessPortfolioPermission not in view_func[3].cls.permission_classes
            ), f'BaseAccessPortfolioPermission used in {view_func[3].cls.__name__}'

import pytest
from django.db import IntegrityError
from model_bakery import baker
from portfolio.tests.fixtures import single_portfolio
from accounts.tests.fixtures import portfolio_manager

@pytest.fixture
def security():
    return baker.make(
        'securities.Security'
    )


class TestSecurityAggregation:
    @pytest.mark.django_db()
    def test_securityAggregationCreation_objectWithPortfolioAndSecurityAlreadyExists_integrityErrorRaised(
            self,
            single_portfolio,
            security
    ):
        baker.make(
            'securities.SecurityAggregation',
            security=security,
            portfolio=single_portfolio
        )
        with pytest.raises(IntegrityError):
            baker.make(
                'securities.SecurityAggregation',
                security=security,
                portfolio=single_portfolio
            )


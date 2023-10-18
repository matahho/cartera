import pytest
from django.db import IntegrityError
from model_bakery import baker


@pytest.fixture
def security():
    return baker.make('securities.Security', enigma_id='6985')


class TestSecurityAggregation:
    @pytest.mark.django_db()
    def test_securityAggregationCreation_objectWithPortfolioAndSecurityAlreadyExists_integrityErrorRaised(
        self, single_portfolio, security
    ):
        baker.make(
            'securities.SecurityAggregation',
            security=security,
            portfolio=single_portfolio,
        )
        with pytest.raises(IntegrityError):
            baker.make(
                'securities.SecurityAggregation',
                security=security,
                portfolio=single_portfolio,
            )

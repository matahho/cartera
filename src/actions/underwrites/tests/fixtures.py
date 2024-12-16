from datetime import datetime
import pytest
from model_bakery import baker
from actions.underwrites.models import UnderwriteConversion
from securities.models import SecurityChange
from securities.models.security import SecurityTypeChoices
from securities.models.underwrite_details import UnderwriteDetails


@pytest.fixture
def underwrite_security(determined_security):
    security_ = baker.make(
        'securities.Security',
        name='underwrites-foo',
        symbol='underwrites-bar',
        enigma_id='underwrite_enigma_id',
        industry_code=1,
        security_type=SecurityTypeChoices.STOCK,
    )
    UnderwriteDetails.objects.create(
        security=security_,
        underlying_asset=determined_security,
        conversion_date=datetime(2024, 6, 1, 12, 0),
    )
    return security_


@pytest.fixture
def underwrite_conversion(
    single_portfolio, determined_security, underwrite_security, dummy_action
):
    SecurityChange.objects.create(
        security=underwrite_security,
        portfolio=single_portfolio,
        datetime=datetime(2023, 10, 10, 12, 0, 0),
        volume_change=10,
        action=dummy_action,
    )
    return UnderwriteConversion.objects.create_manual(
        datetime=UnderwriteDetails.objects.get(
            security=underwrite_security
        ).conversion_date,
        underwrite_security=underwrite_security,
        underlying_asset=determined_security,
        portfolio=single_portfolio,
        uuid='64c4d0f9-0bf8-4632-aecb-5f429407180e',
        volume=10,
    )

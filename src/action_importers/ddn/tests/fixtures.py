import datetime

import pytest
from model_bakery import baker

from action_importers.ddn.models import DDNImportStatusChoices


@pytest.fixture
def ddn_import_request(single_portfolio):
    return baker.make(
        'ddn.DDNImportRequest',
        portfolio=single_portfolio,
        id='c502ded7-7b1f-4e12-8350-542f022ce118',
        status=DDNImportStatusChoices.PENDING,
        created=datetime.datetime(2024, 1, 1, 12, 12, 12),
    )

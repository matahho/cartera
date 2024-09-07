import datetime

import pytest
from model_bakery import baker

from action_importers.ddn.models import DDNImportStatusChoices, DDNImportRequest
from securities.models.security import SecurityTypeChoices


@pytest.fixture
def ddn_import_request(single_portfolio) -> DDNImportRequest:
    return baker.make(
        'ddn.DDNImportRequest',
        portfolio=single_portfolio,
        uuid='c502ded7-7b1f-4e12-8350-542f022ce118',
        status=DDNImportStatusChoices.PENDING,
        created=datetime.datetime(2024, 1, 1, 12, 12, 12),
        import_file='http://testserver/f9a81ad9-3a66-4a30-879d-d2aaa58bd3ff/mock_file_MKC438I.xlsx',
    )


@pytest.fixture
def ddn_securities():
    return [
        baker.make(
            'securities.Security',
            symbol='Asia',
            symbol_12chars='IRO1ASIA0001',
            industry_code=1,
            security_type=SecurityTypeChoices.STOCK,
        ),
        baker.make(
            'securities.Security',
            symbol='Akhaber',
            symbol_12chars='IRO1MKBT0001',
            industry_code=1,
            security_type=SecurityTypeChoices.STOCK,
        ),
        baker.make(
            'securities.Security',
            symbol='Shapna',
            symbol_12chars='IRO1PNES0001',
            industry_code=1,
            security_type=SecurityTypeChoices.STOCK,
        ),
    ]


@pytest.fixture
def ddn_json_records(ddn_securities):
    return [
        {
            'security_symbol': ddn_securities[i % 3].symbol,
            'security_symbol_12chars': ddn_securities[i % 3].symbol_12chars,
            'date_str': '1398/05/26',
            'buy_volume': (i % 2) * 100,
            'sale_volume': (1 - i % 2) * 100,
            'buy_average_price': (i % 2) * 50,
            'sale_average_price': (1 - i % 2) * 40,
        }
        for i in range(20)
    ]

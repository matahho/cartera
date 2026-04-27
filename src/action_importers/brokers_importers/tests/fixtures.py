import datetime
import pytest
from model_bakery import baker

from action_importers.brokers_importers.models import BrokerTradeImportRequest
from action_importers.utils import ImportStatusChoices


@pytest.fixture
def sahra_import_request(single_portfolio, broker) -> BrokerTradeImportRequest:
    return baker.make(
        'brokers_importers.BrokerTradeImportRequest',
        portfolio=single_portfolio,
        apply_capital_raise=False,
        apply_dps=False,
        uuid='e29311a0-7040-404e-917c-d6338636a446',
        status=ImportStatusChoices.PENDING,
        created=datetime.datetime(2024, 1, 1, 12, 12, 12),
        import_file='http://testserver/3bd675c8-5322-405c-b956-c61171f59eb3/mock_file_MKC438I.xlsx',
        broker=broker,
    )


@pytest.fixture
def sahra_trade_json_records(ddn_securities):
    list_of_records = []
    for i in range(1, 11):
        description_builder = ''
        description_builder += 'خريد ' if i % 2 == 0 else 'فروش '
        description_builder += str(i * 1000 + i)
        description_builder += f' سهم شرکت {ddn_securities[i%3].symbol} '
        description_builder += f'متوسط {i* 100} ريال '
        list_of_records.append(
            {
                'date_str': '1404/11/25',
                'description': description_builder,
                'debtor': -1_000_000 * i if i % 2 == 0 else 0,
                'creditor': 1_000_000 * i if i % 2 == 1 else 0,
            }
        )
    return list_of_records

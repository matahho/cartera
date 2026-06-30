import datetime

import pytest
from model_bakery import baker

from securities import utils as security_utils
from securities.models import SecurityMarketChangeLog, SecurityFilter
from securities.models.market_change_log import MarketChoice
from securities.models.option_details import OptionTypeChoices
from securities.models.security import SecurityTypeChoices
from securities.repository import SecurityRepository


@pytest.fixture(autouse=True)
def clear_security_repo():
    SecurityRepository._instances = {}


@pytest.fixture
def securities():
    return [
        baker.make(
            'securities.Security',
            name=f'security No.{index}',
            symbol=f'sec-{index}',
            enigma_id=f'I_have_{index}_dogs',
            industry_code=1,
            security_type=SecurityTypeChoices.STOCK,
        )
        for index in range(5)
    ]


@pytest.fixture
def determined_security():
    return baker.make(
        'securities.Security',
        name='foo',
        symbol='bar',
        enigma_id='an_id_is_here',
        industry_code=1,
        security_type=SecurityTypeChoices.STOCK,
    )


@pytest.fixture
def fara_bourse_security():
    sec = baker.make(
        'securities.Security',
        name='fara sec',
        symbol='faraSec',
        enigma_id='fara_sec_id',
        industry_code=1,
        security_type=SecurityTypeChoices.STOCK,
    )
    SecurityMarketChangeLog.objects.create(
        security=sec,
        date=datetime.date(1900, 1, 1),
        active_market=MarketChoice.FARA_BOURSE,
    )
    return sec


@pytest.fixture
def commodity_security():
    return baker.make(
        'securities.Security',
        name='foo-commodity',
        symbol='barCommodity',
        enigma_id='a_commodity_is_here',
        industry_code=1,
        security_type=SecurityTypeChoices.COMMODITY,
    )


@pytest.fixture
def determined_security_with_market(determined_security):
    return SecurityRepository().get_by_id(determined_security.id)


@pytest.fixture
def out_of_exchange_stock_security():
    return baker.make(
        'securities.Security',
        name='foo_out_stock',
        symbol='bar_out_stock',
        enigma_id='an_id_is_here_out_stock',
        industry_code=1,
        security_type=SecurityTypeChoices.OUT_OF_EXCHANGE_STOCK,
    )


@pytest.fixture
def out_of_exchange_fund_security():
    return baker.make(
        'securities.Security',
        name='foo_out_fund',
        symbol='bar_out_fund',
        enigma_id='an_id_is_here_out_fund',
        industry_code=1,
        security_type=SecurityTypeChoices.OUT_OF_EXCHANGE_FUND,
    )


@pytest.fixture()
def industry_one_security():
    return baker.make(
        'securities.Security',
        enigma_id='6985',
        symbol='das',
        industry_code=1,
        name='sec1',
        security_type=SecurityTypeChoices.STOCK,
    )


@pytest.fixture()
def industry_two_security():
    return baker.make(
        'securities.Security',
        enigma_id='6986',
        symbol='dast',
        industry_code=14,
        name='sec2',
        security_type=SecurityTypeChoices.STOCK,
    )


@pytest.fixture()
def null_industry_security():
    return baker.make(
        'securities.Security',
        enigma_id='61986',
        symbol='dast',
        industry_code=None,
        name='sec22',
        security_type=SecurityTypeChoices.OUT_OF_EXCHANGE_FUND,
    )


@pytest.fixture()
def stock_right_security_with_original_security(determined_security):
    return baker.make(
        'securities.Security',
        enigma_id='9090',
        symbol=determined_security.symbol + security_utils.STOCK_RIGHT_SYMBOL_LAST_CHAR,
        industry_code=14,
        name='sec2-stock-right',
        security_type=SecurityTypeChoices.STOCK_RIGHT,
    )


@pytest.fixture()
def stock_right_security_without_original_security():
    return baker.make(
        'securities.Security',
        enigma_id='9091',
        symbol='unluck' + security_utils.STOCK_RIGHT_SYMBOL_LAST_CHAR,
        industry_code=1,
        name='poor-lonely-stock-right',
        security_type=SecurityTypeChoices.STOCK_RIGHT,
    )


@pytest.fixture()
def put_security_900(determined_security):
    sec = baker.make(
        'securities.Security',
        enigma_id='9089',
        symbol='ط' + 'unluck',
        industry_code=1,
        name='putin-stock',
        security_type=SecurityTypeChoices.OPTION,
    )
    baker.make(
        'securities.OptionDetail',
        security=sec,
        underlying_asset=determined_security,
        contract_size=1000,
        expiration_date=datetime.date(2024, 1, 1),
        strike_price=900,
        option_type=OptionTypeChoices.PUT,
    )
    return sec


@pytest.fixture()
def insurer_security_900(determined_security):
    sec = baker.make(
        'securities.Security',
        enigma_id='9082',
        symbol='ه' + 'unluck',
        industry_code=1,
        name='putin-stock',
        security_type=SecurityTypeChoices.INSURER_OPTION,
    )
    baker.make(
        'securities.OptionDetail',
        security=sec,
        underlying_asset=determined_security,
        contract_size=1000,
        expiration_date=datetime.date(2024, 1, 1),
        strike_price=900,
        option_type=OptionTypeChoices.PUT,
    )
    return sec


@pytest.fixture()
def call_security_1100(determined_security):
    sec = baker.make(
        'securities.Security',
        enigma_id='9029',
        symbol='ض' + 'unluck',
        industry_code=1,
        name='pullout-stock',
        security_type=SecurityTypeChoices.OPTION,
    )
    baker.make(
        'securities.OptionDetail',
        security=sec,
        underlying_asset=determined_security,
        contract_size=1000,
        expiration_date=datetime.date(2024, 1, 1),
        strike_price=1100,
        option_type=OptionTypeChoices.CALL,
    )
    return sec


@pytest.fixture()
def fund_security():
    return baker.make(
        'securities.Security',
        name='fund_sec',
        symbol='fund1',
        enigma_id='394',
        industry_code=90,
        security_type=SecurityTypeChoices.FUND,
    )


@pytest.fixture()
def bond_security():
    return baker.make(
        'securities.Security',
        name='bond_sec',
        symbol='bond1',
        enigma_id='395',
        industry_code=33,
        security_type=SecurityTypeChoices.BOND,
    )


@pytest.fixture()
def security_filter(securities, single_portfolio):
    a_filter = SecurityFilter.objects.create(
        portfolio=single_portfolio,
        name='A filter',
        uuid='892dccda-18a5-4e8e-8b46-a3d64a9bf3db',
    )
    for i in range(len(securities)):
        if i % 2 == 0:
            a_filter.securities.add(securities[i])
    return a_filter


@pytest.fixture()
def security_filter_2(securities, single_portfolio):
    a_filter = SecurityFilter.objects.create(
        portfolio=single_portfolio,
        name='Another filter',
        uuid='899dccda-18a5-4e8e-8b46-a3d64a9bf1db',
    )
    for i in range(len(securities)):
        if i % 2 == 1:
            a_filter.securities.add(securities[i])
    return a_filter

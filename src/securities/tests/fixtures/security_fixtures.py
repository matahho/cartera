import pytest
from model_bakery import baker
from securities import utils as security_utils


@pytest.fixture
def securities():
    return [
        baker.make(
            'securities.Security',
            name=f'security No.{index}',
            symbol=f'sec-{index}',
            enigma_id=f'I_have_{index}_dogs',
            industry_code=1,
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
    )


@pytest.fixture()
def industry_one_security():
    return baker.make(
        'securities.Security',
        enigma_id='6985',
        symbol='das',
        industry_code=1,
        name='sec1',
    )


@pytest.fixture()
def industry_two_security():
    return baker.make(
        'securities.Security',
        enigma_id='6986',
        symbol='dast',
        industry_code=14,
        name='sec2',
    )


@pytest.fixture()
def stock_right_security_with_original_security(determined_security):
    return baker.make(
        'securities.Security',
        enigma_id='9090',
        symbol=determined_security.symbol + security_utils.STOCK_RIGHT_SYMBOL_LAST_CHAR,
        industry_code=14,
        name='sec2-stock-right',
    )


@pytest.fixture()
def stock_right_security_without_original_security():
    return baker.make(
        'securities.Security',
        enigma_id='9091',
        symbol='unluck' + security_utils.STOCK_RIGHT_SYMBOL_LAST_CHAR,
        industry_code=1,
        name='poor-lonely-stock-right',
    )


@pytest.fixture()
def put_security():
    return baker.make(
        'securities.Security',
        enigma_id='9089',
        symbol=security_utils.PUT_SYMBOL_FIRST_CHAR + 'unluck',
        industry_code=1,
        name='putin-stock',
    )


@pytest.fixture()
def call_security():
    return baker.make(
        'securities.Security',
        enigma_id='9029',
        symbol=security_utils.CALL_SYMBOL_FIRST_CHAR + 'unluck',
        industry_code=1,
        name='pullout-stock',
    )

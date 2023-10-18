import pytest
from model_bakery import baker


@pytest.fixture
def securities():
    return [
        baker.make(
            'securities.Security',
            name=f'security No.{index}',
            symbol=f'sec-{index}',
            enigma_id=f'I_have_{index}_dogs',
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
    )

import pytest
from model_bakery import baker


@pytest.fixture
def securities():
    return [
        baker.make(
            'securities.Security', name=f'security No.{index}', symbol=f'sec-{index}'
        )
        for index in range(5)
    ]


@pytest.fixture
def determined_security():
    return baker.make(
        'securities.Security',
        name='foo',
        symbol='bar',
        enigma_uuid='19181ad9-3a66-4a30-879d-d2aaa58bd3ff',
        id=69,
    )

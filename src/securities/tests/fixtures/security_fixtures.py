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

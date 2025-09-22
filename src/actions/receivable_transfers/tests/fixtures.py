import datetime
import pytest
from actions.receivable_transfers.models import ReceivableTransfer


@pytest.fixture
def receivable_transfer(single_portfolio, determined_security, dummy_action):
    return ReceivableTransfer.objects.create_manual(
        portfolio=single_portfolio,
        datetime=datetime.datetime(2023, 1, 1, 12, 0, 0),
        total_receivable_amount=2000,
        security=determined_security,
        uuid='ef93070f-b1dc-4f57-9671-e415d7b1c9f2',
        total_receivable_volume=10,
    )


@pytest.fixture
def receivable_transfer_with_payday(
    single_portfolio, determined_security, dummy_action
):
    return ReceivableTransfer.objects.create_manual(
        portfolio=single_portfolio,
        datetime=datetime.datetime(2023, 1, 1, 12, 0, 0),
        payday=datetime.date(2024, 1, 1),
        total_receivable_amount=2000,
        security=determined_security,
        uuid='ef93070f-b1dc-4f57-9671-e415d7b1d9f3',
        total_receivable_volume=10,
    )

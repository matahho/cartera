import datetime
import pytest
from rest_framework import status
from rest_framework.reverse import reverse
from actions.receivable_transfers.models import ReceivableTransfer


class TestReceivableTransferAPI:
    @pytest.mark.django_db()
    def test_receivableTransferDoesNotExists_createAPICalled_receivableTransferCreated(
        self,
        api_client_with_auth_header,
        snapshot,
        receivable_transfer,
        single_portfolio,
        determined_security,
    ):
        before_create_count = ReceivableTransfer.objects.all().count()
        response = api_client_with_auth_header.post(
            reverse(
                'portfolios:receivable-transfers:receivable_transfers-list',
                kwargs={'portfolio_uuid': single_portfolio.uuid},
            ),
            data={
                'security_id': determined_security.enigma_id,
                'datetime': datetime.datetime(2025, 9, 13, 12, 0, 0),
                'payday': datetime.date(2025, 9, 25),
                'total_receivable_volume': 10,
                'total_receivable_amount': 10000,
            },
        )
        after_create_count = ReceivableTransfer.objects.all().count()

        assert response.status_code == status.HTTP_201_CREATED
        assert after_create_count - before_create_count == 1
        data = response.json()
        data.pop('uuid', None)
        snapshot.assert_match(data)

    @pytest.mark.django_db()
    def test_receivableTransferExists_deleteAPICalled_receivableTransferDeleted(
        self,
        api_client_with_auth_header,
        snapshot,
        receivable_transfer,
        single_portfolio,
    ):
        response = api_client_with_auth_header.delete(
            reverse(
                'portfolios:receivable-transfers:receivable_transfers-detail',
                kwargs={
                    'portfolio_uuid': single_portfolio.uuid,
                    'uuid': receivable_transfer.uuid,
                },
            )
        )
        assert response.status_code == status.HTTP_204_NO_CONTENT
        assert not ReceivableTransfer.objects.exists()

    @pytest.mark.django_db()
    def test_receivableTransferExists_updateAPICalled_receivableTransferUpdated(
        self,
        api_client_with_auth_header,
        snapshot,
        receivable_transfer,
        single_portfolio,
    ):
        response = api_client_with_auth_header.patch(
            reverse(
                'portfolios:receivable-transfers:receivable_transfers-detail',
                kwargs={
                    'portfolio_uuid': single_portfolio.uuid,
                    'uuid': receivable_transfer.uuid,
                },
            ),
            data={
                'total_receivable_volume': 10,
                'total_receivable_amount': 2_000,
                'payday': '2023-09-09',
            },
        )
        data = response.json()
        snapshot.assert_match(data)
        assert ReceivableTransfer.objects.count() == 1
        receivable_transfer_obj = ReceivableTransfer.objects.first()
        assert receivable_transfer_obj.total_receivable_amount == 2_000
        assert receivable_transfer_obj.total_receivable_volume == 10
        assert receivable_transfer_obj.payday == datetime.date(2023, 9, 9)

    @pytest.mark.django_db()
    def test_receivableTransferExistsAndUserIsNotOwnerOfPortfolio_deleteAndUpdateAPICalled_errorReturned(
        self, random_ass_api_client, single_portfolio, snapshot, receivable_transfer
    ):
        response = random_ass_api_client.delete(
            reverse(
                'portfolios:receivable-transfers:receivable_transfers-detail',
                kwargs={
                    'portfolio_uuid': single_portfolio.uuid,
                    'uuid': receivable_transfer.uuid,
                },
            )
        )
        assert response.status_code == status.HTTP_404_NOT_FOUND
        assert ReceivableTransfer.objects.count() == 1

        response = random_ass_api_client.patch(
            reverse(
                'portfolios:receivable-transfers:receivable_transfers-detail',
                kwargs={
                    'portfolio_uuid': single_portfolio.uuid,
                    'uuid': receivable_transfer.uuid,
                },
            ),
            data={'total_receivable_amount': 2_000, 'total_receivable_volume': 10},
        )
        assert response.status_code == status.HTTP_404_NOT_FOUND
        assert ReceivableTransfer.objects.count() == 1
        receivable_transfer_obj = ReceivableTransfer.objects.first()
        assert receivable_transfer_obj.total_receivable_amount == 2_000
        assert receivable_transfer_obj.total_receivable_volume == 10

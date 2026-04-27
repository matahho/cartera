from datetime import datetime
from unittest import mock

import pytest
from rest_framework import status
from rest_framework.reverse import reverse

from actions.deposits.models import Deposit
from actions.security_deposits.models import SecurityDeposit


@mock.patch(
    'action_importers.meeting_appliers.base_meeting_applier.BaseMeetingApplier._get_meetings_from_core_api',
    lambda x, y, z: [],
)
class TestBulkDepositAPI:
    target_datetime = datetime(2024, 6, 18, 9, 1, 41, 660000)
    security_deposits_empty_types = ['without', None, []]
    integer_fields_empty_types = ['without', None, '']
    test_data = {}

    @pytest.mark.django_db()
    def test_portfolioExists_bulkDepositAPICalled_securityDepositsAndDepositCreated(
        self,
        api_client_with_auth_header,
        securities,
        single_portfolio,
        snapshot,
    ):
        before_create_count = SecurityDeposit.objects.all().count()
        response = api_client_with_auth_header.post(
            reverse(
                'portfolios:actions:bulk-deposit',
                kwargs={
                    'portfolio_uuid': single_portfolio.uuid,
                },
            ),
            data={
                'datetime': self.target_datetime,
                'issuance_nav_per_unit': 1720,
                'cash_deposit': 820000000,
                'security_deposits': [
                    {
                        'security_id': securities[0].enigma_id,
                        'total_paid_amount': 42000000,
                        'deposit_volume': 10000,
                        'deposit_price': 4200,
                    },
                    {
                        'security_id': securities[1].enigma_id,
                        'total_paid_amount': 51000000,
                        'deposit_volume': 10000,
                        'deposit_price': 5100,
                    },
                ],
            },
        )
        after_create_count = SecurityDeposit.objects.all().count()
        assert response.status_code == status.HTTP_201_CREATED
        assert after_create_count - before_create_count == 2
        snapshot.assert_match(response.content)

        assert SecurityDeposit.objects.filter(
            security__enigma_id=securities[0].enigma_id,
            datetime=self.target_datetime,
            total_paid_amount=42000000,
            deposit_volume=10000,
            deposit_price=4200,
            issuance_nav_per_unit=1720,
        ).exists()

        assert SecurityDeposit.objects.filter(
            security__enigma_id=securities[1].enigma_id,
            datetime=self.target_datetime,
            total_paid_amount=51000000,
            deposit_volume=10000,
            deposit_price=5100,
            issuance_nav_per_unit=1720,
        ).exists()

        assert Deposit.objects.filter(
            datetime=self.target_datetime,
            issuance_nav_per_unit=1720,
            issued_units=476744.18604651163,
        ).exists()

    @pytest.mark.django_db()
    def test_portfolioExists_bulkDepositAPICalledWithoutSecurityDeposits_depositCreated(
        self,
        api_client_with_auth_header,
        single_portfolio,
        snapshot,
    ):
        counter = 1
        self.test_data = {
            'datetime': self.target_datetime,
            'issuance_nav_per_unit': 1720,
            'cash_deposit': 820000000,
        }

        for item in self.security_deposits_empty_types:
            if item != 'without':
                self.test_data.update({'security_deposits': item})

            response = api_client_with_auth_header.post(
                reverse(
                    'portfolios:actions:bulk-deposit',
                    kwargs={
                        'portfolio_uuid': single_portfolio.uuid,
                    },
                ),
                data=self.test_data,
            )

            assert response.status_code == status.HTTP_201_CREATED
            snapshot.assert_match(response.content)

            assert (
                Deposit.objects.filter(
                    datetime=self.target_datetime,
                    issuance_nav_per_unit=1720,
                    issued_units=476744.18604651163,
                )
                .all()
                .count()
                == counter
            )

            assert not SecurityDeposit.objects.all().exists()
            counter += 1

    @pytest.mark.django_db()
    def test_portfolioExists_bulkDepositAPICalledWithoutCashDeposits_securityDepositCreated(
        self,
        api_client_with_auth_header,
        securities,
        single_portfolio,
        snapshot,
    ):
        counter = 1
        self.test_data = {
            'datetime': self.target_datetime,
            'issuance_nav_per_unit': 1720,
            'security_deposits': [
                {
                    'security_id': securities[0].enigma_id,
                    'total_paid_amount': 42000000,
                    'deposit_volume': 10000,
                    'deposit_price': 4200,
                },
                {
                    'security_id': securities[1].enigma_id,
                    'total_paid_amount': 51000000,
                    'deposit_volume': 10000,
                    'deposit_price': 5100,
                },
            ],
        }

        for item in self.integer_fields_empty_types:
            if item != 'without':
                self.test_data.update({'cash_deposits': item})
            response = api_client_with_auth_header.post(
                reverse(
                    'portfolios:actions:bulk-deposit',
                    kwargs={
                        'portfolio_uuid': single_portfolio.uuid,
                    },
                ),
                data=self.test_data,
            )

            assert response.status_code == status.HTTP_201_CREATED
            snapshot.assert_match(response.content)

            assert (
                SecurityDeposit.objects.filter(
                    security__enigma_id=securities[0].enigma_id,
                    datetime=self.target_datetime,
                    total_paid_amount=42000000,
                    deposit_volume=10000,
                    deposit_price=4200,
                    issuance_nav_per_unit=1720,
                )
                .all()
                .count()
                == counter
            )

            assert (
                SecurityDeposit.objects.filter(
                    security__enigma_id=securities[1].enigma_id,
                    datetime=self.target_datetime,
                    total_paid_amount=51000000,
                    deposit_volume=10000,
                    deposit_price=5100,
                    issuance_nav_per_unit=1720,
                )
                .all()
                .count()
                == counter
            )

            assert not Deposit.objects.all().exists()
            counter += 1

    @pytest.mark.django_db()
    def test_portfolioExists_bulkDepositAPICalledWithoutCashDepositsAndSecurityDeposits_Error400(
        self,
        api_client_with_auth_header,
        single_portfolio,
        snapshot,
    ):
        self.test_data = {
            'datetime': self.target_datetime,
            'issuance_nav_per_unit': 1720,
        }
        for security_deposit_empty_type in self.security_deposits_empty_types:
            if security_deposit_empty_type != 'without':
                self.test_data.update(
                    {'security_deposits': security_deposit_empty_type}
                )

            for cash_deposit_empty_type in self.integer_fields_empty_types:
                if cash_deposit_empty_type != 'without':
                    self.test_data.update({'cash_deposit': cash_deposit_empty_type})
                response = api_client_with_auth_header.post(
                    reverse(
                        'portfolios:actions:bulk-deposit',
                        kwargs={
                            'portfolio_uuid': single_portfolio.uuid,
                        },
                    ),
                    data=self.test_data,
                )

                assert response.status_code == status.HTTP_400_BAD_REQUEST
                snapshot.assert_match(response.content)

        assert not SecurityDeposit.objects.all().exists()
        assert not Deposit.objects.all().exists()

    @pytest.mark.django_db()
    def test_portfolioExists_bulkDepositAPICalledWithoutIssuanceNavPerUnit_Error400(
        self,
        api_client_with_auth_header,
        single_portfolio,
        securities,
        snapshot,
    ):
        self.test_data = {
            'datetime': self.target_datetime,
            'cash_deposit': 820000000,
            'security_deposits': [
                {
                    'security_id': securities[0].enigma_id,
                    'total_paid_amount': 42000000,
                    'deposit_volume': 10000,
                    'deposit_price': 4200,
                },
                {
                    'security_id': securities[1].enigma_id,
                    'total_paid_amount': 51000000,
                    'deposit_volume': 10000,
                    'deposit_price': 5100,
                },
            ],
        }

        for issuance_empty_type in self.integer_fields_empty_types:
            if issuance_empty_type != 'without':
                self.test_data.update({'issuance_nav_per_unit': issuance_empty_type})
            response = api_client_with_auth_header.post(
                reverse(
                    'portfolios:actions:bulk-deposit',
                    kwargs={
                        'portfolio_uuid': single_portfolio.uuid,
                    },
                ),
                data=self.test_data,
            )

            assert response.status_code == status.HTTP_400_BAD_REQUEST
            snapshot.assert_match(response.content)

        assert not SecurityDeposit.objects.all().exists()
        assert not Deposit.objects.all().exists()

    @pytest.mark.django_db()
    def test_portfolioExists_bulkDepositAPICalledWithEmptyStringSecurityDeposits_Error400(
        self,
        api_client_with_auth_header,
        single_portfolio,
        snapshot,
    ):
        self.test_data = {
            'datetime': self.target_datetime,
            'cash_deposit': 820000000,
            'issuance_nav_per_unit': 1720,
            'security_deposits': '',
        }

        response = api_client_with_auth_header.post(
            reverse(
                'portfolios:actions:bulk-deposit',
                kwargs={
                    'portfolio_uuid': single_portfolio.uuid,
                },
            ),
            data=self.test_data,
        )

        assert response.status_code == status.HTTP_400_BAD_REQUEST
        snapshot.assert_match(response.content)

        assert not SecurityDeposit.objects.all().exists()
        assert not Deposit.objects.all().exists()

    @pytest.mark.django_db()
    def test_portfolioExists_bulkDepositAPICalledWithZeroIssuanceNavPerUnit_Error400(
        self,
        api_client_with_auth_header,
        securities,
        single_portfolio,
        snapshot,
    ):
        self.test_data = {
            'datetime': self.target_datetime,
            'cash_deposit': 820000000,
            'issuance_nav_per_unit': 0,
            'security_deposits': [
                {
                    'security_id': securities[0].enigma_id,
                    'total_paid_amount': 42000000,
                    'deposit_volume': 10000,
                    'deposit_price': 4200,
                },
                {
                    'security_id': securities[1].enigma_id,
                    'total_paid_amount': 51000000,
                    'deposit_volume': 10000,
                    'deposit_price': 5100,
                },
            ],
        }

        response = api_client_with_auth_header.post(
            reverse(
                'portfolios:actions:bulk-deposit',
                kwargs={
                    'portfolio_uuid': single_portfolio.uuid,
                },
            ),
            data=self.test_data,
        )

        assert response.status_code == status.HTTP_400_BAD_REQUEST
        snapshot.assert_match(response.content)

        assert not SecurityDeposit.objects.all().exists()
        assert not Deposit.objects.all().exists()

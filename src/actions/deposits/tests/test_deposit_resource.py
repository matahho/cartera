import datetime

import pytest
from tablib import Dataset

from actions.deposits.admin import DepositResource
from actions.deposits.models import Deposit
from brokers.models import Broker
from portfolios.models.preferences import PortfolioPreferencesLog


class TestDepositResource:
    @pytest.mark.django_db()
    def test_brokerExists_importDepositWithBrokerId_brokerAssignedById(
        self, single_portfolio
    ):
        broker = Broker.objects.create(
            name='Deposit Broker',
            csd_code='DEPOSIT-BROKER',
        )
        dataset = Dataset(
            ['1403/01/01', 1000, broker.id],
            headers=['date', 'deposit', 'broker_id'],
        )

        result = DepositResource().import_data(
            dataset,
            raise_errors=True,
            portfolio=single_portfolio,
            tracing_number='deposit-resource-test',
        )

        assert not result.has_errors()
        deposit = Deposit.objects.get()
        assert deposit.broker_id == broker.id

    @pytest.mark.django_db()
    def test_defaultBrokerExists_importDepositWithNoneBrokerId_defaultBrokerAssigned(
        self, single_portfolio
    ):
        default_broker = Broker.objects.create(
            name='Deposit Default Broker',
            csd_code='DEPOSIT-DEFAULT-BROKER',
        )
        PortfolioPreferencesLog.objects.create(
            portfolio=single_portfolio,
            default_broker=default_broker,
            created=datetime.datetime(2020, 11, 1, 12, 0),
        )
        dataset = Dataset(
            ['1405/04/01', 1000, None],
            headers=['date', 'deposit', 'broker_id'],
        )
        result = DepositResource().import_data(
            dataset,
            raise_errors=True,
            portfolio=single_portfolio,
            tracing_number='deposit-resource-test',
        )

        assert not result.has_errors()
        assert Deposit.objects.count() == 1
        assert Deposit.objects.first().broker == default_broker

    @pytest.mark.django_db()
    def test_brokerDoesNotExist_importDeposit_validationErrorReturned(
        self, single_portfolio
    ):
        dataset = Dataset(
            ['1403/01/01', 1000, 999999],
            headers=['date', 'deposit', 'broker_id'],
        )

        result = DepositResource().import_data(
            dataset,
            raise_errors=False,
            portfolio=single_portfolio,
            tracing_number='deposit-resource-test',
        )

        assert result.has_validation_errors()
        assert Deposit.objects.count() == 0
        assert result.invalid_rows[0].non_field_specific_errors == [
            'Could not find proper broker with ID=999999.'
        ]

import datetime

import pytest
from tablib import Dataset

from actions.withdrawals.admin import WithdrawalResource
from actions.withdrawals.models import Withdrawal
from brokers.models import Broker
from portfolios.models.preferences import PortfolioPreferencesLog


class TestWithdrawalResource:
    @pytest.mark.django_db()
    def test_brokerExists_importWithdrawalWithBrokerId_brokerAssignedById(
        self, single_portfolio
    ):
        broker = Broker.objects.create(
            name='Withdrawal Broker',
            csd_code='WITHDRAWAL-BROKER',
        )
        dataset = Dataset(
            ['1403/01/01', 1000, broker.id],
            headers=['date', 'withdrawal', 'broker_id'],
        )

        result = WithdrawalResource().import_data(
            dataset,
            raise_errors=True,
            portfolio=single_portfolio,
            tracing_number='withdrawal-resource-test',
        )

        assert not result.has_errors()
        withdrawal = Withdrawal.objects.get()
        assert withdrawal.broker_id == broker.id

    @pytest.mark.django_db()
    def test_defaultBrokerExists_importWithdrawalWithNoneBrokerId_defaultBrokerAssigned(
        self, single_portfolio
    ):
        default_broker = Broker.objects.create(
            name='Withdrawal Default Broker',
            csd_code='WITHDRAWAL-DEFAULT-BROKER',
        )
        PortfolioPreferencesLog.objects.create(
            portfolio=single_portfolio,
            default_broker=default_broker,
            created=datetime.datetime(2020, 11, 1, 12, 0),
        )
        dataset = Dataset(
            ['1405/04/01', 1000, None],
            headers=['date', 'withdrawal', 'broker_id'],
        )

        result = WithdrawalResource().import_data(
            dataset,
            raise_errors=True,
            portfolio=single_portfolio,
            tracing_number='withdrawal-resource-test',
        )

        assert not result.has_errors()
        assert Withdrawal.objects.count() == 1
        assert Withdrawal.objects.first().broker == default_broker

    @pytest.mark.django_db()
    def test_brokerDoesNotExist_importWithdrawal_validationErrorReturned(
        self, single_portfolio
    ):
        dataset = Dataset(
            ['1403/01/01', 1000, 999999],
            headers=['date', 'withdrawal', 'broker_id'],
        )

        result = WithdrawalResource().import_data(
            dataset,
            raise_errors=False,
            portfolio=single_portfolio,
            tracing_number='withdrawal-resource-test',
        )

        assert result.has_validation_errors()
        assert Withdrawal.objects.count() == 0
        assert result.invalid_rows[0].non_field_specific_errors == [
            'Could not find proper broker with ID=999999.'
        ]

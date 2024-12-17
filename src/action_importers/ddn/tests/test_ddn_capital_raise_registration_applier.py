import datetime
from unittest import mock

import pytest

from action_importers.ddn.appliers.capital_raise_registration_applier import (
    CapitalRaiseRegistrationApplier,
)
from actions.buys.models import Buy
from actions.capital_raise.models import CapitalRaise, CapitalRaiseRegistration
from actions.models import ActorChoice


@mock.patch(
    'action_importers.ddn.appliers.base_meeting_applier.BaseMeetingApplier._get_meetings_from_core_api'
)
class TestDDNCapitalRaiseRegistrationHandler:
    @pytest.mark.django_db()
    def test_actionsImportedByDDNImporter_capitalRaiseRegistrationCalled_CorrespondingCapitalRaiseRegistratinsCreated(
        self,
        mocked_capital_raise_registration_data,
        capital_raise_registration_data_from_core,
        ddn_securities,
        buy,
        single_portfolio,
    ):
        mocked_capital_raise_registration_data.return_value = (
            capital_raise_registration_data_from_core
        )
        buy_action = Buy.objects.create_manual(
            portfolio=single_portfolio,
            security=ddn_securities[0],
            inoperative_price=100,
            volume=100,
            total_value=100 * 100,
            datetime='2022-10-10 12:00:00',
        )
        CapitalRaise.objects.create_manual(
            security=ddn_securities[0],
            portfolio=single_portfolio,
            capital_before_raise=10_000_000_000,
            market_cap_before_raise=10_000_000_000,
            accumulated_profit_amount=10_000_000_000,
            datetime=datetime.datetime(2023, 1, 1),
            owned_shares_count_before_raise=2000,
        )

        CapitalRaiseRegistrationApplier(
            portfolio=single_portfolio,
            securities=ddn_securities[:1],
            start_date=buy_action.datetime.date(),
            actor=ActorChoice.ANOTHER_ACTION_SIDE_EFFECT,
            tracing_number=buy_action.uuid,
        ).apply()
        assert CapitalRaiseRegistration.objects.count() == 1
        crr = CapitalRaiseRegistration.objects.first()
        assert crr.actor == ActorChoice.ANOTHER_ACTION_SIDE_EFFECT
        assert crr.tracing_number == str(buy_action.uuid)

    @pytest.mark.django_db()
    def test_portfolioNotOwingAnyCaptialRaise_capitalRaiseRegistrationCalled_noCapitalRaiseRegistrationCreated(
        self,
        mocked_capital_raise_registration_data,
        single_portfolio,
        ddn_securities,
        capital_raise_registration_data_from_core,
    ):
        mocked_capital_raise_registration_data.return_value = (
            capital_raise_registration_data_from_core
        )

        CapitalRaiseRegistrationApplier(
            securities=ddn_securities,
            portfolio=single_portfolio,
            actor=ActorChoice.ANOTHER_ACTION_SIDE_EFFECT,
            tracing_number='fakeFAAK',
            start_date=datetime.date(1969, 6, 9),
        ).apply()
        assert CapitalRaiseRegistration.objects.count() == 0

    @pytest.mark.django_db()
    def test_portfolioOwnSomeSecurityWithoutCaptialRaise_callCapitalRaiseRegistration_noCapitalRaiseRegistrationCreated(
        self,
        mocked_capital_raise_registration_data,
        single_portfolio,
        ddn_securities,
        capital_raise_registration_data_from_core,
    ):
        mocked_capital_raise_registration_data.return_value = (
            capital_raise_registration_data_from_core
        )
        buy_action = Buy.objects.create_manual(
            volume=10_000,
            inoperative_price=2_000,
            total_value=2_000 * 10_000,
            security=ddn_securities[0],
            datetime=datetime.datetime(2023, 1, 1, 0, 0, 0),
            portfolio=single_portfolio,
        )

        CapitalRaiseRegistrationApplier(
            portfolio=single_portfolio,
            securities=ddn_securities[:1],
            start_date=buy_action.datetime.date(),
            actor=ActorChoice.ANOTHER_ACTION_SIDE_EFFECT,
            tracing_number=buy_action.uuid,
        ).apply()
        assert CapitalRaiseRegistration.objects.count() == 0

    @pytest.mark.django_db()
    def test_actionExists_coreReturnCRRegistrationWithDateLessThanStartDate_noCapitalRaiseRegistrationCreated(
        self,
        mocked_capital_raise_registration_data,
        capital_raise_registration_data_from_core,
        ddn_securities,
        buy,
        single_portfolio,
    ):
        mocked_capital_raise_registration_data.return_value = (
            capital_raise_registration_data_from_core
        )
        buy_action = Buy.objects.create_manual(
            portfolio=single_portfolio,
            security=ddn_securities[0],
            inoperative_price=100,
            volume=100,
            total_value=100 * 100,
            datetime='2022-10-10 12:00:00',
        )
        CapitalRaise.objects.create_manual(
            security=ddn_securities[0],
            portfolio=single_portfolio,
            capital_before_raise=10_000_000_000,
            market_cap_before_raise=10_000_000_000,
            accumulated_profit_amount=10_000_000_000,
            datetime=datetime.datetime(2023, 1, 1),
            owned_shares_count_before_raise=2000,
        )

        CapitalRaiseRegistrationApplier(
            portfolio=single_portfolio,
            securities=ddn_securities[:1],
            start_date=datetime.date(2024, 1, 1),
            actor=ActorChoice.ANOTHER_ACTION_SIDE_EFFECT,
            tracing_number=buy_action.uuid,
        ).apply()
        assert not CapitalRaiseRegistration.objects.exists()

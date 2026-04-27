import datetime
from unittest import mock

import pytest

from actions.buys.models import Buy
from actions.capital_raise.models import CapitalRaise, CapitalRaiseRegistration
from actions.deposits.models import Deposit
from actions.dps.models import DPS
from actions.exceptions import NotWithMeetingSideEffectActionError
from actions.models import ActorChoice
from actions.reapply_meetings import reapply_meetings_side_effect


@mock.patch(
    'action_importers.meeting_appliers.capital_raise_applier.CapitalRaiseApplier._get_meetings_from_core_api'
)
@mock.patch(
    'action_importers.meeting_appliers.capital_raise_registration_applier.CapitalRaiseRegistrationApplier.'
    '_get_meetings_from_core_api'
)
@mock.patch(
    'action_importers.meeting_appliers.dps_applier.DPSApplier._get_meetings_from_core_api'
)
class TestReApplyMeetingsTask:
    @pytest.mark.django_db()
    def test_buyActionExists_reApplyMeetingsCalled_meetingsCreated(
        self,
        mocked_dps_data,
        mocked_capital_raise_registrations_data,
        mocked_capital_raises_data,
        capital_raise_data_from_core,
        dps_data_from_core,
        capital_raise_registration_data_from_core,
        ddn_securities,
        single_portfolio,
    ):
        mocked_capital_raises_data.return_value = capital_raise_data_from_core
        mocked_dps_data.return_value = dps_data_from_core
        mocked_capital_raise_registrations_data.return_value = (
            capital_raise_registration_data_from_core
        )
        buy_action = Buy.objects.create_manual(
            volume=10_000,
            inoperative_price=2_000,
            total_value=2_000 * 10_000,
            security=ddn_securities[0],
            datetime=datetime.datetime(2022, 1, 1, 0, 0, 0),
            portfolio=single_portfolio,
        )
        reapply_meetings_side_effect(buy_action)
        assert CapitalRaise.objects.count() == 1
        assert CapitalRaiseRegistration.objects.count() == 1
        assert DPS.objects.count() == 1
        cr = CapitalRaise.objects.first()
        dps_action = DPS.objects.first()
        cr_register = CapitalRaiseRegistration.objects.first()
        assert (
            cr.actor
            == dps_action.actor
            == cr_register.actor
            == ActorChoice.ANOTHER_ACTION_SIDE_EFFECT
        )
        assert (
            cr.tracing_number
            == dps_action.tracing_number
            == cr_register.tracing_number
            == str(buy_action.uuid)
        )

    @pytest.mark.django_db()
    def test_capitalRaiseAlreadyExists_reApplyMeetingsCalled_onlyOneMeetingExistsForThatDate(
        self,
        mocked_dps_data,
        mocked_capital_raise_registrations_data,
        mocked_capital_raises_data,
        capital_raise_data_from_core,
        dps_data_from_core,
        capital_raise_registration_data_from_core,
        ddn_securities,
        single_portfolio,
    ):
        mocked_capital_raises_data.return_value = capital_raise_data_from_core
        mocked_dps_data.return_value = dps_data_from_core
        mocked_capital_raise_registrations_data.return_value = (
            capital_raise_registration_data_from_core
        )
        buy_action = Buy.objects.create_manual(
            volume=10_000,
            inoperative_price=2_000,
            total_value=2_000 * 10_000,
            security=ddn_securities[0],
            datetime=datetime.datetime(2022, 1, 1, 0, 0, 0),
            portfolio=single_portfolio,
        )
        reapply_meetings_side_effect(buy_action)
        assert CapitalRaise.objects.count() == 1
        assert CapitalRaiseRegistration.objects.count() == 1
        assert DPS.objects.count() == 1
        cr = CapitalRaise.objects.first()
        dps_action = DPS.objects.first()
        cr_register = CapitalRaiseRegistration.objects.first()
        assert (
            cr.actor
            == dps_action.actor
            == cr_register.actor
            == ActorChoice.ANOTHER_ACTION_SIDE_EFFECT
        )
        assert (
            cr.tracing_number
            == dps_action.tracing_number
            == cr_register.tracing_number
            == str(buy_action.uuid)
        )
        second_buy = Buy.objects.create_manual(
            volume=10_000,
            inoperative_price=2_000,
            total_value=2_000 * 10_000,
            security=ddn_securities[0],
            datetime=datetime.datetime(2022, 2, 1, 0, 0, 0),
            portfolio=single_portfolio,
        )
        reapply_meetings_side_effect(second_buy)
        assert CapitalRaise.objects.count() == 1
        assert CapitalRaiseRegistration.objects.count() == 1
        assert DPS.objects.count() == 1
        cr = CapitalRaise.objects.first()
        dps_action = DPS.objects.first()
        cr_register = CapitalRaiseRegistration.objects.first()
        assert (
            cr.actor
            == dps_action.actor
            == cr_register.actor
            == ActorChoice.ANOTHER_ACTION_SIDE_EFFECT
        )
        assert (
            cr.tracing_number
            == dps_action.tracing_number
            == cr_register.tracing_number
            == str(second_buy.uuid)
        )

    @pytest.mark.django_db()
    def test_portfolioExists_reApplyMeetingsCalledWithIrrelevantAction_errorRaised(
        self,
        mocked_dps_data,
        mocked_capital_raise_registrations_data,
        mocked_capital_raises_data,
        capital_raise_data_from_core,
        dps_data_from_core,
        capital_raise_registration_data_from_core,
        ddn_securities,
        single_portfolio,
    ):
        mocked_capital_raises_data.return_value = capital_raise_data_from_core
        mocked_dps_data.return_value = dps_data_from_core
        mocked_capital_raise_registrations_data.return_value = (
            capital_raise_registration_data_from_core
        )
        buy_action = Deposit.objects.create_manual(
            issuance_nav_per_unit=10_000,
            issued_units=2_000,
            datetime=datetime.datetime(2022, 1, 1, 0, 0, 0),
            portfolio=single_portfolio,
        )
        with pytest.raises(NotWithMeetingSideEffectActionError):
            reapply_meetings_side_effect(buy_action)

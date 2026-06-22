import datetime
from unittest import mock

import pytest

from action_importers.meeting_appliers.capital_raise_applier import (
    CapitalRaiseApplier,
)
from actions.buys.models import Buy
from actions.capital_raise.models import CapitalRaise
from actions.models import ActorChoice


@mock.patch(
    'action_importers.meeting_appliers.base_meeting_applier.BaseMeetingApplier._get_meetings_from_core_api'
)
class TestDDNCapitalRaiseImporter:
    @pytest.mark.django_db()
    def test_portfolioOwingSomeSecurities_createCorrespondingCapitalRaise_oneCreateCorrectly(
        self,
        mocked_capital_raises_data,
        capital_raise_data_from_core,
        ddn_securities,
        single_portfolio,
    ):
        mocked_capital_raises_data.return_value = capital_raise_data_from_core
        buy_action = Buy.objects.create_manual(
            volume=10_000,
            inoperative_price=2_000,
            total_value=2_000 * 10_000,
            security=ddn_securities[0],
            datetime=datetime.datetime(2023, 1, 1, 0, 0, 0),
            portfolio=single_portfolio,
        )

        cr_importer = CapitalRaiseApplier(
            portfolio=single_portfolio,
            securities=ddn_securities[:1],
            start_date=buy_action.datetime.date(),
            tracing_number=buy_action.uuid,
            actor=ActorChoice.ANOTHER_ACTION_SIDE_EFFECT,
        )
        cr_importer.apply()
        assert CapitalRaise.objects.count() == 1
        cr = CapitalRaise.objects.first()
        assert cr.actor == ActorChoice.ANOTHER_ACTION_SIDE_EFFECT
        assert cr.tracing_number == str(buy_action.uuid)

    @pytest.mark.django_db()
    def test_portfolioOwingSomeSecurities_createCorrespondingCapitalRaises_allCreateCorrectly(
        self,
        mocked_capital_raises_data,
        capital_raise_data_from_core,
        single_portfolio,
        ddn_securities,
    ):
        mocked_capital_raises_data.return_value = capital_raise_data_from_core
        Buy.objects.create_manual(
            volume=10_000,
            inoperative_price=2_000,
            total_value=2_000 * 10_000,
            security=ddn_securities[0],
            datetime=datetime.datetime(2023, 1, 1, 0, 0, 0),
            portfolio=single_portfolio,
        )
        buy_action = Buy.objects.create_manual(
            volume=10_000,
            inoperative_price=2_000,
            total_value=2_000 * 10_000,
            security=ddn_securities[1],
            datetime=datetime.datetime(2023, 1, 1, 0, 0, 0),
            portfolio=single_portfolio,
        )

        cr_importer = CapitalRaiseApplier(
            portfolio=single_portfolio,
            securities=ddn_securities[:2],
            start_date=buy_action.datetime.date(),
            tracing_number=buy_action.uuid,
            actor=ActorChoice.ANOTHER_ACTION_SIDE_EFFECT,
        )
        cr_importer.apply()
        assert CapitalRaise.objects.count() == 2
        for cr in CapitalRaise.objects.all():
            assert cr.actor == ActorChoice.ANOTHER_ACTION_SIDE_EFFECT
            assert cr.tracing_number == str(buy_action.uuid)

    @pytest.mark.django_db()
    def test_portfolioOwingNoSecurity_createCorrespondingCapitalRaise_NoCapitalRaiseCreated(
        self,
        mocked_capital_raises_data,
        capital_raise_data_from_core,
        ddn_securities,
        single_portfolio,
    ):
        mocked_capital_raises_data.return_value = capital_raise_data_from_core
        cr_importer = CapitalRaiseApplier(
            portfolio=single_portfolio,
            start_date=datetime.date(1990, 1, 1),
            actor=ActorChoice.ANOTHER_ACTION_SIDE_EFFECT,
            tracing_number='fakeSomethingSomething',
            securities=ddn_securities,
        )
        cr_importer.apply()
        assert CapitalRaise.objects.count() == 0

    @pytest.mark.django_db()
    def test_actionWithMeetingSideEffectExists_coreReturnCapitalRaiseWithDateLessThanStartDate_noCapitalRaiseCreated(
        self,
        mocked_capital_raises_data,
        capital_raise_data_from_core,
        ddn_securities,
        single_portfolio,
    ):
        mocked_capital_raises_data.return_value = capital_raise_data_from_core
        buy_action = Buy.objects.create_manual(
            volume=10_000,
            inoperative_price=2_000,
            total_value=2_000 * 10_000,
            security=ddn_securities[0],
            datetime=datetime.datetime(2023, 1, 1, 0, 0, 0),
            portfolio=single_portfolio,
        )

        cr_importer = CapitalRaiseApplier(
            portfolio=single_portfolio,
            securities=ddn_securities[:1],
            start_date=datetime.date(2024, 1, 1),
            tracing_number=buy_action.uuid,
            actor=ActorChoice.ANOTHER_ACTION_SIDE_EFFECT,
        )
        cr_importer.apply()
        assert not CapitalRaise.objects.exists()

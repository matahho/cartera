import datetime
import pytest
from unittest import mock
from rest_framework import status
from rest_framework.reverse import reverse
from actions.buys.models import Buy
from actions.capital_raise.models import CapitalRaise, CapitalRaiseRegistration
from actions.dps.models import DPS


class TestCapitalRaiseAPI:
    @mock.patch(
        'action_importers.meeting_appliers.capital_raise_applier.CapitalRaiseApplier._get_meetings_from_core_api'
    )
    @mock.patch(
        'action_importers.meeting_appliers.capital_raise_registration_applier.CapitalRaiseRegistrationApplier._get_meetings_from_core_api'  # NoQA
    )
    @mock.patch(
        'action_importers.meeting_appliers.dps_applier.DPSApplier._get_meetings_from_core_api'
    )
    @pytest.mark.django_db()
    def test_capitalRaiseExists_deleteAPICalled_capitalRaisedDeleted(
        self,
        mocked_dps_data,
        mocked_capital_raise_registrations_data,
        mocked_capital_raises_data,
        single_portfolio,
        capital_raise,
        api_client_with_auth_header,
    ):
        mocked_capital_raises_data.return_value = []
        mocked_capital_raise_registrations_data.return_value = []
        mocked_dps_data.return_value = []
        response = api_client_with_auth_header.delete(
            reverse(
                'portfolios:capital-raises:capital-raises-detail',
                kwargs={
                    'uuid': capital_raise.uuid,
                    'portfolio_uuid': single_portfolio.uuid,
                },
            ),
        )
        assert response.status_code == status.HTTP_204_NO_CONTENT
        assert not CapitalRaise.objects.exists()

    @pytest.mark.django_db()
    def test_capitalRaiseExists_putAPICalled_methodNotAllowedIsRaised(
        self, single_portfolio, capital_raise, api_client_with_auth_header
    ):
        response = api_client_with_auth_header.put(
            reverse(
                'portfolios:capital-raises:capital-raises-detail',
                kwargs={
                    'uuid': capital_raise.uuid,
                    'portfolio_uuid': single_portfolio.uuid,
                },
            ),
            data={'issue_stock_rights': 1_000, 'issue_bonus_shares': 1_000},
        )
        assert response.status_code == status.HTTP_405_METHOD_NOT_ALLOWED

    @mock.patch(
        'action_importers.meeting_appliers.capital_raise_applier.CapitalRaiseApplier._get_meetings_from_core_api'
    )
    @mock.patch(
        'action_importers.meeting_appliers.capital_raise_registration_applier.CapitalRaiseRegistrationApplier._get_meetings_from_core_api'  # NOQA
    )
    @mock.patch(
        'action_importers.meeting_appliers.dps_applier.DPSApplier._get_meetings_from_core_api'
    )
    @pytest.mark.django_db()
    def test_capitalRaiseExists_updateAPICalled_capitalRaisedUpdated(
        self,
        mocked_dps_data,
        mocked_capital_raise_registrations_data,
        mocked_capital_raises_data,
        single_portfolio,
        capital_raise,
        api_client_with_auth_header,
        snapshot,
    ):
        mocked_capital_raises_data.return_value = []
        mocked_capital_raise_registrations_data.return_value = []
        mocked_dps_data.return_value = []
        response = api_client_with_auth_header.patch(
            reverse(
                'portfolios:capital-raises:capital-raises-detail',
                kwargs={
                    'uuid': capital_raise.uuid,
                    'portfolio_uuid': single_portfolio.uuid,
                },
            ),
            data={'issued_stock_rights': 1_000, 'issued_bonus_shares': 1_000},
        )
        assert response.status_code == status.HTTP_200_OK
        assert response.json()['issued_stock_rights'] == 1_000
        assert response.json()['issued_bonus_shares'] == 1_000

        capital_raise_obj = CapitalRaise.objects.first()
        assert capital_raise_obj.issued_stock_rights == 1_000
        assert capital_raise_obj.issued_bonus_shares == 1_000

        snapshot.assert_match(response.content)

    @pytest.mark.django_db()
    def test_capitalRaiseWithoutStockRightSecurity_updateAPICalledWithIssuedStockRights_errorReturned(
        self,
        single_portfolio,
        determined_security,
        snapshot,
        api_client_with_auth_header,
    ):
        capital_raise = CapitalRaise.objects.create_manual(
            portfolio=single_portfolio,
            security=determined_security,
            market_cap_before_raise=300_000,
            capital_before_raise=100_000,
            retained_earnings_amount=50_000,
            datetime=datetime.datetime(2023, 1, 1, 12, 0, 0),
            owned_shares_count_before_raise=2000,
        )

        response = api_client_with_auth_header.patch(
            reverse(
                'portfolios:capital-raises:capital-raises-detail',
                kwargs={
                    'uuid': capital_raise.uuid,
                    'portfolio_uuid': single_portfolio.uuid,
                },
            ),
            data={'issued_stock_rights': 1_000},
        )

        assert response.status_code == status.HTTP_400_BAD_REQUEST
        assert snapshot == response.json()
        capital_raise.refresh_from_db()
        assert capital_raise.issued_stock_rights == 0

    @mock.patch(
        'action_importers.meeting_appliers.capital_raise_applier.CapitalRaiseApplier._get_meetings_from_core_api'
    )
    @mock.patch(
        'action_importers.meeting_appliers.capital_raise_registration_applier.CapitalRaiseRegistrationApplier._get_meetings_from_core_api'  # NoQA
    )
    @mock.patch(
        'action_importers.meeting_appliers.dps_applier.DPSApplier._get_meetings_from_core_api'
    )
    @pytest.mark.django_db()
    def test_userOwnASecurityWithDPS_capitalRaiseIsCreated_dpsIsAffected(
        self,
        mocked_dps_data,
        mocked_capital_raise_registrations_data,
        mocked_capital_raises_data,
        user,
        determined_security,
        stock_right_security_with_original_security,
        single_portfolio,
        api_client_with_auth_header,
    ):
        mocked_capital_raises_data.return_value = [
            {
                'security_id': determined_security.enigma_id,
                'decision_date': str(datetime.date(2023, 1, 3)),
                'tracing_number': '71827398127398',
                'license_id': '71827398127398',
                'capital_before_raise': '20',
                'outsiders_equity_amount': '0',
                'outsiders_equity_with_stock_right_denial_amount': '0',
                'accumulated_profit_amount': '0',
                'retained_earnings_amount': '0',
                'revaluation_amount': '0',
                'share_premium_amount': '40',
                'market_cap_before_raise': '120',
                'is_revised': False,
            },
            {
                'security_id': determined_security.enigma_id,
                'decision_date': str(datetime.date(2023, 1, 11)),
                'tracing_number': '718273984321127298',
                'license_id': '7182739812754298',
                'capital_before_raise': '20',
                'outsiders_equity_amount': '0',
                'outsiders_equity_with_stock_right_denial_amount': '0',
                'accumulated_profit_amount': '0',
                'retained_earnings_amount': '0',
                'revaluation_amount': '0',
                'share_premium_amount': '40',
                'market_cap_before_raise': '120',
                'is_revised': False,
            },
        ]
        mocked_capital_raise_registrations_data.return_value = [
            {
                'security_id': determined_security.enigma_id,
                'registration_date': str(datetime.date(2023, 1, 4)),
                'license_id': 'a-trace-num',
                'is_revised': False,
            }
        ]
        mocked_dps_data.return_value = [
            {
                'security_id': determined_security.enigma_id,
                'decision_date': '2023-01-02',
                'tracing_number': '71827398127397',
                'dps': '20',
                'is_revised': False,
            },
            {
                'security_id': determined_security.enigma_id,
                'decision_date': '2023-01-10',
                'tracing_number': '71827398127398',
                'dps': '50',
                'is_revised': False,
            },
        ]
        Buy.objects.create_manual(
            portfolio=single_portfolio,
            security=determined_security,
            volume=20,
            inoperative_price=100,
            total_value=20 * 100,
            datetime=datetime.datetime(2023, 1, 1, 12, 0, 0),
        ),
        DPS.objects.create_manual(
            portfolio=single_portfolio,
            security=determined_security,
            dividend_per_share=20,
            datetime=datetime.datetime(2023, 1, 2, 13, 0, 0),
            share_count=20,
        )
        assert DPS.objects.count() == 1

        capital_raise_obj = CapitalRaise.objects.create_manual(
            security=determined_security,
            stock_right_security=stock_right_security_with_original_security,
            portfolio=single_portfolio,
            datetime=datetime.datetime(2023, 1, 3, 13, 00, 00),
            capital_before_raise=20,
            market_cap_before_raise=120,
            share_premium_amount=40,
            owned_shares_count_before_raise=20,
        )
        CapitalRaiseRegistration.objects.create_manual(
            portfolio=single_portfolio,
            security=determined_security,
            datetime=datetime.datetime(2023, 1, 4, 12, 0, 0),
            registered_bonus_shares_count=20,
        ),

        capital_raise = CapitalRaise.objects.first()
        assert capital_raise.issued_stock_rights == 0
        assert capital_raise.issued_bonus_shares == 40

        DPS.objects.create_manual(
            portfolio=single_portfolio,
            security=determined_security,
            dividend_per_share=50,
            datetime=datetime.datetime(2023, 1, 10, 13, 0, 0),
            share_count=60,
        )
        assert DPS.objects.count() == 2

        CapitalRaise.objects.create_manual(
            security=determined_security,
            stock_right_security=stock_right_security_with_original_security,
            portfolio=single_portfolio,
            datetime=datetime.datetime(2023, 1, 11, 13, 00, 00),
            capital_before_raise=20,
            market_cap_before_raise=120,
            share_premium_amount=40,
            owned_shares_count_before_raise=60,
        )

        response = api_client_with_auth_header.patch(
            reverse(
                'portfolios:capital-raises:capital-raises-detail',
                kwargs={
                    'uuid': capital_raise_obj.uuid,
                    'portfolio_uuid': single_portfolio.uuid,
                },
            ),
            data={'issued_stock_rights': 200, 'issued_bonus_shares': 200},
        )
        assert response.status_code == status.HTTP_200_OK

        first_capital_raise = CapitalRaise.objects.first()
        assert first_capital_raise.issued_stock_rights == 200
        assert first_capital_raise.issued_bonus_shares == 200

        assert CapitalRaise.objects.count() == 2
        assert DPS.objects.count() == 2
        first_dps = DPS.objects.first()

        assert first_dps.share_count == 20
        assert first_dps.dividend_per_share == 20

        affected_dps = DPS.objects.last()
        assert affected_dps.share_count == 220
        assert affected_dps.dividend_per_share == 50

        capital_raise_reg = CapitalRaiseRegistration.objects.first()
        assert capital_raise_reg.registered_bonus_shares_count == 200

        assert CapitalRaise.objects.count() == 2
        updated_capital_raise = CapitalRaise.objects.last()
        assert updated_capital_raise.issued_stock_rights == 0
        assert updated_capital_raise.issued_bonus_shares == 440


class TestCapitalRaiseRegistrationAPI:
    @pytest.mark.django_db()
    def test_capitalRaiseRegistrationExists_deleteAPICalled_capitalRaisedRegistrationDeleted(
        self, single_portfolio, capital_raise_registration, api_client_with_auth_header
    ):
        response = api_client_with_auth_header.delete(
            reverse(
                'portfolios:capital-raises:capital-raise-registrations-detail',
                kwargs={
                    'uuid': capital_raise_registration.uuid,
                    'portfolio_uuid': single_portfolio.uuid,
                },
            ),
        )
        assert response.status_code == status.HTTP_204_NO_CONTENT
        assert not CapitalRaiseRegistration.objects.exists()

import datetime
from unittest import mock

import pytest
from model_bakery import baker
from rest_framework import status
from rest_framework.reverse import reverse

from actions.buys.models import Buy
from actions.models import ActorChoice, BaseAction
from actions.reapply_meetings import reapply_meetings_side_effect
from actions.underwrites.models import UnderwriteConversion
from portfolios.models.portfolio import PortfolioAccess


@mock.patch(
    'action_importers.meeting_appliers.base_meeting_applier.BaseMeetingApplier._get_meetings_from_core_api',
    lambda x, y, z: [],
)
class TestBuyActionAPI:
    @pytest.mark.django_db()
    def test_readAccessPortfolioExists_tryToCreateBuyAction_errorReturned(
        self,
        api_client_with_auth_header,
        determined_security,
        read_access_portfolio,
        snapshot,
    ):
        response = api_client_with_auth_header.post(
            reverse(
                'portfolios:buy:buy-list',
                kwargs={
                    'portfolio_uuid': read_access_portfolio.uuid,
                },
            ),
            data=dict(
                datetime=str(datetime.datetime(2023, 1, 5, 12, 0, 0)),
                inoperative_price=100,
                total_value=200 * 100,
                volume=200,
                security_id=determined_security.enigma_id,
            ),
        )

        assert response.status_code == status.HTTP_403_FORBIDDEN
        snapshot.assert_match(response.content)

    @pytest.mark.django_db()
    def test_readAccessPortfolioExists_tryToEditBuyAction_errorReturned(
        self,
        api_client_with_auth_header,
        determined_security,
        buy,
        single_portfolio,
        snapshot,
    ):
        PortfolioAccess.objects.filter(portfolio=single_portfolio).update(
            has_edit_access=False
        )
        response = api_client_with_auth_header.patch(
            reverse(
                'portfolios:buy:buy-detail',
                kwargs={
                    'uuid': buy.uuid,
                    'portfolio_uuid': single_portfolio.uuid,
                },
            ),
            data=dict(
                datetime=str(datetime.datetime(2023, 1, 5, 12, 0, 0)),
                inoperative_price=100,
                total_value=100 * 200,
                volume=200,
                security_id=determined_security.enigma_id,
            ),
        )
        assert response.status_code == status.HTTP_403_FORBIDDEN
        snapshot.assert_match(response.content)

    @pytest.mark.django_db()
    def test_readAccessPortfolioExists_tryToDeleteBuyAction_errorReturned(
        self,
        api_client_with_auth_header,
        determined_security,
        buy,
        single_portfolio,
        snapshot,
    ):
        PortfolioAccess.objects.filter(portfolio=single_portfolio).update(
            has_edit_access=False
        )
        response = api_client_with_auth_header.delete(
            reverse(
                'portfolios:buy:buy-detail',
                kwargs={
                    'uuid': buy.uuid,
                    'portfolio_uuid': single_portfolio.uuid,
                },
            ),
        )
        assert response.status_code == status.HTTP_403_FORBIDDEN
        snapshot.assert_match(response.content)

    @pytest.mark.django_db()
    def test_createBuy_checkIfCreated_allOK(
        self,
        api_client_with_auth_header,
        determined_security,
        portfolio_with_change_data,
    ):
        before_create_count = Buy.objects.all().count()

        response = api_client_with_auth_header.post(
            reverse(
                'portfolios:buy:buy-list',
                kwargs={
                    'portfolio_uuid': portfolio_with_change_data.uuid,
                },
            ),
            data=dict(
                datetime=str(datetime.datetime(2023, 1, 5, 12, 0, 0)),
                inoperative_price=100,
                total_value=200 * 100,
                volume=200,
                security_id=determined_security.enigma_id,
            ),
        )

        after_create_count = Buy.objects.all().count()

        assert response.status_code == status.HTTP_201_CREATED
        assert after_create_count - before_create_count == 1

    @pytest.mark.django_db()
    def test_updateBuy_checkIfUpdated_allOK(
        self,
        buy,
        api_client_with_auth_header,
        determined_security,
        portfolio_with_change_data,
        snapshot,
    ):
        before_update_count = Buy.objects.all().count()

        response = api_client_with_auth_header.patch(
            reverse(
                'portfolios:buy:buy-detail',
                kwargs={
                    'uuid': buy.uuid,
                    'portfolio_uuid': portfolio_with_change_data.uuid,
                },
            ),
            data=dict(
                datetime=str(datetime.datetime(2023, 1, 5, 12, 0, 0)),
                inoperative_price=100,
                total_value=100 * 200,
                volume=200,
                security_id=determined_security.enigma_id,
            ),
        )

        after_update_count = Buy.objects.all().count()
        snapshot.assert_match(response.content)
        assert response.status_code == status.HTTP_200_OK
        assert after_update_count - before_update_count == 0

    @pytest.mark.django_db()
    def test_buyActionExists_updateBuyAction_negativeCommissionBreakdownReturnedAsAbsolute(
        self,
        buy,
        api_client_with_auth_header,
        portfolio_with_change_data,
    ):
        buy.brokers_commission_amount = -10
        buy.tax_commission_amount = -20
        buy.save()

        response = api_client_with_auth_header.patch(
            reverse(
                'portfolios:buy:buy-detail',
                kwargs={
                    'uuid': buy.uuid,
                    'portfolio_uuid': portfolio_with_change_data.uuid,
                },
            ),
            data=dict(
                datetime=str(buy.datetime),
            ),
        )

        commissions_breakdown = response.json()['commissions']
        assert response.status_code == status.HTTP_200_OK
        assert commissions_breakdown['brokers_commission_amount'] == 10
        assert commissions_breakdown['tax_commission_amount'] == 20

    @pytest.mark.django_db()
    def test_deleteBuy_checkIfDeleted_allOK(
        self,
        buy,
        api_client_with_auth_header,
        portfolio_with_change_data,
        snapshot,
    ):
        before_delete_count = Buy.objects.all().count()

        response = api_client_with_auth_header.delete(
            reverse(
                'portfolios:buy:buy-detail',
                kwargs={
                    'uuid': buy.uuid,
                    'portfolio_uuid': portfolio_with_change_data.uuid,
                },
            )
        )

        after_delete_count = Buy.objects.all().count()

        snapshot.assert_match(response.content)
        assert response.status_code == status.HTTP_204_NO_CONTENT
        assert after_delete_count - before_delete_count == -1

    @pytest.mark.django_db()
    def test_createBuy_managerNotOwnerOfPortfolio_permissionErrorReturned(
        self, snapshot, portfolio_with_security_change_data, random_ass_api_client
    ):
        statistics_url = reverse(
            'portfolios:buy:buy-list',
            kwargs={'portfolio_uuid': portfolio_with_security_change_data.uuid},
        )
        response = random_ass_api_client.post(
            statistics_url,
            data=dict(
                datetime=str(datetime.datetime(2023, 1, 5, 12, 0, 0)),
                inoperative_price=100,
                total_value=200 * 100,
                volume=200,
            ),
        )
        snapshot.assert_match(response.content)
        assert response.status_code == status.HTTP_404_NOT_FOUND

    @pytest.mark.django_db()
    def test_createBuy_securityNotValid_400(
        self,
        api_client_with_auth_header,
        portfolio_with_change_data,
        snapshot,
    ):
        before_create_count = Buy.objects.all().count()

        response = api_client_with_auth_header.post(
            reverse(
                'portfolios:buy:buy-list',
                kwargs={
                    'portfolio_uuid': portfolio_with_change_data.uuid,
                },
            ),
            data=dict(
                datetime=str(datetime.datetime(2023, 1, 5, 12, 0, 0)),
                inoperative_price=100,
                total_value=200 * 100,
                volume=200,
                security_id='invalid_enigma_id',
            ),
        )

        after_create_count = Buy.objects.all().count()

        snapshot.assert_match(response.content)
        assert response.status_code == status.HTTP_400_BAD_REQUEST
        assert after_create_count - before_create_count == 0

    @pytest.mark.django_db()
    def test_updateBuy_portfolioNotBelongToManager_permissionErrorReturned(
        self,
        buy,
        api_client_with_auth_header,
        snapshot,
        portfolio_with_security_change_data,
    ):
        new_portfolio = baker.make('portfolios.Portfolio')
        response = api_client_with_auth_header.patch(
            reverse(
                'portfolios:buy:buy-detail',
                kwargs={
                    'portfolio_uuid': new_portfolio.uuid,
                    'uuid': buy.uuid,
                },
            ),
            data=dict(
                datetime=str(datetime.datetime(2023, 1, 5, 12, 0, 0)),
                inoperative_price=100,
                total_value=100 * 200,
                volume=200,
            ),
        )
        snapshot.assert_match(response.content)
        assert response.status_code == status.HTTP_404_NOT_FOUND

    @pytest.mark.django_db()
    def test_updateBuy_portfolioIDIncorrectButBelongToManager_NotFound(
        self,
        buy,
        api_client_with_auth_header,
        snapshot,
        user,
    ):
        new_portfolio = baker.make('portfolios.Portfolio', portfolio_manager=user)
        PortfolioAccess.objects.create(
            user=user, portfolio=new_portfolio, has_edit_access=True
        )
        response = api_client_with_auth_header.patch(
            reverse(
                'portfolios:buy:buy-detail',
                kwargs={
                    'portfolio_uuid': new_portfolio.uuid,
                    'uuid': buy.uuid,
                },
            ),
            data=dict(
                datetime=str(datetime.datetime(2023, 1, 5, 12, 0, 0)),
                inoperative_price=100,
                total_value=100 * 200,
                volume=200,
            ),
        )
        snapshot.assert_match(response.content)
        assert response.status_code == status.HTTP_404_NOT_FOUND

    @pytest.mark.django_db()
    def test_buyActionExists_updateWithPUT_methodNotAllowed(
        self,
        buy,
        api_client_with_auth_header,
        determined_security,
        portfolio_with_change_data,
        snapshot,
    ):
        response = api_client_with_auth_header.put(
            reverse(
                'portfolios:buy:buy-detail',
                kwargs={
                    'uuid': buy.uuid,
                    'portfolio_uuid': portfolio_with_change_data.uuid,
                },
            ),
            data=dict(
                datetime=str(datetime.datetime(2023, 1, 5, 12, 0, 0)),
                inoperative_price=100,
                total_value=100 * 200,
                volume=200,
                security_id=determined_security.enigma_id,
            ),
        )

        assert response.status_code == status.HTTP_405_METHOD_NOT_ALLOWED
        snapshot.assert_match(response.content)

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
    @pytest.mark.django_db()
    def test_portfolioWithMeetingsExists_editDatatimeOfAction_reapplyMeeingsCalledSinceCorrectDate(
        self,
        mocked_dps_data,
        mocked_capital_raise_registrations_data,
        mocked_capital_raises_data,
        capital_raise_data_from_core,
        dps_data_from_core,
        capital_raise_registration_data_from_core,
        ddn_securities,
        single_portfolio,
        api_client_with_auth_header,
    ):
        mocked_capital_raises_data.return_value = [
            {
                'security_id': ddn_securities[0].enigma_id,
                'decision_date': str(datetime.date(2023, 2, 1)),
                'tracing_number': '71827398127398',
                'license_id': '71827398127398',
                'capital_before_raise': '300_000',
                'outsiders_equity_amount': '0',
                'outsiders_equity_with_stock_right_denial_amount': '0',
                'accumulated_profit_amount': '50_000',
                'retained_earnings_amount': '50_000',
                'revaluation_amount': '50_000',
                'share_premium_amount': '50_000',
                'market_cap_before_raise': '600_000',
                'is_revised': False,
            },
            {
                'security_id': ddn_securities[0].enigma_id,
                'decision_date': str(datetime.date(2023, 2, 10)),
                'tracing_number': '71827398127398',
                'license_id': '71827398127398',
                'capital_before_raise': '300_000',
                'outsiders_equity_amount': '0',
                'outsiders_equity_with_stock_right_denial_amount': '0',
                'accumulated_profit_amount': '50_000',
                'retained_earnings_amount': '50_000',
                'revaluation_amount': '50_000',
                'share_premium_amount': '50_000',
                'market_cap_before_raise': '600_000',
                'is_revised': False,
            },
        ]
        mocked_dps_data.return_value = []
        mocked_capital_raise_registrations_data.return_value = []
        buy_action = Buy.objects.create_with_explicit_actor(
            actor=ActorChoice.MANUAL,
            datetime=datetime.date(2023, 1, 1),
            total_value=100 * 200,
            volume=200,
            inoperative_price=100,
            security=ddn_securities[0],
            portfolio=single_portfolio,
        )

        reapply_meetings_side_effect(buy_action)
        assert BaseAction.objects.all().count() == 3

        api_client_with_auth_header.patch(
            reverse(
                'portfolios:buy:buy-detail',
                kwargs={
                    'uuid': buy_action.uuid,
                    'portfolio_uuid': single_portfolio.uuid,
                },
            ),
            data=dict(
                datetime=str(datetime.datetime(2023, 2, 5, 12, 0, 0)),
            ),
        )
        # Meeting reapply method has been called in ManualActionWithMeetingSideEffectModelSerializer
        assert BaseAction.objects.all().count() == 2

    @pytest.mark.django_db()
    def test_buyActionExists_updateBuyActionToNewerDatetime_underwriteReappliedSinceMinimunDatetime(
        self, api_client_with_auth_header, single_portfolio, underwrite_security
    ):
        buy_action = Buy.objects.create_with_explicit_actor(
            actor=ActorChoice.MANUAL,
            datetime=datetime.datetime(2023, 1, 1, 12, 0, 0),
            total_value=100 * 200,
            volume=200,
            inoperative_price=100,
            security=underwrite_security,
            portfolio=single_portfolio,
        )
        # Underwrite reapply method has been called in Buy Create & Update serializers

        api_client_with_auth_header.patch(
            reverse(
                'portfolios:buy:buy-detail',
                kwargs={
                    'uuid': buy_action.uuid,
                    'portfolio_uuid': single_portfolio.uuid,
                },
            ),
            data=dict(
                datetime=str(datetime.datetime(2023, 2, 5, 12, 0, 0)),
            ),
        )
        assert UnderwriteConversion.objects.all().count() == 1

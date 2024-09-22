import datetime
from unittest import mock

import pytest
from django.utils import timezone
from rest_framework import status
from rest_framework.reverse import reverse

from actions.checkouts.models import CheckoutAndWithdrawal
from actions.models import ActionTypeChoice, BaseAction
from balance.models import BalanceChange
from portfolios.nav_calculator import NAVCalculator
from portfolios.portfolio_analyzer import PortfolioPerformanceAnalyzer
from portfolios.preferences_utils import get_portfolio_preferences
from receivables.models import Receivable
from securities.models import SecurityChange
from units.models import UnitsChange


class TestReceivableCheckoutAndDepositAPI:
    receivables_checkout_url_name = (
        'portfolios:receivables:receivables-checkout-and-deposit'
    )

    @pytest.mark.django_db()
    def test_receivableExists_checkoutAndDepositAPICalled_receivableCheckedOutCorrectly(
        self,
        single_portfolio,
        dps,
        api_client_with_auth_header,
        snapshot,
    ):
        receivable = Receivable.objects.get(causal_action=dps)
        response = api_client_with_auth_header.post(
            reverse(
                self.receivables_checkout_url_name,
                kwargs={
                    'portfolio_uuid': single_portfolio.uuid,
                    'pk': str(receivable.id),
                },
            ),
            data={
                'checkout_datetime': str(datetime.datetime(2023, 1, 2, 12, 0, 0)),
            },
        )
        receivable.refresh_from_db()
        response_json = response.json()
        response_json.pop('id')
        snapshot.assert_match(response_json)
        _cash_flows = list(
            BaseAction.objects.filter(
                portfolio=single_portfolio,
                action_type__in=[
                    ActionTypeChoice.WITHDRAWAL,
                    ActionTypeChoice.DEPOSIT,
                    ActionTypeChoice.SECURITY_WITHDRAWAL,
                    ActionTypeChoice.SECURITY_DEPOSIT,
                    ActionTypeChoice.CHECKOUT_AND_WITHDRAWAL,
                ],
            ).select_related(
                'withdrawal',
                'deposit',
                'securitywithdrawal',
                'securitydeposit',
                'checkoutandwithdrawal',
                'checkoutandwithdrawal__receivable',
            )
        )
        derivative_actions = list(
            BaseAction.objects.filter(
                portfolio=single_portfolio,
                action_type__in=[
                    ActionTypeChoice.BUY,
                    ActionTypeChoice.SALE,
                    ActionTypeChoice.SECURITY_WITHDRAWAL,
                    ActionTypeChoice.SECURITY_DEPOSIT,
                    ActionTypeChoice.OPTION_SETTLEMENT,
                ],
            ).select_related(
                'buy',
                'sale',
                'securitywithdrawal',
                'securitydeposit',
                'optionsettlement',
            )
        )
        _receivables = Receivable.objects.filter(
            portfolio=single_portfolio,
        ).select_related('checkout_and_deposit', 'checkout_and_withdrawal')
        _stock_security_changes = (
            SecurityChange.objects.filter(
                portfolio=single_portfolio,
            )
            .exclude(PortfolioPerformanceAnalyzer.OPTION_QUERY_FILTER)
            .select_related('security')
        )
        _derivatives_security_changes = SecurityChange.objects.filter(
            PortfolioPerformanceAnalyzer.OPTION_QUERY_FILTER,
            portfolio=single_portfolio,
        ).select_related('security')
        _balance_changes = BalanceChange.objects.filter(
            portfolio=single_portfolio,
        )
        _unit_changes = UnitsChange.objects.filter(
            portfolio=single_portfolio,
        )
        calculator = NAVCalculator(
            {'portfolio': single_portfolio},
            target_date=timezone.now().date(),
            stock_sale_commission_rate=get_portfolio_preferences(
                portfolio=single_portfolio, date=timezone.now().date()
            ).stock_sale_commission_rate,
            stock_change_qs=_stock_security_changes,
            derivative_change_qs=_derivatives_security_changes,
            unit_change_qs=_unit_changes,
            balance_change_qs=_balance_changes,
            receivable_qs=_receivables,
            cash_flow_qs=_cash_flows,
            derivatives_actions=derivative_actions,
        )
        calculator.calculate_all()
        assert calculator.value_of_receivables == 0
        assert calculator.units == 0
        assert calculator.total_nav == 200_000
        assert receivable.get_checkout_action() is not None

    @pytest.mark.django_db()
    def test_receivableExists_checkoutAndDepositAPICalledWithNoCheckoutDatetime_badRequestReturned(
        self, single_portfolio, dps, api_client_with_auth_header, snapshot
    ):
        receivable = Receivable.objects.get(causal_action=dps)
        response = api_client_with_auth_header.post(
            reverse(
                self.receivables_checkout_url_name,
                kwargs={
                    'portfolio_uuid': single_portfolio.uuid,
                    'pk': str(receivable.id),
                },
            ),
        )
        assert response.status_code == status.HTTP_400_BAD_REQUEST
        snapshot.assert_match(response.content)
        assert CheckoutAndWithdrawal.objects.all().exists() is False

    @pytest.mark.django_db()
    def test_checkedOutReceivableExists_checkoutAndDepositAPICalled_correctErrorReturned(
        self, single_portfolio, dps, api_client_with_auth_header, snapshot
    ):
        receivable = Receivable.objects.get(causal_action=dps)
        api_client_with_auth_header.post(
            reverse(
                self.receivables_checkout_url_name,
                kwargs={
                    'portfolio_uuid': single_portfolio.uuid,
                    'pk': str(receivable.id),
                },
            ),
            data={
                'checkout_datetime': str(datetime.datetime(2023, 1, 2, 12, 0, 0)),
            },
        )
        response = api_client_with_auth_header.post(
            reverse(
                self.receivables_checkout_url_name,
                kwargs={
                    'portfolio_uuid': single_portfolio.uuid,
                    'pk': str(receivable.id),
                },
            ),
            data={
                'datetime': str(datetime.datetime(2023, 1, 2, 12, 0, 0)),
            },
        )
        snapshot.assert_match(response.content)
        assert response.status_code == status.HTTP_400_BAD_REQUEST

    @pytest.mark.django_db()
    def test_userIsNotOwnerOfPortfolio_checkoutAndDepositAPICalled_correctErrorReturned(
        self, single_portfolio, dps, random_ass_api_client, snapshot
    ):
        receivable = Receivable.objects.get(causal_action=dps)
        response = random_ass_api_client.post(
            reverse(
                self.receivables_checkout_url_name,
                kwargs={
                    'portfolio_uuid': single_portfolio.uuid,
                    'pk': str(receivable.id),
                },
            ),
            data={
                'checkout_datetime': str(datetime.datetime(2023, 1, 2, 12, 0, 0)),
            },
        )
        snapshot.assert_match(response.content)
        assert response.status_code == status.HTTP_403_FORBIDDEN

    @pytest.mark.django_db()
    def test_userIsOwnerButReceivableDoesNotBelongToHisPortfolio_checkoutAndDepositAPICalled_correctErrorReturned(
        self, dps, snapshot, random_ass_api_client_and_his_portfolio
    ):
        receivable = Receivable.objects.get(causal_action=dps)

        response = random_ass_api_client_and_his_portfolio['api_client'].post(
            reverse(
                self.receivables_checkout_url_name,
                kwargs={
                    'portfolio_uuid': random_ass_api_client_and_his_portfolio[
                        'portfolio'
                    ].uuid,
                    'pk': str(receivable.id),
                },
            ),
            data={
                'checkout_datetime': str(datetime.datetime(2023, 1, 2, 12, 0, 0)),
            },
        )
        snapshot.assert_match(response.content)
        assert response.status_code == status.HTTP_404_NOT_FOUND

    @mock.patch('django.utils.timezone.now')
    @pytest.mark.django_db()
    def test_receivableWithPaydayExists_checkoutAndDepositAPICalled_receivableIsNotNegative(
        self,
        mocked_timezone,
        single_portfolio,
        dps_with_payday,
        api_client_with_auth_header,
        snapshot,
    ):
        mocked_timezone.return_value = datetime.datetime(2023, 1, 3, 12, 0, 0)
        receivable = Receivable.objects.get(causal_action=dps_with_payday)
        response = api_client_with_auth_header.post(
            reverse(
                self.receivables_checkout_url_name,
                kwargs={
                    'portfolio_uuid': single_portfolio.uuid,
                    'pk': str(receivable.id),
                },
            ),
            data={
                'checkout_datetime': str(datetime.datetime(2023, 1, 2, 12, 0, 0)),
            },
        )
        receivable.refresh_from_db()
        response_json = response.json()
        response_json.pop('id')
        snapshot.assert_match(response_json)
        _cash_flows = list(
            BaseAction.objects.filter(
                portfolio=single_portfolio,
                action_type__in=[
                    ActionTypeChoice.WITHDRAWAL,
                    ActionTypeChoice.DEPOSIT,
                    ActionTypeChoice.SECURITY_WITHDRAWAL,
                    ActionTypeChoice.SECURITY_DEPOSIT,
                    ActionTypeChoice.CHECKOUT_AND_WITHDRAWAL,
                ],
            ).select_related(
                'withdrawal',
                'deposit',
                'securitywithdrawal',
                'securitydeposit',
                'checkoutandwithdrawal',
                'checkoutandwithdrawal__receivable',
            )
        )
        derivative_actions = list(
            BaseAction.objects.filter(
                portfolio=single_portfolio,
                action_type__in=[
                    ActionTypeChoice.BUY,
                    ActionTypeChoice.SALE,
                    ActionTypeChoice.SECURITY_WITHDRAWAL,
                    ActionTypeChoice.SECURITY_DEPOSIT,
                    ActionTypeChoice.OPTION_SETTLEMENT,
                ],
            ).select_related(
                'buy',
                'sale',
                'securitywithdrawal',
                'securitydeposit',
                'optionsettlement',
            )
        )
        _receivables = Receivable.objects.filter(
            portfolio=single_portfolio,
        ).select_related('checkout_and_deposit', 'checkout_and_withdrawal')
        _stock_security_changes = (
            SecurityChange.objects.filter(
                portfolio=single_portfolio,
            )
            .exclude(PortfolioPerformanceAnalyzer.OPTION_QUERY_FILTER)
            .select_related('security')
        )
        _derivatives_security_changes = SecurityChange.objects.filter(
            PortfolioPerformanceAnalyzer.OPTION_QUERY_FILTER,
            portfolio=single_portfolio,
        ).select_related('security')
        _balance_changes = BalanceChange.objects.filter(
            portfolio=single_portfolio,
        )
        _unit_changes = UnitsChange.objects.filter(
            portfolio=single_portfolio,
        )
        calculator = NAVCalculator(
            {'portfolio': single_portfolio},
            target_date=timezone.now().date(),
            stock_sale_commission_rate=get_portfolio_preferences(
                portfolio=single_portfolio, date=timezone.now().date()
            ).stock_sale_commission_rate,
            stock_change_qs=_stock_security_changes,
            derivative_change_qs=_derivatives_security_changes,
            unit_change_qs=_unit_changes,
            balance_change_qs=_balance_changes,
            receivable_qs=_receivables,
            cash_flow_qs=_cash_flows,
            derivatives_actions=derivative_actions,
        )
        calculator.calculate_all()
        assert calculator.value_of_receivables >= 0


class TestReceivableCheckoutAndWithdrawAPI:
    receivables_checkout_and_withdraw_url_name = (
        'portfolios:receivables:receivables-checkout-and-withdraw'
    )

    @pytest.mark.django_db()
    def test_receivableExists_checkoutAndWithdrawAPICalled_receivableCheckedOutCorrectly(
        self, single_portfolio, dps, api_client_with_auth_header, snapshot
    ):
        receivable = Receivable.objects.get(causal_action=dps)
        response = api_client_with_auth_header.post(
            reverse(
                self.receivables_checkout_and_withdraw_url_name,
                kwargs={
                    'portfolio_uuid': single_portfolio.uuid,
                    'pk': str(receivable.id),
                },
            ),
            data={
                'redemption_nav_per_unit': 1000,
                'checkout_datetime': str(datetime.datetime(2023, 1, 2, 12, 0, 0)),
            },
        )
        receivable.refresh_from_db()
        response_json = response.json()
        response_json.pop('id')
        snapshot.assert_match(response_json)
        _cash_flows = list(
            BaseAction.objects.filter(
                portfolio=single_portfolio,
                action_type__in=[
                    ActionTypeChoice.WITHDRAWAL,
                    ActionTypeChoice.DEPOSIT,
                    ActionTypeChoice.SECURITY_WITHDRAWAL,
                    ActionTypeChoice.SECURITY_DEPOSIT,
                    ActionTypeChoice.CHECKOUT_AND_WITHDRAWAL,
                ],
            ).select_related(
                'withdrawal',
                'deposit',
                'securitywithdrawal',
                'securitydeposit',
                'checkoutandwithdrawal',
                'checkoutandwithdrawal__receivable',
            )
        )
        derivative_actions = list(
            BaseAction.objects.filter(
                portfolio=single_portfolio,
                action_type__in=[
                    ActionTypeChoice.BUY,
                    ActionTypeChoice.SALE,
                    ActionTypeChoice.SECURITY_WITHDRAWAL,
                    ActionTypeChoice.SECURITY_DEPOSIT,
                    ActionTypeChoice.OPTION_SETTLEMENT,
                ],
            ).select_related(
                'buy',
                'sale',
                'securitywithdrawal',
                'securitydeposit',
                'optionsettlement',
            )
        )
        _receivables = Receivable.objects.filter(
            portfolio=single_portfolio,
        ).select_related('checkout_and_deposit', 'checkout_and_withdrawal')
        _stock_security_changes = (
            SecurityChange.objects.filter(
                portfolio=single_portfolio,
            )
            .exclude(PortfolioPerformanceAnalyzer.OPTION_QUERY_FILTER)
            .select_related('security')
        )
        _derivatives_security_changes = SecurityChange.objects.filter(
            PortfolioPerformanceAnalyzer.OPTION_QUERY_FILTER,
            portfolio=single_portfolio,
        ).select_related('security')
        _balance_changes = BalanceChange.objects.filter(
            portfolio=single_portfolio,
        )
        _unit_changes = UnitsChange.objects.filter(
            portfolio=single_portfolio,
        )
        calculator = NAVCalculator(
            {'portfolio': single_portfolio},
            target_date=timezone.now().date(),
            stock_sale_commission_rate=get_portfolio_preferences(
                portfolio=single_portfolio, date=timezone.now().date()
            ).stock_sale_commission_rate,
            stock_change_qs=_stock_security_changes,
            derivative_change_qs=_derivatives_security_changes,
            unit_change_qs=_unit_changes,
            balance_change_qs=_balance_changes,
            receivable_qs=_receivables,
            cash_flow_qs=_cash_flows,
            derivatives_actions=derivative_actions,
        )
        calculator.calculate_all()
        assert calculator.value_of_receivables == 0
        assert calculator.units == -200
        assert calculator.total_nav == 0
        assert receivable.get_checkout_action() is not None

    @pytest.mark.django_db()
    def test_receivableExists_checkoutAndWithdrawAPICalledWithNoCheckoutDatetime_badRequestReturned(
        self, single_portfolio, dps, api_client_with_auth_header, snapshot
    ):
        receivable = Receivable.objects.get(causal_action=dps)
        response = api_client_with_auth_header.post(
            reverse(
                self.receivables_checkout_and_withdraw_url_name,
                kwargs={
                    'portfolio_uuid': single_portfolio.uuid,
                    'pk': str(receivable.id),
                },
            ),
            data={
                'redemption_nav_per_unit': 1000,
            },
        )
        assert response.status_code == status.HTTP_400_BAD_REQUEST
        snapshot.assert_match(response.content)
        assert CheckoutAndWithdrawal.objects.all().exists() is False

    @pytest.mark.django_db()
    def test_checkedOutReceivableExists_checkoutAndWithdrawAPICalled_correctErrorReturned(
        self, single_portfolio, dps, api_client_with_auth_header, snapshot
    ):
        receivable = Receivable.objects.get(causal_action=dps)
        api_client_with_auth_header.post(
            reverse(
                self.receivables_checkout_and_withdraw_url_name,
                kwargs={
                    'portfolio_uuid': single_portfolio.uuid,
                    'pk': str(receivable.id),
                },
            ),
            data={
                'redemption_nav_per_unit': 1000,
                'checkout_datetime': str(datetime.datetime(2023, 1, 2, 12, 0, 0)),
            },
        )
        response = api_client_with_auth_header.post(
            reverse(
                self.receivables_checkout_and_withdraw_url_name,
                kwargs={
                    'portfolio_uuid': single_portfolio.uuid,
                    'pk': str(receivable.id),
                },
            ),
            data={
                'redemption_nav_per_unit': 1000,
                'checkout_datetime': str(datetime.datetime(2023, 1, 2, 12, 0, 0)),
            },
        )
        snapshot.assert_match(response.content)
        assert response.status_code == status.HTTP_400_BAD_REQUEST

    @pytest.mark.django_db()
    def test_userIsNotOwnerOfPortfolio_checkoutAndWithdrawAPICalled_correctErrorReturned(
        self, single_portfolio, dps, random_ass_api_client, snapshot
    ):
        receivable = Receivable.objects.get(causal_action=dps)
        response = random_ass_api_client.post(
            reverse(
                self.receivables_checkout_and_withdraw_url_name,
                kwargs={
                    'portfolio_uuid': single_portfolio.uuid,
                    'pk': str(receivable.id),
                },
            ),
            data={
                'redemption_nav_per_unit': 1000,
                'checkout_datetime': str(datetime.datetime(2023, 1, 2, 12, 0, 0)),
            },
        )
        snapshot.assert_match(response.content)
        assert response.status_code == status.HTTP_403_FORBIDDEN

    @pytest.mark.django_db()
    def test_userIsOwnerButReceivableDoesNotBelongToHisPortfolio_checkoutAndWithdrawAPICalled_correctErrorReturned(
        self, dps, snapshot, random_ass_api_client_and_his_portfolio
    ):
        receivable = Receivable.objects.get(causal_action=dps)

        response = random_ass_api_client_and_his_portfolio['api_client'].post(
            reverse(
                self.receivables_checkout_and_withdraw_url_name,
                kwargs={
                    'portfolio_uuid': random_ass_api_client_and_his_portfolio[
                        'portfolio'
                    ].uuid,
                    'pk': str(receivable.id),
                },
            ),
            data={
                'redemption_nav_per_unit': 1000,
                'checkout_datetime': str(datetime.datetime(2023, 1, 2, 12, 0, 0)),
            },
        )
        snapshot.assert_match(response.content)
        assert response.status_code == status.HTTP_404_NOT_FOUND

    @mock.patch('django.utils.timezone.now')
    @pytest.mark.django_db()
    def test_receivableWithPaydayExists_checkoutAndDepositAPICalled_receivableIsNotNegative(
        self,
        mocked_timezone,
        single_portfolio,
        dps_with_payday,
        api_client_with_auth_header,
        snapshot,
    ):
        mocked_timezone.return_value = datetime.datetime(2023, 1, 3, 12, 0, 0)
        receivable = Receivable.objects.get(causal_action=dps_with_payday)
        response = api_client_with_auth_header.post(
            reverse(
                self.receivables_checkout_and_withdraw_url_name,
                kwargs={
                    'portfolio_uuid': single_portfolio.uuid,
                    'pk': str(receivable.id),
                },
            ),
            data={
                'redemption_nav_per_unit': 1000,
                'checkout_datetime': str(datetime.datetime(2023, 1, 2, 12, 0, 0)),
            },
        )
        receivable.refresh_from_db()
        response_json = response.json()
        response_json.pop('id')
        snapshot.assert_match(response_json)
        _cash_flows = list(
            BaseAction.objects.filter(
                portfolio=single_portfolio,
                action_type__in=[
                    ActionTypeChoice.WITHDRAWAL,
                    ActionTypeChoice.DEPOSIT,
                    ActionTypeChoice.SECURITY_WITHDRAWAL,
                    ActionTypeChoice.SECURITY_DEPOSIT,
                    ActionTypeChoice.CHECKOUT_AND_WITHDRAWAL,
                ],
            ).select_related(
                'withdrawal',
                'deposit',
                'securitywithdrawal',
                'securitydeposit',
                'checkoutandwithdrawal',
                'checkoutandwithdrawal__receivable',
            )
        )
        derivative_actions = list(
            BaseAction.objects.filter(
                portfolio=single_portfolio,
                action_type__in=[
                    ActionTypeChoice.BUY,
                    ActionTypeChoice.SALE,
                    ActionTypeChoice.SECURITY_WITHDRAWAL,
                    ActionTypeChoice.SECURITY_DEPOSIT,
                    ActionTypeChoice.OPTION_SETTLEMENT,
                ],
            ).select_related(
                'buy',
                'sale',
                'securitywithdrawal',
                'securitydeposit',
                'optionsettlement',
            )
        )
        _receivables = Receivable.objects.filter(
            portfolio=single_portfolio,
        ).select_related('checkout_and_deposit', 'checkout_and_withdrawal')
        _stock_security_changes = (
            SecurityChange.objects.filter(
                portfolio=single_portfolio,
            )
            .exclude(PortfolioPerformanceAnalyzer.OPTION_QUERY_FILTER)
            .select_related('security')
        )
        _derivatives_security_changes = SecurityChange.objects.filter(
            PortfolioPerformanceAnalyzer.OPTION_QUERY_FILTER,
            portfolio=single_portfolio,
        ).select_related('security')
        _balance_changes = BalanceChange.objects.filter(
            portfolio=single_portfolio,
        )
        _unit_changes = UnitsChange.objects.filter(
            portfolio=single_portfolio,
        )
        calculator = NAVCalculator(
            {'portfolio': single_portfolio},
            target_date=timezone.now().date(),
            stock_sale_commission_rate=get_portfolio_preferences(
                portfolio=single_portfolio, date=timezone.now().date()
            ).stock_sale_commission_rate,
            stock_change_qs=_stock_security_changes,
            derivative_change_qs=_derivatives_security_changes,
            unit_change_qs=_unit_changes,
            balance_change_qs=_balance_changes,
            receivable_qs=_receivables,
            cash_flow_qs=_cash_flows,
            derivatives_actions=derivative_actions,
        )
        calculator.calculate_all()
        assert calculator.value_of_receivables >= 0

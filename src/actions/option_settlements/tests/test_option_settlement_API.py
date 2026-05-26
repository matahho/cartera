import datetime

import pytest
from django.db.models import Sum
from rest_framework import status
from rest_framework.reverse import reverse

from actions.buys.models import Buy
from actions.option_settlements.models import OptionSettlement
from actions.sales.models import Sale
from portfolios.portfolio_analyzer import PortfolioPerformanceAnalyzer
from securities.models import SecurityChange
from securities.models.option_details import OptionTypeChoices


class TestOptionSettlementAPI:
    @pytest.mark.django_db()
    def test_longCallOptionExists_settlementAPICalled_settledSuccesfully(
        self,
        api_client_with_auth_header,
        single_portfolio,
        call_security_1100,
        determined_security,
        snapshot,
    ):
        Buy.objects.create_manual(
            security=call_security_1100,
            portfolio=single_portfolio,
            datetime=datetime.datetime(2023, 10, 10, 12, 0, 0),
            inoperative_price=100,
            volume=100,
            total_value=100 * 100 * 1000,
        )
        response = api_client_with_auth_header.post(
            reverse(
                'portfolios:option-settlements:long-settlements-list',
                kwargs={'portfolio_uuid': single_portfolio.uuid},
            ),
            data={
                'security_id': call_security_1100.enigma_id,
                'underlying_asset_price': 1300,
                'dismissed_volume': 20,
                'cash_settlement_volume': 40,
                'physical_settlement_volume': 40,
                'datetime': datetime.datetime(2023, 10, 11, 12, 0, 0),
            },
        )
        analyzer = PortfolioPerformanceAnalyzer(single_portfolio)
        assert (
            analyzer.nav_calculator.balance
            == -100 * 100 * 1000 - 40 * 1000 * 1100 + 40 * (1300 - 1100) * 1000
        )
        assert (
            SecurityChange.objects.filter(
                portfolio=single_portfolio, security=determined_security
            ).aggregate(total=Sum('volume_change'))['total']
            == 40 * 1000
        )
        assert (
            SecurityChange.objects.filter(
                portfolio=single_portfolio, security=call_security_1100
            ).aggregate(total=Sum('volume_change'))['total']
            == 0
        )
        snapshot.assert_match(response.content)

    @pytest.mark.django_db()
    def test_longPutOptionExists_settlementAPICalled_settledSuccesfully(
        self,
        api_client_with_auth_header,
        single_portfolio,
        put_security_900,
        determined_security,
        snapshot,
    ):
        Buy.objects.create_manual(
            security=put_security_900,
            portfolio=single_portfolio,
            datetime=datetime.datetime(2023, 10, 10, 12, 0, 0),
            inoperative_price=10,
            volume=100,
            total_value=10 * 100 * 1000,
        )
        response = api_client_with_auth_header.post(
            reverse(
                'portfolios:option-settlements:long-settlements-list',
                kwargs={'portfolio_uuid': single_portfolio.uuid},
            ),
            data={
                'security_id': put_security_900.enigma_id,
                'underlying_asset_price': 800,
                'dismissed_volume': 20,
                'cash_settlement_volume': 40,
                'physical_settlement_volume': 40,
                'datetime': datetime.datetime(2023, 10, 11, 12, 0, 0),
            },
        )
        analyzer = PortfolioPerformanceAnalyzer(single_portfolio)
        assert (
            analyzer.nav_calculator.balance
            == -10 * 100 * 1000 + 40 * 900 * 1000 + 40 * (900 - 800) * 1000
        )
        assert (
            SecurityChange.objects.filter(
                portfolio=single_portfolio, security=determined_security
            ).aggregate(total=Sum('volume_change'))['total']
            == -40 * 1000
        )
        assert (
            SecurityChange.objects.filter(
                portfolio=single_portfolio, security=put_security_900
            ).aggregate(total=Sum('volume_change'))['total']
            == 0
        )
        snapshot.assert_match(response.content)

    @pytest.mark.django_db()
    def test_shortCallOptionExists_settlementAPICalled_settledSuccesfully(
        self,
        api_client_with_auth_header,
        single_portfolio,
        call_security_1100,
        determined_security,
        snapshot,
    ):
        Sale.objects.create_manual(
            security=call_security_1100,
            portfolio=single_portfolio,
            datetime=datetime.datetime(2023, 10, 10, 12, 0, 0),
            inoperative_price=100,
            volume=100,
            total_value=100 * 100 * 1000,
        )
        response = api_client_with_auth_header.post(
            reverse(
                'portfolios:option-settlements:short-settlements-list',
                kwargs={'portfolio_uuid': single_portfolio.uuid},
            ),
            data={
                'security_id': call_security_1100.enigma_id,
                'underlying_asset_price': 1300,
                'dismissed_volume': 20,
                'cash_settlement_volume': 40,
                'physical_settlement_volume': 40,
                'datetime': datetime.datetime(2023, 10, 11, 12, 0, 0),
            },
        )
        analyzer = PortfolioPerformanceAnalyzer(single_portfolio)
        assert (
            analyzer.nav_calculator.balance
            == 100 * 100 * 1000 + 40 * 1100 * 1000 - 40 * (1300 - 1100) * 1000
        )
        assert (
            SecurityChange.objects.filter(
                portfolio=single_portfolio, security=determined_security
            ).aggregate(total=Sum('volume_change'))['total']
            == -40 * 1000
        )
        assert (
            SecurityChange.objects.filter(
                portfolio=single_portfolio, security=call_security_1100
            ).aggregate(total=Sum('volume_change'))['total']
            == 0
        )
        snapshot.assert_match(response.content)

    @pytest.mark.django_db()
    def test_shortPutOptionExists_settlementAPICalled_settledSuccesfully(
        self,
        api_client_with_auth_header,
        django_assert_num_queries,
        single_portfolio,
        put_security_900,
        determined_security,
        snapshot,
    ):
        Sale.objects.create_manual(
            security=put_security_900,
            portfolio=single_portfolio,
            datetime=datetime.datetime(2023, 10, 10, 12, 0, 0),
            inoperative_price=10,
            volume=100,
            total_value=10 * 100 * 1000,
        )
        response = api_client_with_auth_header.post(
            reverse(
                'portfolios:option-settlements:short-settlements-list',
                kwargs={'portfolio_uuid': single_portfolio.uuid},
            ),
            data={
                'security_id': put_security_900.enigma_id,
                'underlying_asset_price': 800,
                'dismissed_volume': 20,
                'cash_settlement_volume': 40,
                'physical_settlement_volume': 40,
                'datetime': datetime.datetime(2023, 10, 11, 12, 0, 0),
            },
        )
        analyzer = PortfolioPerformanceAnalyzer(single_portfolio)
        assert (
            analyzer.nav_calculator.balance
            == 10 * 100 * 1000 - 40 * 900 * 1000 - 40 * (900 - 800) * 1000
        )
        assert (
            SecurityChange.objects.filter(
                portfolio=single_portfolio, security=determined_security
            ).aggregate(total=Sum('volume_change'))['total']
            == 40 * 1000
        )
        assert (
            SecurityChange.objects.filter(
                portfolio=single_portfolio, security=put_security_900
            ).aggregate(total=Sum('volume_change'))['total']
            == 0
        )
        snapshot.assert_match(response.content)

    @pytest.mark.django_db()
    def test_longCallOptionExists_settlementAPICalledWithInvalidInputs_errorReturned(
        self,
        api_client_with_auth_header,
        single_portfolio,
        call_security_1100,
        determined_security,
        snapshot,
    ):
        Buy.objects.create_manual(
            security=call_security_1100,
            portfolio=single_portfolio,
            datetime=datetime.datetime(2023, 10, 10, 12, 0, 0),
            inoperative_price=100,
            volume=100,
            total_value=100 * 100 * 1000,
        )
        response = api_client_with_auth_header.post(
            reverse(
                'portfolios:option-settlements:long-settlements-list',
                kwargs={'portfolio_uuid': single_portfolio.uuid},
            ),
            data={
                'security_id': call_security_1100.enigma_id,
                'underlying_asset_price': 1300,
                'dismissed_volume': -20,
                'cash_settlement_volume': 40,
                'physical_settlement_volume': 40,
                'datetime': datetime.datetime(2023, 10, 11, 12, 0, 0),
            },
        )
        assert OptionSettlement.objects.count() == 0
        assert response.status_code == status.HTTP_400_BAD_REQUEST
        snapshot.assert_match(response.content)

        response = api_client_with_auth_header.post(
            reverse(
                'portfolios:option-settlements:long-settlements-list',
                kwargs={'portfolio_uuid': single_portfolio.uuid},
            ),
            data={
                'security_id': call_security_1100.enigma_id,
                'underlying_asset_price': 1300,
                'dismissed_volume': 20,
                'cash_settlement_volume': -40,
                'physical_settlement_volume': 40,
                'datetime': datetime.datetime(2023, 10, 11, 12, 0, 0),
            },
        )
        assert OptionSettlement.objects.count() == 0
        assert response.status_code == status.HTTP_400_BAD_REQUEST
        snapshot.assert_match(response.content)

        response = api_client_with_auth_header.post(
            reverse(
                'portfolios:option-settlements:long-settlements-list',
                kwargs={'portfolio_uuid': single_portfolio.uuid},
            ),
            data={
                'security_id': call_security_1100.enigma_id,
                'underlying_asset_price': 1300,
                'dismissed_volume': 20,
                'cash_settlement_volume': 40,
                'physical_settlement_volume': -40,
                'datetime': datetime.datetime(2023, 10, 11, 12, 0, 0),
            },
        )
        assert OptionSettlement.objects.count() == 0
        assert response.status_code == status.HTTP_400_BAD_REQUEST
        snapshot.assert_match(response.content)

    @pytest.mark.django_db()
    def test_shortPutOptionExists_settlementAPICalledWithInvalidInput_errorReturned(
        self,
        api_client_with_auth_header,
        single_portfolio,
        put_security_900,
        determined_security,
        snapshot,
    ):
        Sale.objects.create_manual(
            security=put_security_900,
            portfolio=single_portfolio,
            datetime=datetime.datetime(2023, 10, 10, 12, 0, 0),
            inoperative_price=10,
            volume=100,
            total_value=10 * 100 * 1000,
        )
        response = api_client_with_auth_header.post(
            reverse(
                'portfolios:option-settlements:short-settlements-list',
                kwargs={'portfolio_uuid': single_portfolio.uuid},
            ),
            data={
                'security_id': put_security_900.enigma_id,
                'underlying_asset_price': 800,
                'dismissed_volume': -20,
                'cash_settlement_volume': 40,
                'physical_settlement_volume': 40,
                'datetime': datetime.datetime(2023, 10, 11, 12, 0, 0),
            },
        )

        assert OptionSettlement.objects.count() == 0
        assert response.status_code == status.HTTP_400_BAD_REQUEST
        snapshot.assert_match(response.content)

        response = api_client_with_auth_header.post(
            reverse(
                'portfolios:option-settlements:short-settlements-list',
                kwargs={'portfolio_uuid': single_portfolio.uuid},
            ),
            data={
                'security_id': put_security_900.enigma_id,
                'underlying_asset_price': 800,
                'dismissed_volume': 20,
                'cash_settlement_volume': -40,
                'physical_settlement_volume': 40,
                'datetime': datetime.datetime(2023, 10, 11, 12, 0, 0),
            },
        )

        assert OptionSettlement.objects.count() == 0
        assert response.status_code == status.HTTP_400_BAD_REQUEST
        snapshot.assert_match(response.content)

        response = api_client_with_auth_header.post(
            reverse(
                'portfolios:option-settlements:short-settlements-list',
                kwargs={'portfolio_uuid': single_portfolio.uuid},
            ),
            data={
                'security_id': put_security_900.enigma_id,
                'underlying_asset_price': 800,
                'dismissed_volume': 20,
                'cash_settlement_volume': 40,
                'physical_settlement_volume': -40,
                'datetime': datetime.datetime(2023, 10, 11, 12, 0, 0),
            },
        )

        assert OptionSettlement.objects.count() == 0
        assert response.status_code == status.HTTP_400_BAD_REQUEST
        snapshot.assert_match(response.content)

    @pytest.mark.django_db()
    def test_longCallSettlementExists_upateAPICalled_modelUpdatedCorrectly(
        self,
        single_portfolio,
        long_call_settlement,
        api_client_with_auth_header,
        snapshot,
    ):
        response = api_client_with_auth_header.patch(
            reverse(
                'portfolios:option-settlements:long-settlements-detail',
                kwargs={
                    'portfolio_uuid': single_portfolio.uuid,
                    'uuid': long_call_settlement.uuid,
                },
            ),
            data={
                'underlying_asset_price': 800,
                'dismissed_volume': 20,
                'cash_settlement_volume': 40,
                'physical_settlement_volume': 40,
                'datetime': datetime.datetime(2023, 10, 11, 12, 0, 0),
            },
        )
        settlement = OptionSettlement.objects.first()
        assert OptionSettlement.objects.count() == 1
        assert settlement.dismissed_volume == 20
        assert settlement.cash_settlement_volume == 40
        assert settlement.physical_settlement_volume == 40
        assert settlement.underlying_asset_price == 800
        assert settlement.datetime == datetime.datetime(
            2023, 10, 11, 12, 0, 0, tzinfo=datetime.timezone.utc
        )
        snapshot.assert_match(response.content)

    @pytest.mark.django_db()
    def test_longPutSettlementExists_upateAPICalled_modelUpdatedCorrectly(
        self,
        single_portfolio,
        long_put_settlement,
        api_client_with_auth_header,
        snapshot,
    ):
        response = api_client_with_auth_header.patch(
            reverse(
                'portfolios:option-settlements:long-settlements-detail',
                kwargs={
                    'portfolio_uuid': single_portfolio.uuid,
                    'uuid': long_put_settlement.uuid,
                },
            ),
            data={
                'underlying_asset_price': 800,
                'dismissed_volume': 20,
                'cash_settlement_volume': 40,
                'physical_settlement_volume': 40,
                'datetime': datetime.datetime(2023, 10, 11, 12, 0, 0),
            },
        )
        settlement = OptionSettlement.objects.first()
        assert OptionSettlement.objects.count() == 1
        assert settlement.dismissed_volume == 20
        assert settlement.cash_settlement_volume == 40
        assert settlement.physical_settlement_volume == 40
        assert settlement.underlying_asset_price == 800
        assert settlement.datetime == datetime.datetime(
            2023, 10, 11, 12, 0, 0, tzinfo=datetime.timezone.utc
        )
        snapshot.assert_match(response.content)

    @pytest.mark.django_db()
    def test_shortPutSettlementExists_upateAPICalled_modelUpdatedCorrectly(
        self,
        single_portfolio,
        short_put_settlement,
        api_client_with_auth_header,
        snapshot,
    ):
        response = api_client_with_auth_header.patch(
            reverse(
                'portfolios:option-settlements:short-settlements-detail',
                kwargs={
                    'portfolio_uuid': single_portfolio.uuid,
                    'uuid': short_put_settlement.uuid,
                },
            ),
            data={
                'underlying_asset_price': 800,
                'dismissed_volume': 20,
                'cash_settlement_volume': 40,
                'physical_settlement_volume': 40,
                'datetime': datetime.datetime(2023, 10, 11, 12, 0, 0),
            },
        )
        settlement = OptionSettlement.objects.first()
        assert OptionSettlement.objects.count() == 1
        assert settlement.dismissed_volume == -20
        assert settlement.cash_settlement_volume == -40
        assert settlement.physical_settlement_volume == -40
        assert settlement.underlying_asset_price == 800
        assert settlement.datetime == datetime.datetime(
            2023, 10, 11, 12, 0, 0, tzinfo=datetime.timezone.utc
        )
        snapshot.assert_match(response.content)

    @pytest.mark.django_db()
    def test_shortCallSettlementExists_upateAPICalled_modelUpdatedCorrectly(
        self,
        single_portfolio,
        short_call_settlement,
        api_client_with_auth_header,
        snapshot,
    ):
        response = api_client_with_auth_header.patch(
            reverse(
                'portfolios:option-settlements:short-settlements-detail',
                kwargs={
                    'portfolio_uuid': single_portfolio.uuid,
                    'uuid': short_call_settlement.uuid,
                },
            ),
            data={
                'underlying_asset_price': 800,
                'dismissed_volume': 20,
                'cash_settlement_volume': 40,
                'physical_settlement_volume': 40,
                'datetime': datetime.datetime(2023, 10, 11, 12, 0, 0),
            },
        )
        settlement = OptionSettlement.objects.first()
        assert OptionSettlement.objects.count() == 1
        assert settlement.dismissed_volume == -20
        assert settlement.cash_settlement_volume == -40
        assert settlement.physical_settlement_volume == -40
        assert settlement.underlying_asset_price == 800
        assert settlement.datetime == datetime.datetime(
            2023, 10, 11, 12, 0, 0, tzinfo=datetime.timezone.utc
        )
        snapshot.assert_match(response.content)

    @pytest.mark.django_db()
    def test_shortCallSettlementExists_upateAPICalledWithInvalidFields_invalidFieldsIgnored(
        self,
        single_portfolio,
        short_call_settlement,
        api_client_with_auth_header,
        snapshot,
        securities,
        determined_security,
        call_security_1100,
    ):
        response = api_client_with_auth_header.patch(
            reverse(
                'portfolios:option-settlements:short-settlements-detail',
                kwargs={
                    'portfolio_uuid': single_portfolio.uuid,
                    'uuid': short_call_settlement.uuid,
                },
            ),
            data={
                'security_id': securities[1].enigma_id,
                'security': securities[1].enigma_id,
                'dismissed_volume': 20,
                'cash_settlement_volume': 40,
                'physical_settlement_volume': 40,
                'datetime': datetime.datetime(2023, 10, 11, 12, 0, 0),
                'underlying_asset_id': securities[0].enigma_id,
                'underlying_asset': securities[0].enigma_id,
                'underlying_asset_price': 800,
                'contract_size': 500,
                'option_type': 'put',
            },
        )
        settlement = OptionSettlement.objects.first()
        assert OptionSettlement.objects.count() == 1
        assert settlement.dismissed_volume == -20
        assert settlement.cash_settlement_volume == -40
        assert settlement.physical_settlement_volume == -40
        assert settlement.underlying_asset_price == 800
        assert settlement.datetime == datetime.datetime(
            2023, 10, 11, 12, 0, 0, tzinfo=datetime.timezone.utc
        )
        assert settlement.security == call_security_1100
        assert settlement.underlying_asset == determined_security
        assert settlement.contract_size == 1000
        assert settlement.option_type == OptionTypeChoices.CALL

        snapshot.assert_match(response.content)

    @pytest.mark.django_db()
    def test_shortCallSettlementExists_upateAPICalledWithSomeFields_invalidFieldsIgnored(
        self,
        single_portfolio,
        short_call_settlement,
        api_client_with_auth_header,
        snapshot,
        securities,
        determined_security,
        call_security_1100,
    ):
        response = api_client_with_auth_header.patch(
            reverse(
                'portfolios:option-settlements:short-settlements-detail',
                kwargs={
                    'portfolio_uuid': single_portfolio.uuid,
                    'uuid': short_call_settlement.uuid,
                },
            ),
            data={
                'security_id': securities[1].enigma_id,
                'security': securities[1].enigma_id,
                'cash_settlement_volume': 40,
                'datetime': datetime.datetime(2023, 10, 11, 12, 0, 0),
                'underlying_asset_id': securities[0].enigma_id,
                'underlying_asset': securities[0].enigma_id,
                'underlying_asset_price': 800,
                'contract_size': 500,
                'option_type': 'put',
            },
        )
        settlement = OptionSettlement.objects.first()
        assert OptionSettlement.objects.count() == 1
        assert settlement.dismissed_volume == 0
        assert settlement.cash_settlement_volume == -40
        assert settlement.physical_settlement_volume == -50
        assert settlement.underlying_asset_price == 800
        assert settlement.datetime == datetime.datetime(
            2023, 10, 11, 12, 0, 0, tzinfo=datetime.timezone.utc
        )
        assert settlement.security == call_security_1100
        assert settlement.underlying_asset == determined_security
        assert settlement.contract_size == 1000
        assert settlement.option_type == OptionTypeChoices.CALL

        snapshot.assert_match(response.content)

    @pytest.mark.django_db()
    def test_longCallOptionExists_settlementAPICalledWithDefaultedVolume_settledSuccessfully(
        self,
        api_client_with_auth_header,
        single_portfolio,
        call_security_1100,
        determined_security,
        snapshot,
    ):
        Buy.objects.create_manual(
            security=call_security_1100,
            portfolio=single_portfolio,
            datetime=datetime.datetime(2023, 10, 10, 12, 0, 0),
            inoperative_price=100,
            volume=100,
            total_value=100 * 100 * 1000,
        )
        response = api_client_with_auth_header.post(
            reverse(
                'portfolios:option-settlements:long-settlements-list',
                kwargs={'portfolio_uuid': single_portfolio.uuid},
            ),
            data={
                'security_id': call_security_1100.enigma_id,
                'underlying_asset_price': 1300,
                'dismissed_volume': 0,
                'cash_settlement_volume': 0,
                'physical_settlement_volume': 40,
                'defaulted_volume': 30,
                'datetime': datetime.datetime(2023, 10, 11, 12, 0, 0),
            },
        )
        assert response.status_code == status.HTTP_201_CREATED
        analyzer = PortfolioPerformanceAnalyzer(single_portfolio)
        assert analyzer.nav_calculator.balance == (
            -100 * 100 * 1000
            - 40 * 1000 * 1100
            + (1300 - 1100) * 30 * 1000
            + 1100 * 30 * 1000 // 100
        )
        assert (
            SecurityChange.objects.filter(
                portfolio=single_portfolio, security=determined_security
            ).aggregate(total=Sum('volume_change'))['total']
            == 40 * 1000
        )
        assert (
            SecurityChange.objects.filter(
                portfolio=single_portfolio, security=call_security_1100
            ).aggregate(total=Sum('volume_change'))['total']
            == 30
        )
        snapshot.assert_match(response.content)

    @pytest.mark.django_db()
    def test_shortCallOptionExists_settlementAPICalledWithDefaultedVolume_settledSuccessfully(
        self,
        api_client_with_auth_header,
        single_portfolio,
        call_security_1100,
        determined_security,
        snapshot,
    ):
        Sale.objects.create_manual(
            security=call_security_1100,
            portfolio=single_portfolio,
            datetime=datetime.datetime(2023, 10, 10, 12, 0, 0),
            inoperative_price=100,
            volume=100,
            total_value=100 * 100 * 1000,
        )
        response = api_client_with_auth_header.post(
            reverse(
                'portfolios:option-settlements:short-settlements-list',
                kwargs={'portfolio_uuid': single_portfolio.uuid},
            ),
            data={
                'security_id': call_security_1100.enigma_id,
                'underlying_asset_price': 1300,
                'dismissed_volume': 0,
                'cash_settlement_volume': 0,
                'physical_settlement_volume': 40,
                'defaulted_volume': 30,
                'datetime': datetime.datetime(2023, 10, 11, 12, 0, 0),
            },
        )
        assert response.status_code == status.HTTP_201_CREATED
        analyzer = PortfolioPerformanceAnalyzer(single_portfolio)
        assert analyzer.nav_calculator.balance == (
            100 * 100 * 1000
            + 40 * 1000 * 1100
            - (1300 - 1100) * 30 * 1000
            - 1100 * 30 * 1000 // 100
        )
        assert (
            SecurityChange.objects.filter(
                portfolio=single_portfolio, security=determined_security
            ).aggregate(total=Sum('volume_change'))['total']
            == -40 * 1000
        )
        assert (
            SecurityChange.objects.filter(
                portfolio=single_portfolio, security=call_security_1100
            ).aggregate(total=Sum('volume_change'))['total']
            == -30
        )
        snapshot.assert_match(response.content)

    @pytest.mark.django_db()
    def test_longCallOptionExists_settlementAPICalledWithNegativeDefaultedVolume_errorReturned(
        self,
        api_client_with_auth_header,
        single_portfolio,
        call_security_1100,
        snapshot,
    ):
        Buy.objects.create_manual(
            security=call_security_1100,
            portfolio=single_portfolio,
            datetime=datetime.datetime(2023, 10, 10, 12, 0, 0),
            inoperative_price=100,
            volume=100,
            total_value=100 * 100 * 1000,
        )
        response = api_client_with_auth_header.post(
            reverse(
                'portfolios:option-settlements:long-settlements-list',
                kwargs={'portfolio_uuid': single_portfolio.uuid},
            ),
            data={
                'security_id': call_security_1100.enigma_id,
                'underlying_asset_price': 1300,
                'dismissed_volume': 0,
                'cash_settlement_volume': 0,
                'physical_settlement_volume': 40,
                'defaulted_volume': -10,
                'datetime': datetime.datetime(2023, 10, 11, 12, 0, 0),
            },
        )
        assert OptionSettlement.objects.count() == 0
        assert response.status_code == status.HTTP_400_BAD_REQUEST
        snapshot.assert_match(response.content)

    @pytest.mark.django_db()
    def test_shortCallOptionExists_settlementAPICalledWithNegativeDefaultedVolume_errorReturned(
        self,
        api_client_with_auth_header,
        single_portfolio,
        call_security_1100,
        snapshot,
    ):
        Sale.objects.create_manual(
            security=call_security_1100,
            portfolio=single_portfolio,
            datetime=datetime.datetime(2023, 10, 10, 12, 0, 0),
            inoperative_price=100,
            volume=100,
            total_value=100 * 100 * 1000,
        )
        response = api_client_with_auth_header.post(
            reverse(
                'portfolios:option-settlements:short-settlements-list',
                kwargs={'portfolio_uuid': single_portfolio.uuid},
            ),
            data={
                'security_id': call_security_1100.enigma_id,
                'underlying_asset_price': 1300,
                'dismissed_volume': 0,
                'cash_settlement_volume': 0,
                'physical_settlement_volume': 40,
                'defaulted_volume': -10,
                'datetime': datetime.datetime(2023, 10, 11, 12, 0, 0),
            },
        )
        assert OptionSettlement.objects.count() == 0
        assert response.status_code == status.HTTP_400_BAD_REQUEST
        snapshot.assert_match(response.content)

    @pytest.mark.django_db()
    def test_longCallSettlementExists_updateAPICalledWithDefaultedVolume_modelUpdatedCorrectly(
        self,
        single_portfolio,
        long_call_settlement,
        api_client_with_auth_header,
        snapshot,
    ):
        response = api_client_with_auth_header.patch(
            reverse(
                'portfolios:option-settlements:long-settlements-detail',
                kwargs={
                    'portfolio_uuid': single_portfolio.uuid,
                    'uuid': long_call_settlement.uuid,
                },
            ),
            data={
                'underlying_asset_price': 1200,
                'dismissed_volume': 0,
                'cash_settlement_volume': 30,
                'physical_settlement_volume': 50,
                'defaulted_volume': 20,
                'datetime': datetime.datetime(2023, 10, 11, 12, 0, 0),
            },
        )
        settlement = OptionSettlement.objects.first()
        assert OptionSettlement.objects.count() == 1
        assert settlement.dismissed_volume == 0
        assert settlement.cash_settlement_volume == 30
        assert settlement.physical_settlement_volume == 50
        assert settlement.defaulted_volume == 20
        assert settlement.underlying_asset_price == 1200
        snapshot.assert_match(response.content)

    @pytest.mark.django_db()
    def test_shortCallSettlementExists_updateAPICalledWithDefaultedVolume_defaultedVolumeNegated(
        self,
        single_portfolio,
        short_call_settlement,
        api_client_with_auth_header,
        snapshot,
    ):
        response = api_client_with_auth_header.patch(
            reverse(
                'portfolios:option-settlements:short-settlements-detail',
                kwargs={
                    'portfolio_uuid': single_portfolio.uuid,
                    'uuid': short_call_settlement.uuid,
                },
            ),
            data={
                'underlying_asset_price': 1200,
                'dismissed_volume': 0,
                'cash_settlement_volume': 30,
                'physical_settlement_volume': 50,
                'defaulted_volume': 20,
                'datetime': datetime.datetime(2023, 10, 11, 12, 0, 0),
            },
        )
        settlement = OptionSettlement.objects.first()
        assert OptionSettlement.objects.count() == 1
        assert settlement.dismissed_volume == 0
        assert settlement.cash_settlement_volume == -30
        assert settlement.physical_settlement_volume == -50
        assert settlement.defaulted_volume == -20
        assert settlement.underlying_asset_price == 1200
        snapshot.assert_match(response.content)

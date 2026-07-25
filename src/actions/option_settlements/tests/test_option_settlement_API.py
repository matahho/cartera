import datetime
from unittest import mock
import pytest
from django.db.models import Sum
from rest_framework import status
from rest_framework.reverse import reverse
from actions.buys.models import Buy
from actions.capital_raise.models import CapitalRaise
from actions.dps.models import DPS
from actions.models import BaseAction
from actions.option_settlements.models import OptionSettlement
from actions.sales.models import Sale
from portfolios.portfolio_analyzer import PortfolioPerformanceAnalyzer
from securities.models import SecurityChange
from securities.models.option_details import OptionTypeChoices, OptionDetail


@mock.patch(
    'action_importers.meeting_appliers.base_meeting_applier.BaseMeetingApplier._get_meetings_from_core_api',
    lambda x, y, z: [],
)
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
        analyzer.calculate_all()
        assert (
            analyzer.nav_components.balance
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
        analyzer.calculate_all()
        assert (
            analyzer.nav_components.balance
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
        analyzer.calculate_all()
        assert (
            analyzer.nav_components.balance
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
        analyzer.calculate_all()
        assert (
            analyzer.nav_components.balance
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
        analyzer.calculate_all()
        assert analyzer.nav_components.balance == (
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
        analyzer.calculate_all()
        assert analyzer.nav_components.balance == (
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
    def test_portfolioExists_longCallPhysicalSettlementCreated_meetingsReappliedForUnderlyingAsset(
        self,
        mocked_dps_data,
        mocked_capital_raise_registrations_data,
        mocked_capital_raises_data,
        api_client_with_auth_header,
        single_portfolio,
        call_security_1100,
        determined_security,
    ):
        assert DPS.objects.count() == 0
        mocked_capital_raises_data.return_value = []
        mocked_capital_raise_registrations_data.return_value = []
        mocked_dps_data.return_value = [
            {
                'security_id': determined_security.enigma_id,
                'decision_date': '2023-10-15',
                'tracing_number': 'abc-tracing-001',
                'dps': '500',
                'is_revised': False,
            }
        ]
        Buy.objects.create_manual(
            security=call_security_1100,
            portfolio=single_portfolio,
            datetime=datetime.datetime(2023, 10, 10, 12, 0, 0),
            inoperative_price=100,
            volume=100,
            total_value=100 * 100,
        )
        api_client_with_auth_header.post(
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
                'datetime': datetime.datetime(2023, 10, 11, 12, 0, 0),
            },
        )
        assert OptionSettlement.objects.first().get_option_volume_change() == -40

        assert BaseAction.objects.count() == 3
        assert DPS.objects.count() == 1
        dps_instance = DPS.objects.first()
        assert dps_instance.dividend_per_share == 500
        assert (
            dps_instance.share_count
            == 40 * OptionDetail.objects.get(security=call_security_1100).contract_size
        )
        assert (
            dps_instance.get_total_amount()
            == 500
            * 40
            * OptionDetail.objects.get(security=call_security_1100).contract_size
        )
        assert (
            dps_instance.security == OptionSettlement.objects.first().underlying_asset
        )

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
    def test_portfolioExists_longCallPhysicalSettlementDatetimeEdited_meetingsReappliedSinceMinimumDate(
        self,
        mocked_dps_data,
        mocked_capital_raise_registrations_data,
        mocked_capital_raises_data,
        api_client_with_auth_header,
        single_portfolio,
        call_security_1100,
        determined_security,
    ):
        mocked_capital_raises_data.return_value = []
        mocked_capital_raise_registrations_data.return_value = []
        mocked_dps_data.return_value = [
            {
                'security_id': determined_security.enigma_id,
                'decision_date': '2023-10-15',
                'tracing_number': 'abc-tracing-002',
                'dps': '500',
                'is_revised': False,
            }
        ]
        Buy.objects.create_manual(
            security=call_security_1100,
            portfolio=single_portfolio,
            datetime=datetime.datetime(2023, 10, 10, 12, 0, 0),
            inoperative_price=100,
            volume=100,
            total_value=100 * 100 * 1000,
        )
        api_client_with_auth_header.post(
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
                'datetime': datetime.datetime(2023, 10, 11, 12, 0, 0),
            },
        )
        assert BaseAction.objects.count() == 3

        settlement = OptionSettlement.objects.get()
        api_client_with_auth_header.patch(
            reverse(
                'portfolios:option-settlements:long-settlements-detail',
                kwargs={
                    'portfolio_uuid': single_portfolio.uuid,
                    'uuid': settlement.uuid,
                },
            ),
            data={
                'underlying_asset_price': 1300,
                'dismissed_volume': 0,
                'cash_settlement_volume': 0,
                'physical_settlement_volume': 40,
                'datetime': datetime.datetime(2023, 10, 16, 12, 0, 0),
            },
        )

        assert BaseAction.objects.count() == 2  # buy + settlement, no DPS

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
    def test_portfolioExists_longCallPhysicalSettlementCreated_capitalRaisedReappliedForUnderlyingAsset(
        self,
        mocked_dps_data,
        mocked_capital_raise_registrations_data,
        mocked_capital_raises_data,
        api_client_with_auth_header,
        single_portfolio,
        call_security_1100,
        determined_security,
    ):
        assert DPS.objects.count() == 0
        mocked_capital_raises_data.return_value = [
            {
                'security_id': determined_security.enigma_id,
                'decision_date': str(datetime.date(2023, 10, 15)),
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
            }
        ]
        mocked_capital_raise_registrations_data.return_value = []
        mocked_dps_data.return_value = []

        Buy.objects.create_manual(
            security=call_security_1100,
            portfolio=single_portfolio,
            datetime=datetime.datetime(2023, 10, 10, 12, 0, 0),
            inoperative_price=100,
            volume=100,
            total_value=100 * 100,
        )
        api_client_with_auth_header.post(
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
                'datetime': datetime.datetime(2023, 10, 11, 12, 0, 0),
            },
        )
        assert OptionSettlement.objects.first().get_option_volume_change() == -40

        assert BaseAction.objects.count() == 3
        assert CapitalRaise.objects.count() == 1
        cr = CapitalRaise.objects.first()
        assert (
            cr.owned_shares_count_before_raise
            == 40 * call_security_1100.option_detail.contract_size
        )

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
    def test_portfolioExists_longCallPhysicalSettlementCreated_DPSReappliedOnlyOnlyRegisteredShares(
        self,
        mocked_dps_data,
        mocked_capital_raise_registrations_data,
        mocked_capital_raises_data,
        api_client_with_auth_header,
        single_portfolio,
        call_security_1100,
        determined_security,
        dummy_action,
    ):
        SecurityChange.objects.create(
            portfolio=single_portfolio,
            security=determined_security,
            action=dummy_action,
            volume_change=100000000000,
            is_tradable=False,
            datetime=datetime.datetime(2000, 10, 10, 12, 0, 0),
        )
        assert DPS.objects.count() == 0
        mocked_capital_raises_data.return_value = []
        mocked_capital_raise_registrations_data.return_value = []
        mocked_dps_data.return_value = [
            {
                'security_id': determined_security.enigma_id,
                'decision_date': '2023-10-15',
                'tracing_number': 'abc-tracing-001',
                'dps': '500',
                'is_revised': False,
            }
        ]
        Buy.objects.create_manual(
            security=call_security_1100,
            portfolio=single_portfolio,
            datetime=datetime.datetime(2023, 10, 10, 12, 0, 0),
            inoperative_price=100,
            volume=100,
            total_value=100 * 100,
        )
        api_client_with_auth_header.post(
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
                'datetime': datetime.datetime(2023, 10, 11, 12, 0, 0),
            },
        )
        assert OptionSettlement.objects.first().get_option_volume_change() == -40

        assert DPS.objects.count() == 1
        dps_instance = DPS.objects.first()
        assert dps_instance.dividend_per_share == 500
        assert (
            dps_instance.share_count
            == 40 * OptionDetail.objects.get(security=call_security_1100).contract_size
        )
        assert (
            dps_instance.get_total_amount()
            == 500
            * 40
            * OptionDetail.objects.get(security=call_security_1100).contract_size
        )
        assert (
            dps_instance.security == OptionSettlement.objects.first().underlying_asset
        )

    @pytest.mark.django_db()
    def test_settlementWithNegativeCommissionExists_actionsAPICalled_commissionReturnedAsAbsolute(
        self,
        single_portfolio,
        short_call_settlement,
        api_client_with_auth_header,
    ):
        short_call_settlement.settlement_commission_amount = -50
        short_call_settlement.defaulted_penalty_amount = -10
        short_call_settlement.save()

        response = api_client_with_auth_header.get(
            reverse(
                'portfolios:actions:actions-list',
                kwargs={'portfolio_uuid': single_portfolio.uuid},
            ),
            data={'action_type': 'option_settlement'},
        )

        commissions_breakdown = response.json()['results'][0]['details']['commissions']
        assert response.status_code == status.HTTP_200_OK
        assert commissions_breakdown['settlement_commission_amount'] == 50
        assert commissions_breakdown['defaulted_penalty_amount'] == -10

    @pytest.mark.django_db()
    def test_settlementWithZeroVoluems_settlementAPICalled_errorRaised(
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
        assert OptionSettlement.objects.count() == 0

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
                'physical_settlement_volume': 0,
                'datetime': datetime.datetime(2023, 10, 11, 12, 0, 0),
            },
        )
        assert OptionSettlement.objects.count() == 0

        assert response.status_code == status.HTTP_400_BAD_REQUEST

    @pytest.mark.django_db()
    def test_settlementExists_updateVolumesAllToZeroUsingUpdateAPICall_errorRaised(
        self,
        api_client_with_auth_header,
        single_portfolio,
        call_security_1100,
        determined_security,
        snapshot,
        long_call_settlement,
    ):

        assert OptionSettlement.objects.count() == 1
        settlement = OptionSettlement.objects.first()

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
                'dismissed_volume': 0,
                'cash_settlement_volume': 0,
                'physical_settlement_volume': 0,
                'datetime': datetime.datetime(2023, 10, 11, 12, 0, 0),
            },
        )
        assert OptionSettlement.objects.count() == 1
        settlement.refresh_from_db()
        assert settlement.cash_settlement_volume == 50
        assert settlement.physical_settlement_volume == 50

        assert response.status_code == status.HTTP_400_BAD_REQUEST

import datetime

import pytest
from django.db import IntegrityError
from django.db.models import Sum

from actions.buys.models import Buy
from actions.option_settlements.models import OptionSettlement
from actions.sales.models import Sale
from balance.models import BalanceChange
from securities.models import SecurityChange
from securities.models.option_details import OptionTypeChoices


class TestOptionSettlementModel:
    @pytest.mark.django_db()
    def test_optionSettlementVolumesHaveMixedSigns_integrityErrorRaised(
        self, single_portfolio, determined_security, call_security_1100
    ):
        with pytest.raises(IntegrityError):
            OptionSettlement.objects.create_manual(
                security=call_security_1100,
                underlying_asset=determined_security,
                strike_price=1000,
                contract_size=1000,
                underlying_asset_price=1200,
                dismissed_volume=10,
                cash_settlement_volume=-20,
                physical_settlement_volume=0,
                defaulted_volume=0,
                option_type=OptionTypeChoices.CALL,
                portfolio=single_portfolio,
                datetime=datetime.datetime(2023, 1, 2, 12, 0, 0),
            )

    @pytest.mark.django_db()
    def test_optionSettlementExists_sumOfAllVolumeOfSettlementIsZero_integrityErrorRaised(
        self, single_portfolio, determined_security, call_security_1100
    ):

        assert OptionSettlement.objects.count() == 0
        with pytest.raises(IntegrityError):
            OptionSettlement.objects.create_manual(
                security=call_security_1100,
                underlying_asset=determined_security,
                strike_price=1000,
                contract_size=1000,
                underlying_asset_price=1200,
                dismissed_volume=0,
                cash_settlement_volume=0,
                physical_settlement_volume=0,
                defaulted_volume=0,
                option_type=OptionTypeChoices.CALL,
                portfolio=single_portfolio,
                datetime=datetime.datetime(2023, 1, 2, 12, 0, 0),
            )

        assert OptionSettlement.objects.count() == 0

    @pytest.mark.django_db()
    def test_portfolioHasCallOption_inTheMoneyLongCallSettled_correctChangesCreated(
        self, single_portfolio, determined_security, call_security_1100
    ):
        Buy.objects.create_manual(
            portfolio=single_portfolio,
            security=call_security_1100,
            volume=2000,
            total_value=2000 * 200,
            inoperative_price=200,
            datetime=datetime.datetime(2023, 1, 1, 12, 0, 0, 0),
        )
        settlement = OptionSettlement.objects.create_manual(
            security=call_security_1100,
            underlying_asset=determined_security,
            strike_price=1000,
            contract_size=1000,
            underlying_asset_price=1200,
            dismissed_volume=0,
            cash_settlement_volume=0,
            physical_settlement_volume=2000,
            option_type=OptionTypeChoices.CALL,
            portfolio=single_portfolio,
            datetime=datetime.datetime(2023, 1, 2, 12, 0, 0),
        )

        assert (
            SecurityChange.objects.filter(
                security=determined_security,
                portfolio=single_portfolio,
            ).aggregate(Sum('volume_change'))['volume_change__sum']
            == 1000 * 2000
        )
        assert (
            SecurityChange.objects.filter(
                security=call_security_1100,
                portfolio=single_portfolio,
            ).aggregate(Sum('volume_change'))['volume_change__sum']
            == 0
        )
        assert (
            BalanceChange.objects.filter(
                portfolio=single_portfolio, action=settlement
            ).count()
            == 1
        )
        assert BalanceChange.objects.get(
            portfolio=single_portfolio, action=settlement
        ).change_amount == -(1000 * 1000 * 2000)

    @pytest.mark.django_db()
    def test_portfolioHasCallOption_outOfTheMoneyLongCallSettled_correctChangesCreated(
        self, single_portfolio, determined_security, call_security_1100
    ):
        Buy.objects.create_manual(
            portfolio=single_portfolio,
            security=call_security_1100,
            volume=2000,
            total_value=2000 * 200,
            inoperative_price=200,
            datetime=datetime.datetime(2023, 1, 1, 12, 0, 0, 0),
        )
        settlement = OptionSettlement.objects.create_manual(
            security=call_security_1100,
            underlying_asset=determined_security,
            strike_price=1000,
            contract_size=1000,
            underlying_asset_price=900,
            dismissed_volume=2000,
            cash_settlement_volume=0,
            physical_settlement_volume=0,
            option_type=OptionTypeChoices.CALL,
            portfolio=single_portfolio,
            datetime=datetime.datetime(2023, 1, 2, 12, 0, 0),
        )

        assert (
            SecurityChange.objects.filter(
                security=determined_security,
                portfolio=single_portfolio,
            ).aggregate(Sum('volume_change'))['volume_change__sum']
            or 0 == 0
        )

        assert (
            SecurityChange.objects.filter(
                security=call_security_1100,
                portfolio=single_portfolio,
            ).aggregate(Sum('volume_change'))['volume_change__sum']
            == 0
        )
        assert (
            BalanceChange.objects.filter(
                portfolio=single_portfolio, action=settlement
            ).count()
            == 1
        )
        assert (
            BalanceChange.objects.get(
                portfolio=single_portfolio, action=settlement
            ).change_amount
            == 0
        )

    @pytest.mark.django_db()
    def test_portfolioHasCallOption_atTheMoneyLongCallSettledWithCash_correctChangesCreated(
        self, single_portfolio, determined_security, call_security_1100
    ):
        Buy.objects.create_manual(
            portfolio=single_portfolio,
            security=call_security_1100,
            volume=2000,
            total_value=2000 * 200,
            inoperative_price=200,
            datetime=datetime.datetime(2023, 1, 1, 12, 0, 0, 0),
        )
        settlement = OptionSettlement.objects.create_manual(
            security=call_security_1100,
            underlying_asset=determined_security,
            strike_price=1000,
            contract_size=1000,
            underlying_asset_price=1000,
            dismissed_volume=0,
            cash_settlement_volume=2000,
            physical_settlement_volume=0,
            option_type=OptionTypeChoices.CALL,
            portfolio=single_portfolio,
            datetime=datetime.datetime(2023, 1, 2, 12, 0, 0),
        )

        assert (
            SecurityChange.objects.filter(
                security=determined_security,
                portfolio=single_portfolio,
            ).aggregate(Sum('volume_change'))['volume_change__sum']
            or 0 == 0
        )

        assert (
            SecurityChange.objects.filter(
                security=call_security_1100,
                portfolio=single_portfolio,
            ).aggregate(Sum('volume_change'))['volume_change__sum']
            == 0
        )
        assert (
            BalanceChange.objects.filter(
                portfolio=single_portfolio, action=settlement
            ).count()
            == 1
        )
        assert (
            BalanceChange.objects.get(
                portfolio=single_portfolio, action=settlement
            ).change_amount
            == 0
        )

    @pytest.mark.django_db()
    def test_portfolioHasCallOption_inTheMoneyLongCallComboSettlement_correctChangesCreated(
        self, single_portfolio, determined_security, call_security_1100
    ):
        Buy.objects.create_manual(
            portfolio=single_portfolio,
            security=call_security_1100,
            volume=2000,
            total_value=2000 * 200,
            inoperative_price=200,
            datetime=datetime.datetime(2023, 1, 1, 12, 0, 0, 0),
        )
        settlement = OptionSettlement.objects.create_manual(
            security=call_security_1100,
            underlying_asset=determined_security,
            strike_price=1000,
            contract_size=1000,
            underlying_asset_price=1100,
            dismissed_volume=400,
            cash_settlement_volume=1000,
            physical_settlement_volume=500,
            option_type=OptionTypeChoices.CALL,
            portfolio=single_portfolio,
            datetime=datetime.datetime(2023, 1, 2, 12, 0, 0),
        )

        assert (
            SecurityChange.objects.filter(
                security=determined_security,
                portfolio=single_portfolio,
            ).aggregate(Sum('volume_change'))['volume_change__sum']
            == 500 * 1000
        )

        assert (
            SecurityChange.objects.filter(
                security=call_security_1100,
                portfolio=single_portfolio,
            ).aggregate(Sum('volume_change'))['volume_change__sum']
            == 100
        )
        assert (
            BalanceChange.objects.filter(
                portfolio=single_portfolio, action=settlement
            ).count()
            == 1
        )
        assert BalanceChange.objects.get(
            portfolio=single_portfolio, action=settlement
        ).change_amount == (1000 * 100 * 1000 - 500 * 1000 * 1000)

    @pytest.mark.django_db()
    def test_portfolioWithShortCallOptions_inTheMoneyLongCallSettledPhysically_correctChangesCreated(
        self, single_portfolio, determined_security, call_security_1100
    ):
        Sale.objects.create_manual(
            portfolio=single_portfolio,
            security=call_security_1100,
            volume=2000,
            total_value=2000 * 200,
            inoperative_price=200,
            datetime=datetime.datetime(2023, 1, 1, 12, 0, 0, 0),
        )
        settlement = OptionSettlement.objects.create_manual(
            security=call_security_1100,
            underlying_asset=determined_security,
            strike_price=1000,
            contract_size=1000,
            underlying_asset_price=1100,
            dismissed_volume=0,
            cash_settlement_volume=0,
            physical_settlement_volume=-2000,
            option_type=OptionTypeChoices.CALL,
            portfolio=single_portfolio,
            datetime=datetime.datetime(2023, 1, 2, 12, 0, 0),
        )

        assert (
            SecurityChange.objects.filter(
                security=determined_security,
                portfolio=single_portfolio,
            ).aggregate(Sum('volume_change'))['volume_change__sum']
            == -2000 * 1000
        )

        assert (
            SecurityChange.objects.filter(
                security=call_security_1100,
                portfolio=single_portfolio,
            ).aggregate(Sum('volume_change'))['volume_change__sum']
            == 0
        )
        assert (
            BalanceChange.objects.filter(
                portfolio=single_portfolio, action=settlement
            ).count()
            == 1
        )
        assert BalanceChange.objects.get(
            portfolio=single_portfolio, action=settlement
        ).change_amount == (2000 * 1000 * 1000)

    @pytest.mark.django_db()
    def test_portfolioWithShortCallOptions_inTheMoneyLongCallComboSettlement_correctChangesCreated(
        self, single_portfolio, determined_security, call_security_1100
    ):
        Sale.objects.create_manual(
            portfolio=single_portfolio,
            security=call_security_1100,
            volume=2000,
            total_value=2000 * 200,
            inoperative_price=200,
            datetime=datetime.datetime(2023, 1, 1, 12, 0, 0, 0),
        )
        settlement = OptionSettlement.objects.create_manual(
            security=call_security_1100,
            underlying_asset=determined_security,
            strike_price=1000,
            contract_size=1000,
            underlying_asset_price=1100,
            dismissed_volume=-400,
            cash_settlement_volume=-500,
            physical_settlement_volume=-1000,
            option_type=OptionTypeChoices.CALL,
            portfolio=single_portfolio,
            datetime=datetime.datetime(2023, 1, 2, 12, 0, 0),
        )

        assert (
            SecurityChange.objects.filter(
                security=determined_security,
                portfolio=single_portfolio,
            ).aggregate(Sum('volume_change'))['volume_change__sum']
            == -1000 * 1000
        )

        assert (
            SecurityChange.objects.filter(
                security=call_security_1100,
                portfolio=single_portfolio,
            ).aggregate(Sum('volume_change'))['volume_change__sum']
            == -100
        )
        assert (
            BalanceChange.objects.filter(
                portfolio=single_portfolio, action=settlement
            ).count()
            == 1
        )
        assert BalanceChange.objects.get(
            portfolio=single_portfolio, action=settlement
        ).change_amount == (1000 * 1000 * 1000 - 1000 * 100 * 500)

    @pytest.mark.django_db()
    def test_portfolioWithLongPutOptions_inTheMoneyPhysicalSettlementCreated_correctChangesCreated(
        self, single_portfolio, determined_security, put_security_900
    ):
        Buy.objects.create_manual(
            portfolio=single_portfolio,
            security=put_security_900,
            volume=2000,
            total_value=2000 * 200,
            inoperative_price=200,
            datetime=datetime.datetime(2023, 1, 1, 12, 0, 0, 0),
        )
        settlement = OptionSettlement.objects.create_manual(
            security=put_security_900,
            underlying_asset=determined_security,
            strike_price=1000,
            contract_size=1000,
            underlying_asset_price=900,
            dismissed_volume=0,
            cash_settlement_volume=0,
            physical_settlement_volume=2000,
            option_type=OptionTypeChoices.PUT,
            portfolio=single_portfolio,
            datetime=datetime.datetime(2023, 1, 2, 12, 0, 0),
        )

        assert (
            SecurityChange.objects.filter(
                security=determined_security,
                portfolio=single_portfolio,
            ).aggregate(Sum('volume_change'))['volume_change__sum']
            == -2000 * 1000
        )

        assert (
            SecurityChange.objects.filter(
                security=put_security_900,
                portfolio=single_portfolio,
            ).aggregate(Sum('volume_change'))['volume_change__sum']
            == 0
        )
        assert (
            BalanceChange.objects.filter(
                portfolio=single_portfolio, action=settlement
            ).count()
            == 1
        )
        assert BalanceChange.objects.get(
            portfolio=single_portfolio, action=settlement
        ).change_amount == (1000 * 1000 * 2000)

    @pytest.mark.django_db()
    def test_portfolioWithLongPutOptions_inTheMoneyComboSettlementCreated_correctChangesCreated(
        self, single_portfolio, determined_security, put_security_900
    ):
        Buy.objects.create_manual(
            portfolio=single_portfolio,
            security=put_security_900,
            volume=2000,
            total_value=2000 * 200,
            inoperative_price=200,
            datetime=datetime.datetime(2023, 1, 1, 12, 0, 0, 0),
        )
        settlement = OptionSettlement.objects.create_manual(
            security=put_security_900,
            underlying_asset=determined_security,
            strike_price=1000,
            contract_size=1000,
            underlying_asset_price=900,
            dismissed_volume=600,
            cash_settlement_volume=400,
            physical_settlement_volume=1000,
            option_type=OptionTypeChoices.PUT,
            portfolio=single_portfolio,
            datetime=datetime.datetime(2023, 1, 2, 12, 0, 0),
        )

        assert (
            SecurityChange.objects.filter(
                security=determined_security,
                portfolio=single_portfolio,
            ).aggregate(Sum('volume_change'))['volume_change__sum']
            == -1000 * 1000
        )

        assert (
            SecurityChange.objects.filter(
                security=put_security_900,
                portfolio=single_portfolio,
            ).aggregate(Sum('volume_change'))['volume_change__sum']
            == 0
        )
        assert (
            BalanceChange.objects.filter(
                portfolio=single_portfolio, action=settlement
            ).count()
            == 1
        )
        assert BalanceChange.objects.get(
            portfolio=single_portfolio, action=settlement
        ).change_amount == (1000 * 1000 * 1000 + 100 * 1000 * 400)

    @pytest.mark.django_db()
    def test_portfolioWithShortPutOptions_inTheMoneyPhysicalSettlementCreated_correctChangesCreated(
        self, single_portfolio, determined_security, put_security_900
    ):
        Sale.objects.create_manual(
            portfolio=single_portfolio,
            security=put_security_900,
            volume=2000,
            total_value=2000 * 200,
            inoperative_price=200,
            datetime=datetime.datetime(2023, 1, 1, 12, 0, 0, 0),
        )
        settlement = OptionSettlement.objects.create_manual(
            security=put_security_900,
            underlying_asset=determined_security,
            strike_price=1000,
            contract_size=1000,
            underlying_asset_price=900,
            dismissed_volume=0,
            cash_settlement_volume=0,
            physical_settlement_volume=-2000,
            option_type=OptionTypeChoices.PUT,
            portfolio=single_portfolio,
            datetime=datetime.datetime(2023, 1, 2, 12, 0, 0),
        )

        assert (
            SecurityChange.objects.filter(
                security=determined_security,
                portfolio=single_portfolio,
            ).aggregate(Sum('volume_change'))['volume_change__sum']
            == 2000 * 1000
        )

        assert (
            SecurityChange.objects.filter(
                security=put_security_900,
                portfolio=single_portfolio,
            ).aggregate(Sum('volume_change'))['volume_change__sum']
            == 0
        )
        assert (
            BalanceChange.objects.filter(
                portfolio=single_portfolio, action=settlement
            ).count()
            == 1
        )
        assert BalanceChange.objects.get(
            portfolio=single_portfolio, action=settlement
        ).change_amount == -(1000 * 1000 * 2000)

    @pytest.mark.django_db()
    def test_portfolioWithShortPutOptions_inTheMoneyComboSettlementCreated_correctChangesCreated(
        self, single_portfolio, determined_security, put_security_900
    ):
        Sale.objects.create_manual(
            portfolio=single_portfolio,
            security=put_security_900,
            volume=2000,
            total_value=2000 * 200,
            inoperative_price=200,
            datetime=datetime.datetime(2023, 1, 1, 12, 0, 0, 0),
        )
        settlement = OptionSettlement.objects.create_manual(
            security=put_security_900,
            underlying_asset=determined_security,
            strike_price=1000,
            contract_size=1000,
            underlying_asset_price=900,
            dismissed_volume=-600,
            cash_settlement_volume=-400,
            physical_settlement_volume=-1000,
            option_type=OptionTypeChoices.PUT,
            portfolio=single_portfolio,
            datetime=datetime.datetime(2023, 1, 2, 12, 0, 0),
        )

        assert (
            SecurityChange.objects.filter(
                security=determined_security,
                portfolio=single_portfolio,
            ).aggregate(Sum('volume_change'))['volume_change__sum']
            == 1000 * 1000
        )

        assert (
            SecurityChange.objects.filter(
                security=put_security_900,
                portfolio=single_portfolio,
            ).aggregate(Sum('volume_change'))['volume_change__sum']
            == 0
        )
        assert (
            BalanceChange.objects.filter(
                portfolio=single_portfolio, action=settlement
            ).count()
            == 1
        )
        assert BalanceChange.objects.get(
            portfolio=single_portfolio, action=settlement
        ).change_amount == -(1000 * 1000 * 1000 + 100 * 1000 * 400)

    @pytest.mark.django_db()
    def test_portfolioHasCallOption_tryToCreateOptionWithSameCSDTransactionID_constraintError(
        self, single_portfolio, determined_security, call_security_1100
    ):
        Buy.objects.create_manual(
            portfolio=single_portfolio,
            security=call_security_1100,
            volume=2000,
            total_value=2000 * 200,
            inoperative_price=200,
            datetime=datetime.datetime(2023, 1, 1, 12, 0, 0, 0),
        )
        OptionSettlement.objects.create_manual(
            security=call_security_1100,
            underlying_asset=determined_security,
            strike_price=1000,
            contract_size=1000,
            underlying_asset_price=1200,
            dismissed_volume=0,
            cash_settlement_volume=0,
            physical_settlement_volume=2000,
            option_type=OptionTypeChoices.CALL,
            portfolio=single_portfolio,
            datetime=datetime.datetime(2023, 1, 2, 12, 0, 0),
            csd_transaction_id='IR-1234',
        )

        Buy.objects.create_manual(
            portfolio=single_portfolio,
            security=call_security_1100,
            volume=2000,
            total_value=2000 * 200,
            inoperative_price=200,
            datetime=datetime.datetime(2023, 1, 1, 12, 0, 0, 0),
        )

        with pytest.raises(IntegrityError):
            OptionSettlement.objects.create_manual(
                security=call_security_1100,
                underlying_asset=determined_security,
                strike_price=1000,
                contract_size=1000,
                underlying_asset_price=1200,
                dismissed_volume=0,
                cash_settlement_volume=0,
                physical_settlement_volume=2000,
                option_type=OptionTypeChoices.CALL,
                portfolio=single_portfolio,
                datetime=datetime.datetime(2023, 1, 2, 12, 0, 0),
                csd_transaction_id='IR-1234',
            )
        assert OptionSettlement.objects.count() == 1

    @pytest.mark.django_db()
    def test_portfolioHasLongCallOption_withDefaultedVolume_correctChangesCreated(
        self, single_portfolio, determined_security, call_security_1100
    ):
        Buy.objects.create_manual(
            portfolio=single_portfolio,
            security=call_security_1100,
            volume=2000,
            total_value=2000 * 200,
            inoperative_price=200,
            datetime=datetime.datetime(2023, 1, 1, 12, 0, 0, 0),
        )
        settlement = OptionSettlement.objects.create_manual(
            security=call_security_1100,
            underlying_asset=determined_security,
            strike_price=1000,
            contract_size=1000,
            underlying_asset_price=1200,
            dismissed_volume=0,
            cash_settlement_volume=0,
            physical_settlement_volume=1000,
            defaulted_volume=1000,
            option_type=OptionTypeChoices.CALL,
            portfolio=single_portfolio,
            datetime=datetime.datetime(2023, 1, 2, 12, 0, 0),
        )

        assert (
            SecurityChange.objects.filter(
                security=determined_security,
                portfolio=single_portfolio,
            ).aggregate(Sum('volume_change'))['volume_change__sum']
            == 1000 * 1000
        )
        assert (
            SecurityChange.objects.filter(
                security=call_security_1100,
                portfolio=single_portfolio,
            ).aggregate(Sum('volume_change'))['volume_change__sum']
            == 0
        )
        assert (
            BalanceChange.objects.filter(
                portfolio=single_portfolio, action=settlement
            ).count()
            == 1
        )
        assert BalanceChange.objects.get(
            portfolio=single_portfolio, action=settlement
        ).change_amount == -(1000 * 1000 * 1000) + (200 * 1000 * 1000) + (
            1000 * 1000 * 1000 // 100
        )

    @pytest.mark.django_db()
    def test_portfolioHasShortCallOption_withDefaultedVolume_correctChangesCreated(
        self, single_portfolio, determined_security, call_security_1100
    ):
        Sale.objects.create_manual(
            portfolio=single_portfolio,
            security=call_security_1100,
            volume=2000,
            total_value=2000 * 200,
            inoperative_price=200,
            datetime=datetime.datetime(2023, 1, 1, 12, 0, 0, 0),
        )
        settlement = OptionSettlement.objects.create_manual(
            security=call_security_1100,
            underlying_asset=determined_security,
            strike_price=1000,
            contract_size=1000,
            underlying_asset_price=1200,
            dismissed_volume=0,
            cash_settlement_volume=0,
            physical_settlement_volume=-1000,
            defaulted_volume=-1000,
            option_type=OptionTypeChoices.CALL,
            portfolio=single_portfolio,
            datetime=datetime.datetime(2023, 1, 2, 12, 0, 0),
        )

        assert (
            SecurityChange.objects.filter(
                security=determined_security,
                portfolio=single_portfolio,
            ).aggregate(Sum('volume_change'))['volume_change__sum']
            == -1000 * 1000
        )
        assert (
            SecurityChange.objects.filter(
                security=call_security_1100,
                portfolio=single_portfolio,
            ).aggregate(Sum('volume_change'))['volume_change__sum']
            == 0
        )
        assert (
            BalanceChange.objects.filter(
                portfolio=single_portfolio, action=settlement
            ).count()
            == 1
        )
        assert BalanceChange.objects.get(
            portfolio=single_portfolio, action=settlement
        ).change_amount == (1000 * 1000 * 1000) - (200 * 1000 * 1000) - (
            1000 * 1000 * 1000 // 100
        )

    @pytest.mark.django_db()
    def test_portfolioHasLongPutOption_withDefaultedVolume_correctChangesCreated(
        self, single_portfolio, determined_security, put_security_900
    ):
        Buy.objects.create_manual(
            portfolio=single_portfolio,
            security=put_security_900,
            volume=2000,
            total_value=2000 * 200,
            inoperative_price=200,
            datetime=datetime.datetime(2023, 1, 1, 12, 0, 0, 0),
        )
        settlement = OptionSettlement.objects.create_manual(
            security=put_security_900,
            underlying_asset=determined_security,
            strike_price=1000,
            contract_size=1000,
            underlying_asset_price=800,
            dismissed_volume=0,
            cash_settlement_volume=0,
            physical_settlement_volume=1000,
            defaulted_volume=1000,
            option_type=OptionTypeChoices.PUT,
            portfolio=single_portfolio,
            datetime=datetime.datetime(2023, 1, 2, 12, 0, 0),
        )

        assert (
            SecurityChange.objects.filter(
                security=determined_security,
                portfolio=single_portfolio,
            ).aggregate(Sum('volume_change'))['volume_change__sum']
            == -1000 * 1000
        )
        assert (
            SecurityChange.objects.filter(
                security=put_security_900,
                portfolio=single_portfolio,
            ).aggregate(Sum('volume_change'))['volume_change__sum']
            == 0
        )
        assert (
            BalanceChange.objects.filter(
                portfolio=single_portfolio, action=settlement
            ).count()
            == 1
        )
        assert BalanceChange.objects.get(
            portfolio=single_portfolio, action=settlement
        ).change_amount == (1000 * 1000 * 1000) + (200 * 1000 * 1000) + (
            1000 * 1000 * 1000 // 100
        )

    @pytest.mark.django_db()
    def test_portfolioHasShortPutOption_withDefaultedVolume_correctChangesCreated(
        self, single_portfolio, determined_security, put_security_900
    ):
        Sale.objects.create_manual(
            portfolio=single_portfolio,
            security=put_security_900,
            volume=2000,
            total_value=2000 * 200,
            inoperative_price=200,
            datetime=datetime.datetime(2023, 1, 1, 12, 0, 0, 0),
        )
        settlement = OptionSettlement.objects.create_manual(
            security=put_security_900,
            underlying_asset=determined_security,
            strike_price=1000,
            contract_size=1000,
            underlying_asset_price=800,
            dismissed_volume=0,
            cash_settlement_volume=0,
            physical_settlement_volume=-1000,
            defaulted_volume=-1000,
            option_type=OptionTypeChoices.PUT,
            portfolio=single_portfolio,
            datetime=datetime.datetime(2023, 1, 2, 12, 0, 0),
        )

        assert (
            SecurityChange.objects.filter(
                security=determined_security,
                portfolio=single_portfolio,
            ).aggregate(Sum('volume_change'))['volume_change__sum']
            == 1000 * 1000
        )
        assert (
            SecurityChange.objects.filter(
                security=put_security_900,
                portfolio=single_portfolio,
            ).aggregate(Sum('volume_change'))['volume_change__sum']
            == 0
        )
        assert (
            BalanceChange.objects.filter(
                portfolio=single_portfolio, action=settlement
            ).count()
            == 1
        )
        assert BalanceChange.objects.get(
            portfolio=single_portfolio, action=settlement
        ).change_amount == -(1000 * 1000 * 1000) - (200 * 1000 * 1000) - (
            1000 * 1000 * 1000 // 100
        )

    @pytest.mark.django_db()
    def test_portfolioHasLongCallOption_withOTMDefaultedVolume_onlyPenaltyPaid(
        self, single_portfolio, determined_security, call_security_1100
    ):
        Buy.objects.create_manual(
            portfolio=single_portfolio,
            security=call_security_1100,
            volume=2000,
            total_value=2000 * 200,
            inoperative_price=200,
            datetime=datetime.datetime(2023, 1, 1, 12, 0, 0, 0),
        )
        # Buyer exercises an OTM call — underlying (900) < strike (1000)
        settlement = OptionSettlement.objects.create_manual(
            security=call_security_1100,
            underlying_asset=determined_security,
            strike_price=1000,
            contract_size=1000,
            underlying_asset_price=900,
            dismissed_volume=0,
            cash_settlement_volume=0,
            physical_settlement_volume=0,
            defaulted_volume=1000,
            option_type=OptionTypeChoices.CALL,
            portfolio=single_portfolio,
            datetime=datetime.datetime(2023, 1, 2, 12, 0, 0),
        )

        assert (
            BalanceChange.objects.filter(
                portfolio=single_portfolio, action=settlement
            ).count()
            == 1
        )
        # No moneyness differential (OTM), only 1% default penalty
        assert (
            BalanceChange.objects.get(
                portfolio=single_portfolio, action=settlement
            ).change_amount
            == 1000 * 1000 * 1000 // 100
        )

    @pytest.mark.django_db()
    def test_portfolioHasShortCallOption_withOTMDefaultedVolume_onlyPenaltyPaid(
        self, single_portfolio, determined_security, call_security_1100
    ):
        Sale.objects.create_manual(
            portfolio=single_portfolio,
            security=call_security_1100,
            volume=2000,
            total_value=2000 * 200,
            inoperative_price=200,
            datetime=datetime.datetime(2023, 1, 1, 12, 0, 0, 0),
        )
        # Buyer exercises an OTM call — underlying (900) < strike (1000), seller defaults
        settlement = OptionSettlement.objects.create_manual(
            security=call_security_1100,
            underlying_asset=determined_security,
            strike_price=1000,
            contract_size=1000,
            underlying_asset_price=900,
            dismissed_volume=0,
            cash_settlement_volume=0,
            physical_settlement_volume=0,
            defaulted_volume=-1000,
            option_type=OptionTypeChoices.CALL,
            portfolio=single_portfolio,
            datetime=datetime.datetime(2023, 1, 2, 12, 0, 0),
        )

        assert (
            BalanceChange.objects.filter(
                portfolio=single_portfolio, action=settlement
            ).count()
            == 1
        )
        # No moneyness differential (OTM), seller only pays the 1% default penalty
        assert BalanceChange.objects.get(
            portfolio=single_portfolio, action=settlement
        ).change_amount == -(1000 * 1000 * 1000 // 100)

    @pytest.mark.django_db()
    def test_portfolioHasLongCallOption_comboWithDefaultedVolume_correctChangesCreated(
        self, single_portfolio, determined_security, call_security_1100
    ):
        Buy.objects.create_manual(
            portfolio=single_portfolio,
            security=call_security_1100,
            volume=2000,
            total_value=2000 * 200,
            inoperative_price=200,
            datetime=datetime.datetime(2023, 1, 1, 12, 0, 0, 0),
        )
        settlement = OptionSettlement.objects.create_manual(
            security=call_security_1100,
            underlying_asset=determined_security,
            strike_price=1000,
            contract_size=1000,
            underlying_asset_price=1200,
            dismissed_volume=500,
            cash_settlement_volume=500,
            physical_settlement_volume=500,
            defaulted_volume=500,
            option_type=OptionTypeChoices.CALL,
            portfolio=single_portfolio,
            datetime=datetime.datetime(2023, 1, 2, 12, 0, 0),
        )

        assert (
            SecurityChange.objects.filter(
                security=determined_security,
                portfolio=single_portfolio,
            ).aggregate(Sum('volume_change'))['volume_change__sum']
            == 500 * 1000
        )
        assert (
            SecurityChange.objects.filter(
                security=call_security_1100,
                portfolio=single_portfolio,
            ).aggregate(Sum('volume_change'))['volume_change__sum']
            == 0
        )
        assert (
            BalanceChange.objects.filter(
                portfolio=single_portfolio, action=settlement
            ).count()
            == 1
        )
        assert BalanceChange.objects.get(
            portfolio=single_portfolio, action=settlement
        ).change_amount == (
            (200 * 500 * 1000)
            - (1000 * 500 * 1000)
            + (200 * 500 * 1000)
            + (1000 * 500 * 1000 // 100)
        )

    @pytest.mark.django_db()
    def test_portfolioHasCallOption_inTheMoneyLongCallSettled_commissionIsConsideredInTheTotalBalanceChange(
        self, single_portfolio, determined_security, call_security_1100
    ):
        Buy.objects.create_manual(
            portfolio=single_portfolio,
            security=call_security_1100,
            volume=2000,
            total_value=2000 * 200,
            inoperative_price=200,
            datetime=datetime.datetime(2023, 1, 1, 12, 0, 0, 0),
        )
        settlement = OptionSettlement.objects.create_manual(
            security=call_security_1100,
            underlying_asset=determined_security,
            strike_price=1000,
            contract_size=1000,
            underlying_asset_price=1200,
            dismissed_volume=0,
            cash_settlement_volume=0,
            physical_settlement_volume=2000,
            option_type=OptionTypeChoices.CALL,
            portfolio=single_portfolio,
            datetime=datetime.datetime(2023, 1, 2, 12, 0, 0),
            settlement_commission_amount=1000,
        )

        assert (
            SecurityChange.objects.filter(
                security=determined_security,
                portfolio=single_portfolio,
            ).aggregate(Sum('volume_change'))['volume_change__sum']
            == 1000 * 2000
        )
        assert (
            SecurityChange.objects.filter(
                security=call_security_1100,
                portfolio=single_portfolio,
            ).aggregate(Sum('volume_change'))['volume_change__sum']
            == 0
        )
        assert (
            BalanceChange.objects.filter(
                portfolio=single_portfolio, action=settlement
            ).count()
            == 1
        )
        assert BalanceChange.objects.get(
            portfolio=single_portfolio, action=settlement
        ).change_amount == -(1000 * 1000 * 2000) + (1000)

import datetime
import json
from unittest import mock

import pytest
from django.utils.timezone import make_aware

from actions.buys.models import Buy
from actions.capital_raise.models import CapitalRaise, CapitalRaiseRegistration
from actions.checkouts.models import CheckoutAndDeposit, CheckoutAndWithdrawal
from actions.denied_stock_right_usages.models import DeniedStockRightUsage
from actions.dps.models import DPS
from actions.sales.models import Sale
from actions.stock_right_dismissals.models import StockRightDismissal
from actions.stock_right_usages.models import StockRightUsage
from receivables.models import Receivable
from securities.api.v1.serializers.kardex import KardexEntrySerializer
from securities.kardex.kardex import Kardex
from securities.models import SecurityWithTradeMarket


@pytest.fixture
def kardex_actions(
    determined_security, stock_right_security_with_original_security, single_portfolio
):
    dps_ = DPS.objects.create_manual(
        portfolio=single_portfolio,
        security=determined_security,
        dividend_per_share=20,
        datetime=make_aware(datetime.datetime(2023, 1, 6, 13, 0, 0)),
        uuid='892dccda-12a5-4e8e-8b16-a7d64a9bf3db',
        share_count=15,
    )
    stock_right_dismissal_ = StockRightDismissal.objects.create_manual(
        portfolio=single_portfolio,
        stock_right_security=stock_right_security_with_original_security,
        dismissed_volume=2,
        datetime=make_aware(datetime.datetime(2023, 1, 9, 14, 0, 0)),
        total_receivable_amount=200,
        uuid='892dccda-18a5-4e8e-8b16-a3d64a9bf3db',
    )

    return [
        Buy.objects.create_manual(
            portfolio=single_portfolio,
            security=determined_security,
            volume=20,
            inoperative_price=100,
            total_value=20 * 100,
            datetime=make_aware(datetime.datetime(2023, 1, 3, 12, 0, 0)),
            uuid='892dccda-12a5-4e8e-8b16-a1d64a9bf3db',
        ),
        Sale.objects.create_manual(
            portfolio=single_portfolio,
            security=determined_security,
            datetime=make_aware(datetime.datetime(2023, 1, 4, 12, 0, 0)),
            volume=10,
            inoperative_price=90,
            total_value=10 * 90,
            uuid='892dccda-12a5-2e8e-8b16-a3d64a9bf3db',
        ),
        CapitalRaise.objects.create_manual(
            portfolio=single_portfolio,
            security=determined_security,
            datetime=make_aware(datetime.datetime(2023, 1, 5, 12, 0, 0)),
            capital_before_raise=100_000,
            market_cap_before_raise=100_000,
            outsiders_equity_amount=50_000,
            share_premium_amount=50_000,
            stock_right_security=stock_right_security_with_original_security,
            uuid='812dccda-12a5-4e8e-8b16-a3d64a9bf3db',
            owned_shares_count_before_raise=10,
        ),
        CheckoutAndDeposit.objects.create_manual(
            portfolio=single_portfolio,
            receivable=Receivable.objects.get(causal_action=dps_),
            datetime=make_aware(datetime.datetime(2023, 1, 7, 13, 0, 0)),
            uuid='4e1cea33-975a-4335-a1f4-8e50711d4269',
        ),
        CheckoutAndWithdrawal.objects.create_manual(
            portfolio=single_portfolio,
            receivable=Receivable.objects.get(causal_action=stock_right_dismissal_),
            datetime=make_aware(datetime.datetime(2023, 1, 7, 14, 0, 0)),
            redemption_nav_per_unit=100,
            uuid='492dccda-12a5-4e8e-8b16-a3d64a9bf3db',
        ),
        Buy.objects.create_manual(
            portfolio=single_portfolio,
            security=stock_right_security_with_original_security,
            volume=10,
            inoperative_price=100,
            total_value=20 * 100,
            datetime=make_aware(datetime.datetime(2023, 1, 7, 15, 0, 0)),
            uuid='892dccda-12a5-2e8e-8b16-a1d64a9bf3db',
        ),
        StockRightUsage.objects.create_manual(
            portfolio=single_portfolio,
            stock_right_security=stock_right_security_with_original_security,
            original_security=determined_security,
            used_volume=13,
            datetime=make_aware(datetime.datetime(2023, 1, 8, 14, 0, 0)),
            uuid='292dccda-12a5-4e8e-8b16-a3d64a9bf3db',
        ),
        DeniedStockRightUsage.objects.create_manual(
            portfolio=single_portfolio,
            stock_right_security=stock_right_security_with_original_security,
            original_security=determined_security,
            used_volume=2,
            datetime=make_aware(datetime.datetime(2023, 1, 8, 14, 0, 0)),
            uuid='bbab364a-cec1-48b3-93bb-af7fc276a9f1',
        ),
        CapitalRaiseRegistration.objects.create_manual(
            portfolio=single_portfolio,
            security=determined_security,
            datetime=make_aware(datetime.datetime(2023, 1, 6, 12, 0, 0)),
            uuid='812dccda-12a5-4e8e-8b16-a3d64a9bf2db',
            registered_bonus_shares_count=18,
        ),
    ]


class TestKardex:
    @mock.patch(
        'securities.price_v2.Price.get_price_of_security_for_a_date',
        new=lambda self, enigma_id, date: date.day * 20,
    )
    @pytest.mark.django_db()
    def test_simpleBuyAndSalesExists_kardexCalculated_correctDataCalculated(
        self,
        single_portfolio,
        determined_security,
        snapshot,
        stock_right_security_with_original_security,
    ):
        Buy.objects.create_manual(
            portfolio=single_portfolio,
            security=determined_security,
            volume=20,
            inoperative_price=100,
            total_value=20 * 100,
            datetime=make_aware(datetime.datetime(2023, 1, 3, 12, 0, 0)),
            uuid='892dccda-12a5-4e8e-8b16-a1d64a9bf3db',
        )
        Sale.objects.create_manual(
            portfolio=single_portfolio,
            security=determined_security,
            datetime=make_aware(datetime.datetime(2023, 1, 4, 12, 0, 0)),
            volume=10,
            inoperative_price=90,
            total_value=10 * 90,
            uuid='892dccda-12a5-2e8e-8b16-a3d64a9bf3db',
        )
        Buy.objects.create_manual(
            portfolio=single_portfolio,
            security=stock_right_security_with_original_security,
            volume=10,
            inoperative_price=100,
            total_value=20 * 100,
            datetime=make_aware(datetime.datetime(2023, 1, 7, 15, 0, 0)),
            uuid='892dccda-12a5-2e8e-8b16-a1d64a9bf3db',
        )
        sec = SecurityWithTradeMarket.objects.get(id=determined_security.id)
        kardex = Kardex(
            portfolio=single_portfolio,
            security_with_trade_market_list=[sec],
            start_date=datetime.datetime(2023, 1, 1).date(),
            end_date=datetime.datetime(2023, 3, 10).date(),
        )
        kardexes = kardex.calculate_and_get_kardexes()
        data = KardexEntrySerializer(kardexes, many=True).data
        snapshot.assert_match(json.dumps(data, separators=(',', ':')).encode('utf-8'))

    @mock.patch(
        'securities.price_v2.Price.get_price_of_security_for_a_date',
        new=lambda self, enigma_id, date: date.day * 20,
    )
    @pytest.mark.django_db()
    def test_allActionsExists_kardexCalculated_correctDataCalculated(
        self, single_portfolio, kardex_actions, determined_security, snapshot
    ):
        sec = SecurityWithTradeMarket.objects.get(id=determined_security.id)
        kardex = Kardex(
            portfolio=single_portfolio,
            security_with_trade_market_list=[sec],
            start_date=datetime.datetime(2023, 1, 1).date(),
            end_date=datetime.datetime(2023, 3, 10).date(),
        )
        kardexes = kardex.calculate_and_get_kardexes()
        data = KardexEntrySerializer(kardexes, many=True).data
        snapshot.assert_match(json.dumps(data, separators=(',', ':')).encode('utf-8'))

    @mock.patch(
        'securities.price_v2.Price.get_price_of_security_for_a_date',
        new=lambda self, enigma_id, date: date.day * 20,
    )
    @pytest.mark.django_db()
    def test_allActionsExists_kardexCalculatedForTwoSecurityType_correctDataCalculated(
        self,
        single_portfolio,
        kardex_actions,
        determined_security,
        snapshot,
        stock_right_security_with_original_security,
    ):
        sec = SecurityWithTradeMarket.objects.get(id=determined_security.id)
        stock_right_sec = SecurityWithTradeMarket.objects.get(
            id=stock_right_security_with_original_security.id
        )
        kardex = Kardex(
            portfolio=single_portfolio,
            security_with_trade_market_list=[sec, stock_right_sec],
            start_date=datetime.datetime(2023, 1, 1).date(),
            end_date=datetime.datetime(2023, 3, 10).date(),
        )
        kardexes = kardex.calculate_and_get_kardexes()
        data = KardexEntrySerializer(kardexes, many=True).data
        snapshot.assert_match(json.dumps(data, separators=(',', ':')).encode('utf-8'))

    @mock.patch(
        'securities.price_v2.Price.get_price_of_security_for_a_date',
        new=lambda self, enigma_id, date: date.day * 20,
    )
    @pytest.mark.django_db()
    def test_allActionsExists_kardexCalculatedForAllSecurityType_correctDataCalculated(
        self,
        single_portfolio,
        all_actions,
        determined_security,
        industry_one_security,
        put_security_900,
        fund_security,
        underwrite_security,
        snapshot,
    ):
        secs = [
            determined_security,
            industry_one_security,
            put_security_900,
            fund_security,
            underwrite_security,
        ]
        security_ids = [item.id for item in secs]
        secs = list(SecurityWithTradeMarket.objects.filter(id__in=security_ids))
        kardex = Kardex(
            portfolio=single_portfolio,
            security_with_trade_market_list=secs,
            start_date=datetime.datetime(2023, 1, 1).date(),
            end_date=datetime.datetime(2023, 3, 10).date(),
        )
        kardexes = kardex.calculate_and_get_kardexes()
        data = KardexEntrySerializer(kardexes, many=True).data
        snapshot.assert_match(json.dumps(data, separators=(',', ':')).encode('utf-8'))

    @mock.patch(
        'securities.price_v2.Price.get_price_of_security_for_a_date',
        new=lambda self, enigma_id, date: date.day * 20,
    )
    @pytest.mark.django_db()
    def test_optionActionsExists_kardexCalculatedForOptions_correctDataCalculated(
        self,
        single_portfolio,
        put_security_900,
        call_security_1100,
        snapshot,
    ):
        Buy.objects.create_manual(
            portfolio=single_portfolio,
            security=put_security_900,
            volume=20,
            inoperative_price=100,
            total_value=20 * 100,
            datetime=make_aware(datetime.datetime(2023, 1, 3, 12, 0, 0)),
            uuid='892dccda-12a5-4e8e-8b16-a1d64a9bf3db',
        )
        Sale.objects.create_manual(
            portfolio=single_portfolio,
            security=call_security_1100,
            datetime=make_aware(datetime.datetime(2023, 1, 4, 12, 0, 0)),
            volume=10,
            inoperative_price=90,
            total_value=10 * 90,
            uuid='892dccda-12a5-2e8e-8b16-a3d64a9bf3db',
        )

        secs = list(
            SecurityWithTradeMarket.objects.filter(
                id__in=[put_security_900.id, call_security_1100.id]
            )
        )
        kardex = Kardex(
            portfolio=single_portfolio,
            security_with_trade_market_list=secs,
            start_date=datetime.datetime(2023, 1, 1).date(),
            end_date=datetime.datetime(2023, 3, 10).date(),
        )
        kardexes = kardex.calculate_and_get_kardexes()
        data = KardexEntrySerializer(kardexes, many=True).data
        snapshot.assert_match(json.dumps(data, separators=(',', ':')).encode('utf-8'))

    @mock.patch(
        'securities.price_v2.Price.get_price_of_security_for_a_date',
        new=lambda self, enigma_id, date: date.day * 20,
    )
    @pytest.mark.django_db()
    def test_multipleDPSExists_kardexCalculated_startInPeriodAndDPSCalculatedCorrectly(
        self,
        single_portfolio,
        determined_security,
        snapshot,
    ):
        Buy.objects.create_manual(
            portfolio=single_portfolio,
            security=determined_security,
            volume=20,
            inoperative_price=100,
            total_value=20 * 100,
            datetime=make_aware(datetime.datetime(2023, 1, 1, 12, 0, 0)),
            uuid='892dccda-12a5-4e8e-8b16-a1d64a9bf3db',
        )
        checked_out_dps = DPS.objects.create_manual(
            portfolio=single_portfolio,
            security=determined_security,
            datetime=make_aware(datetime.datetime(2023, 1, 2, 12, 0, 0)),
            dividend_per_share=100,
            share_count=20,
        )
        received_dps = Receivable.objects.get(
            causal_action=checked_out_dps,
        )
        DPS.objects.create_manual(
            portfolio=single_portfolio,
            security=determined_security,
            datetime=make_aware(datetime.datetime(2023, 1, 3, 13, 0, 0)),
            dividend_per_share=200,
            share_count=20,
        )
        CheckoutAndDeposit.objects.create_manual(
            portfolio=single_portfolio,
            receivable=received_dps,
            datetime=make_aware(datetime.datetime(2023, 1, 4, 13, 0, 0)),
        )

        checked_out_dps2 = DPS.objects.create_manual(
            portfolio=single_portfolio,
            security=determined_security,
            datetime=make_aware(datetime.datetime(2023, 1, 10, 13, 0, 0)),
            dividend_per_share=200,
            share_count=20,
        )
        received_dps2 = Receivable.objects.get(causal_action=checked_out_dps2)
        DPS.objects.create_manual(
            portfolio=single_portfolio,
            security=determined_security,
            datetime=make_aware(datetime.datetime(2023, 1, 11, 14, 0, 0)),
            dividend_per_share=200,
            share_count=20,
        )
        CheckoutAndWithdrawal.objects.create_manual(
            portfolio=single_portfolio,
            receivable=received_dps2,
            datetime=make_aware(datetime.datetime(2023, 1, 12, 13, 0, 0)),
            redemption_nav_per_unit=1,
        )
        sec = SecurityWithTradeMarket.objects.get(id=determined_security.id)
        kardex = Kardex(
            portfolio=single_portfolio,
            security_with_trade_market_list=[sec],
            start_date=datetime.datetime(2023, 1, 5).date(),
            end_date=datetime.datetime(2023, 3, 14).date(),
        )
        kardexes = kardex.calculate_and_get_kardexes()
        data = KardexEntrySerializer(kardexes, many=True).data
        result = json.dumps(data, separators=(',', ':')).encode('utf-8')
        snapshot.assert_match(result)

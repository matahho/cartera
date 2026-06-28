import datetime
import json
from unittest import mock

import pytest
from django.utils.timezone import make_aware

from actions.buys.models import Buy
from actions.sales.models import Sale
from securities.api.v1.serializers.ptd_trades import PTDTradeEntrySerializer
from securities.reports.ptd_trades.ptd_trades import (
    PTDTrades,
    AggregatePTDTradesChoices,
)
from securities.repository import SecurityRepository


class TestPTDTrades:
    @mock.patch(
        'securities.price_v2.Price.get_price_of_security_for_a_date',
        new=lambda self, enigma_id, date: date.day * 20,
    )
    @pytest.mark.django_db()
    def test_simpleBuyAndSalesExists_ptdTradesCalculated_correctDataCalculated(
        self,
        single_portfolio,
        determined_security_with_market,
        snapshot,
    ):
        Buy.objects.create_manual(
            portfolio=single_portfolio,
            security=determined_security_with_market,
            volume=20,
            inoperative_price=100,
            total_value=20 * 100,
            datetime=make_aware(datetime.datetime(2023, 1, 3, 12, 0, 0)),
            uuid='892dccda-12a5-4e8e-8b16-a1d64a9bf3db',
        )
        Sale.objects.create_manual(
            portfolio=single_portfolio,
            security=determined_security_with_market,
            datetime=make_aware(datetime.datetime(2023, 1, 4, 12, 0, 0)),
            volume=10,
            inoperative_price=90,
            total_value=10 * 90,
            uuid='892dccda-12a5-2e8e-8b16-a3d64a9bf3db',
        )
        Buy.objects.create_manual(
            portfolio=single_portfolio,
            security=determined_security_with_market,
            volume=10,
            inoperative_price=100,
            total_value=20 * 100,
            datetime=make_aware(datetime.datetime(2023, 1, 7, 15, 0, 0)),
            uuid='892dccda-12a5-2e8e-8b16-a1d64a9bf3db',
        )
        sec = SecurityRepository().get_by_id(determined_security_with_market.id)
        ptd_trades = PTDTrades(
            portfolio=single_portfolio,
            security_with_trade_market_list=[sec],
            start_date=datetime.datetime(2023, 1, 1).date(),
            end_date=datetime.datetime(2023, 3, 10).date(),
        ).get_report()
        data = PTDTradeEntrySerializer(ptd_trades, many=True).data
        snapshot.assert_match(json.dumps(data, separators=(',', ':')).encode('utf-8'))

    @mock.patch(
        'securities.price_v2.Price.get_price_of_security_for_a_date',
        new=lambda self, enigma_id, date: date.day * 20,
    )
    @pytest.mark.django_db()
    def test_multipleBuyAndSalesExists_aggregatePTDTradesByOrder_correctDataCalculated(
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
            datetime=make_aware(datetime.datetime(2023, 1, 3, 12, 0, 0)),
            uuid='892dccda-12a5-4e8e-8b16-a1d64a9bf3db',
            brokers_commission_amount=1,
            bourse_retail_trades_commission_amount=1,
            central_depository_commission_amount=1,
            IT_management_commission_amount=1,
            bourse_supervision_commission_amount=1,
            rayan_commission_amount=1,
            tax_commission_amount=1,
        )
        Sale.objects.create_manual(
            portfolio=single_portfolio,
            security=determined_security,
            datetime=make_aware(datetime.datetime(2023, 1, 4, 12, 0, 0)),
            volume=10,
            inoperative_price=90,
            total_value=10 * 90,
            uuid='892dccda-12a5-2e8e-8b16-a3d64a9bf3db',
            brokers_commission_amount=2,
            bourse_retail_trades_commission_amount=2,
            central_depository_commission_amount=2,
            IT_management_commission_amount=2,
            bourse_supervision_commission_amount=2,
            rayan_commission_amount=2,
            tax_commission_amount=2,
        )
        Buy.objects.create_manual(
            portfolio=single_portfolio,
            security=determined_security,
            volume=10,
            inoperative_price=100,
            total_value=20 * 100,
            datetime=make_aware(datetime.datetime(2023, 1, 3, 12, 0, 0)),
            uuid='892dccda-12a5-2e8e-8b16-a2d64a9bf3db',
            brokers_commission_amount=3,
            bourse_retail_trades_commission_amount=3,
            central_depository_commission_amount=3,
            IT_management_commission_amount=3,
            bourse_supervision_commission_amount=3,
            rayan_commission_amount=3,
            tax_commission_amount=3,
        )
        Sale.objects.create_manual(
            portfolio=single_portfolio,
            security=determined_security,
            datetime=make_aware(datetime.datetime(2023, 1, 5, 12, 0, 0)),
            volume=10,
            inoperative_price=90,
            total_value=10 * 90,
            uuid='892dccda-12a5-2e8e-8b16-a3d61a9bf3db',
            brokers_commission_amount=5,
            bourse_retail_trades_commission_amount=5,
            central_depository_commission_amount=5,
            IT_management_commission_amount=5,
            bourse_supervision_commission_amount=5,
            rayan_commission_amount=5,
            tax_commission_amount=5,
        )
        sec = SecurityRepository().get_by_id(determined_security.id)
        ptd_trades = PTDTrades(
            portfolio=single_portfolio,
            security_with_trade_market_list=[sec],
            start_date=datetime.datetime(2023, 1, 1).date(),
            end_date=datetime.datetime(2023, 3, 10).date(),
            aggregate_by=AggregatePTDTradesChoices.ORDER,
        ).get_report()
        data = PTDTradeEntrySerializer(ptd_trades, many=True).data
        snapshot.assert_match(json.dumps(data, separators=(',', ':')).encode('utf-8'))

    @mock.patch(
        'securities.price_v2.Price.get_price_of_security_for_a_date',
        new=lambda self, enigma_id, date: date.day * 20,
    )
    @pytest.mark.django_db()
    def test_multipleBuyAndSalesExists_aggregatePTDTradesByAsset_correctDataCalculated(
        self,
        single_portfolio,
        securities,
        snapshot,
    ):
        for sec in securities:
            Buy.objects.create_manual(
                portfolio=single_portfolio,
                security=sec,
                volume=20,
                inoperative_price=100,
                total_value=20 * 100,
                datetime=make_aware(datetime.datetime(2023, 1, 3, 12, 0, 0)),
                brokers_commission_amount=1,
                bourse_retail_trades_commission_amount=1,
                central_depository_commission_amount=1,
                IT_management_commission_amount=1,
                bourse_supervision_commission_amount=1,
                rayan_commission_amount=1,
                tax_commission_amount=1,
            )
            Sale.objects.create_manual(
                portfolio=single_portfolio,
                security=sec,
                datetime=make_aware(datetime.datetime(2023, 1, 4, 12, 0, 0)),
                volume=10,
                inoperative_price=90,
                total_value=10 * 90,
                brokers_commission_amount=2,
                bourse_retail_trades_commission_amount=2,
                central_depository_commission_amount=2,
                IT_management_commission_amount=2,
                bourse_supervision_commission_amount=2,
                rayan_commission_amount=2,
                tax_commission_amount=2,
            )
            Buy.objects.create_manual(
                portfolio=single_portfolio,
                security=sec,
                volume=10,
                inoperative_price=100,
                total_value=20 * 100,
                datetime=make_aware(datetime.datetime(2023, 1, 3, 12, 0, 0)),
                brokers_commission_amount=3,
                bourse_retail_trades_commission_amount=3,
                central_depository_commission_amount=3,
                IT_management_commission_amount=3,
                bourse_supervision_commission_amount=3,
                rayan_commission_amount=3,
                tax_commission_amount=3,
            )
            Sale.objects.create_manual(
                portfolio=single_portfolio,
                security=sec,
                datetime=make_aware(datetime.datetime(2023, 1, 5, 12, 0, 0)),
                volume=10,
                inoperative_price=90,
                total_value=10 * 90,
                brokers_commission_amount=5,
                bourse_retail_trades_commission_amount=5,
                central_depository_commission_amount=5,
                IT_management_commission_amount=5,
                bourse_supervision_commission_amount=5,
                rayan_commission_amount=5,
                tax_commission_amount=5,
            )
        secs = SecurityRepository().get_many_by_id([sec.id for sec in securities])
        ptd_trades = PTDTrades(
            portfolio=single_portfolio,
            security_with_trade_market_list=secs,
            start_date=datetime.datetime(2023, 1, 1).date(),
            end_date=datetime.datetime(2023, 3, 10).date(),
            aggregate_by=AggregatePTDTradesChoices.SECURITY,
        ).get_report()
        data = PTDTradeEntrySerializer(ptd_trades, many=True).data
        snapshot.assert_match(json.dumps(data, separators=(',', ':')).encode('utf-8'))

    @mock.patch(
        'securities.price_v2.Price.get_price_of_security_for_a_date',
        new=lambda self, enigma_id, date: date.day * 20,
    )
    @pytest.mark.django_db()
    def test_multipleBrokerTradesExists_aggregatePTDTradesByBroker_correctDataCalculated(
        self,
        single_portfolio,
        determined_security,
        brokers,
    ):
        Buy.objects.create_manual(
            portfolio=single_portfolio,
            security=determined_security,
            broker=brokers[0],
            volume=20,
            inoperative_price=100,
            total_value=20 * 100,
            datetime=make_aware(datetime.datetime(2023, 1, 3, 12, 0, 0)),
            brokers_commission_amount=1,
            cashback_amount=10,
        )
        Buy.objects.create_manual(
            portfolio=single_portfolio,
            security=determined_security,
            broker=brokers[0],
            volume=10,
            inoperative_price=100,
            total_value=10 * 100,
            datetime=make_aware(datetime.datetime(2023, 1, 4, 12, 0, 0)),
            brokers_commission_amount=2,
            cashback_amount=20,
        )
        Buy.objects.create_manual(
            portfolio=single_portfolio,
            security=determined_security,
            broker=brokers[1],
            volume=5,
            inoperative_price=100,
            total_value=5 * 100,
            datetime=make_aware(datetime.datetime(2023, 1, 3, 12, 0, 0)),
            brokers_commission_amount=3,
            cashback_amount=30,
        )
        sec = SecurityRepository().get_by_id(determined_security.id)
        ptd_trades = PTDTrades(
            portfolio=single_portfolio,
            security_with_trade_market_list=[sec],
            start_date=datetime.datetime(2023, 1, 1).date(),
            end_date=datetime.datetime(2023, 3, 10).date(),
            aggregate_by=AggregatePTDTradesChoices.BROKER,
        ).get_report()
        data = PTDTradeEntrySerializer(ptd_trades, many=True).data
        broker_trade_map = {trade['broker_name']: trade for trade in data}

        assert len(data) == 2
        assert broker_trade_map[brokers[0].name]['volume'] == 30
        assert broker_trade_map[brokers[0].name]['net_value'] == 3000
        assert broker_trade_map[brokers[0].name]['broker_fee'] == 3
        assert broker_trade_map[brokers[0].name]['cashback_amount'] == 30
        assert broker_trade_map[brokers[1].name]['volume'] == 5
        assert broker_trade_map[brokers[1].name]['net_value'] == 500
        assert broker_trade_map[brokers[1].name]['broker_fee'] == 3
        assert broker_trade_map[brokers[1].name]['cashback_amount'] == 30

    @mock.patch(
        'securities.price_v2.Price.get_price_of_security_for_a_date',
        new=lambda self, enigma_id, date: date.day * 20,
    )
    @pytest.mark.django_db()
    def test_buyAndSaleWithCashbackExists_aggregatePTDTradesByAsset_cashbackCalculated(
        self,
        single_portfolio,
        determined_security,
    ):
        Buy.objects.create_manual(
            portfolio=single_portfolio,
            security=determined_security,
            volume=20,
            inoperative_price=100,
            total_value=20 * 100,
            datetime=make_aware(datetime.datetime(2023, 1, 3, 12, 0, 0)),
            cashback_amount=10,
        )
        Buy.objects.create_manual(
            portfolio=single_portfolio,
            security=determined_security,
            volume=10,
            inoperative_price=100,
            total_value=10 * 100,
            datetime=make_aware(datetime.datetime(2023, 1, 4, 12, 0, 0)),
            cashback_amount=20,
        )
        Sale.objects.create_manual(
            portfolio=single_portfolio,
            security=determined_security,
            datetime=make_aware(datetime.datetime(2023, 1, 5, 12, 0, 0)),
            volume=10,
            inoperative_price=90,
            total_value=10 * 90,
            cashback_amount=30,
        )
        sec = SecurityRepository().get_by_id(determined_security.id)
        ptd_trades = PTDTrades(
            portfolio=single_portfolio,
            security_with_trade_market_list=[sec],
            start_date=datetime.datetime(2023, 1, 1).date(),
            end_date=datetime.datetime(2023, 3, 10).date(),
            aggregate_by=AggregatePTDTradesChoices.SECURITY,
        ).get_report()
        data = PTDTradeEntrySerializer(ptd_trades, many=True).data
        trade_map = {trade['action_type']: trade for trade in data}

        assert trade_map['buy']['cashback_amount'] == 30
        assert trade_map['sale']['cashback_amount'] == 30

    @mock.patch(
        'securities.price_v2.Price.get_price_of_security_for_a_date',
        new=lambda self, enigma_id, date: date.day * 20,
    )
    @pytest.mark.django_db()
    def test_multipleBuyAndSalesExists_aggregatePTDTradesByDay_correctDataCalculated(
        self,
        single_portfolio,
        securities,
        snapshot,
    ):
        for sec in securities:
            Buy.objects.create_manual(
                portfolio=single_portfolio,
                security=sec,
                volume=20,
                inoperative_price=100,
                total_value=20 * 100,
                datetime=make_aware(datetime.datetime(2023, 1, 3, 12, 0, 0)),
                brokers_commission_amount=1,
                bourse_retail_trades_commission_amount=1,
                central_depository_commission_amount=1,
                IT_management_commission_amount=1,
                bourse_supervision_commission_amount=1,
                rayan_commission_amount=1,
                tax_commission_amount=1,
            )
            Sale.objects.create_manual(
                portfolio=single_portfolio,
                security=sec,
                datetime=make_aware(datetime.datetime(2023, 1, 4, 12, 0, 0)),
                volume=10,
                inoperative_price=90,
                total_value=10 * 90,
                brokers_commission_amount=2,
                bourse_retail_trades_commission_amount=2,
                central_depository_commission_amount=2,
                IT_management_commission_amount=2,
                bourse_supervision_commission_amount=2,
                rayan_commission_amount=2,
                tax_commission_amount=2,
            )
            Buy.objects.create_manual(
                portfolio=single_portfolio,
                security=sec,
                volume=10,
                inoperative_price=100,
                total_value=20 * 100,
                datetime=make_aware(datetime.datetime(2023, 1, 3, 12, 0, 0)),
                brokers_commission_amount=3,
                bourse_retail_trades_commission_amount=3,
                central_depository_commission_amount=3,
                IT_management_commission_amount=3,
                bourse_supervision_commission_amount=3,
                rayan_commission_amount=3,
                tax_commission_amount=3,
            )
            Sale.objects.create_manual(
                portfolio=single_portfolio,
                security=sec,
                datetime=make_aware(datetime.datetime(2023, 1, 5, 12, 0, 0)),
                volume=10,
                inoperative_price=90,
                total_value=10 * 90,
                brokers_commission_amount=5,
                bourse_retail_trades_commission_amount=5,
                central_depository_commission_amount=5,
                IT_management_commission_amount=5,
                bourse_supervision_commission_amount=5,
                rayan_commission_amount=5,
                tax_commission_amount=5,
            )
        secs = SecurityRepository().get_many_by_id([sec.id for sec in securities])
        ptd_trades = PTDTrades(
            portfolio=single_portfolio,
            security_with_trade_market_list=secs,
            start_date=datetime.datetime(2023, 1, 1).date(),
            end_date=datetime.datetime(2023, 3, 10).date(),
            aggregate_by=AggregatePTDTradesChoices.DAY,
        ).get_report()
        data = PTDTradeEntrySerializer(ptd_trades, many=True).data
        snapshot.assert_match(json.dumps(data, separators=(',', ':')).encode('utf-8'))

    @mock.patch(
        'securities.price_v2.Price.get_price_of_security_for_a_date',
        new=lambda self, enigma_id, date: date.day * 20,
    )
    @pytest.mark.django_db()
    def test_outOfDateRangeTradesExists_calculatePTDTradesByDatetimeFilters_correctDataCalculated(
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
            brokers_commission_amount=1,
            bourse_retail_trades_commission_amount=1,
            central_depository_commission_amount=1,
            IT_management_commission_amount=1,
            bourse_supervision_commission_amount=1,
            rayan_commission_amount=1,
            tax_commission_amount=1,
        )
        Sale.objects.create_manual(
            portfolio=single_portfolio,
            security=determined_security,
            datetime=make_aware(datetime.datetime(2023, 1, 10, 12, 0, 0)),
            volume=10,
            inoperative_price=90,
            total_value=10 * 90,
            uuid='892dccda-12a5-2e8e-8b16-a3d64a9bf3db',
            brokers_commission_amount=2,
            bourse_retail_trades_commission_amount=2,
            central_depository_commission_amount=2,
            IT_management_commission_amount=2,
            bourse_supervision_commission_amount=2,
            rayan_commission_amount=2,
            tax_commission_amount=2,
        )
        Buy.objects.create_manual(
            portfolio=single_portfolio,
            security=determined_security,
            volume=10,
            inoperative_price=100,
            total_value=20 * 100,
            datetime=make_aware(datetime.datetime(2023, 1, 3, 12, 0, 0)),
            uuid='892dccda-12a5-2e8e-8b16-a2d64a9bf3db',
            brokers_commission_amount=3,
            bourse_retail_trades_commission_amount=3,
            central_depository_commission_amount=3,
            IT_management_commission_amount=3,
            bourse_supervision_commission_amount=3,
            rayan_commission_amount=3,
            tax_commission_amount=3,
        )
        Sale.objects.create_manual(
            portfolio=single_portfolio,
            security=determined_security,
            datetime=make_aware(datetime.datetime(2023, 1, 20, 12, 0, 0)),
            volume=10,
            inoperative_price=90,
            total_value=10 * 90,
            uuid='892dccda-12a5-2e8e-8b16-a3d61a9bf3db',
            brokers_commission_amount=5,
            bourse_retail_trades_commission_amount=5,
            central_depository_commission_amount=5,
            IT_management_commission_amount=5,
            bourse_supervision_commission_amount=5,
            rayan_commission_amount=5,
            tax_commission_amount=5,
        )
        ptd_trades = PTDTrades(
            portfolio=single_portfolio,
            security_with_trade_market_list=[determined_security],
            start_date=datetime.datetime(2023, 1, 3).date(),
            end_date=datetime.datetime(2023, 1, 9).date(),
            aggregate_by=AggregatePTDTradesChoices.DAY,
        ).get_report()
        data = PTDTradeEntrySerializer(ptd_trades, many=True).data
        snapshot.assert_match(json.dumps(data, separators=(',', ':')).encode('utf-8'))

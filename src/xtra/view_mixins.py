import datetime
from rest_framework.response import Response
from dataclasses import fields
from xtra.coin_and_usd_return_service import (
    CoinAndUSDReturnService,
    CoinAndUSDReturnData,
)
from xtra.market_indices_return_service import (
    MarketIndicesReturnService,
    AllMarketIndicesReturnData,
)


# WARNING: This mixin mutates serializer.data after serialization.
# It is kept only for backward compatibility / quick delivery.
# Long-term plan: move all enrichment into context + serializer (EI-3584)
class MarketIndexChartAPIMixin:
    def _get_baseline_date(self):
        raise NotImplementedError

    def _update_coin_usd_and_market_indices_in_serialized_data_instance(
        self,
        instance,
        market_indices_returns_of_a_period: AllMarketIndicesReturnData,
        market_indices_returns: AllMarketIndicesReturnData,
        coin_and_usd_returns_of_a_period: CoinAndUSDReturnData,
        coin_and_usd_returns: CoinAndUSDReturnData,
    ):
        market_indices_returns_field_names = [
            f.name for f in fields(AllMarketIndicesReturnData) if f.name != 'date'
        ]
        for field_name in market_indices_returns_field_names:
            instance[f'market_{field_name}'] = getattr(
                market_indices_returns, field_name
            )
            instance[f'market_{field_name}_of_period'] = getattr(
                market_indices_returns_of_a_period, field_name
            )

        # for the sake of compatibility with former data schema
        instance['market_index_return'] = getattr(
            market_indices_returns, 'overall_index_return'
        )
        instance['market_index_return_of_period'] = getattr(
            market_indices_returns_of_a_period, 'overall_index_return'
        )

        coin_and_usd_returns_field_names = [
            f.name for f in fields(CoinAndUSDReturnData) if f.name != 'date'
        ]
        for field_name in coin_and_usd_returns_field_names:
            instance[field_name] = getattr(coin_and_usd_returns, field_name)
            instance[f'{field_name}_of_period'] = getattr(
                coin_and_usd_returns_of_a_period, field_name
            )

    def list(self, request, *args, **kwargs):
        queryset = self.filter_queryset(self.get_queryset())
        unfiltered_queryset = self.get_queryset()
        first_performance = unfiltered_queryset.first()
        baseline_date = self._get_baseline_date()
        self.qs_list = list(queryset)
        serializer = self.get_serializer(self.qs_list, many=True)
        serialized_data = serializer.data
        if serialized_data:
            first_performance_date = first_performance.date - datetime.timedelta(days=1)
            end_date = self.qs_list[-1].date

            market_indices_returns_of_a_period_dict = (
                MarketIndicesReturnService().get_return_of_a_period(
                    initial_date=baseline_date,
                    slice_start_date=baseline_date,
                    slice_end_date=end_date,
                )
            )
            market_indices_returns_dict = (
                MarketIndicesReturnService().get_return_of_a_period(
                    initial_date=first_performance_date,
                    slice_start_date=baseline_date,
                    slice_end_date=end_date,
                )
            )
            coin_and_usd_returns_of_a_period_dict = (
                CoinAndUSDReturnService().get_return_of_a_period(
                    initial_date=baseline_date,
                    slice_start_date=baseline_date,
                    slice_end_date=end_date,
                )
            )
            coin_and_usd_returns_dict = (
                CoinAndUSDReturnService().get_return_of_a_period(
                    initial_date=first_performance_date,
                    slice_start_date=baseline_date,
                    slice_end_date=end_date,
                )
            )

            for item in serialized_data:
                item_date = datetime.date.fromisoformat(item['date'])
                self._update_coin_usd_and_market_indices_in_serialized_data_instance(
                    instance=item,
                    market_indices_returns=market_indices_returns_dict.get(
                        item_date, AllMarketIndicesReturnData(date=item_date)
                    ),
                    market_indices_returns_of_a_period=market_indices_returns_of_a_period_dict.get(
                        item_date, AllMarketIndicesReturnData(date=item_date)
                    ),
                    coin_and_usd_returns=coin_and_usd_returns_dict.get(
                        item_date, CoinAndUSDReturnData(date=item_date)
                    ),
                    coin_and_usd_returns_of_a_period=coin_and_usd_returns_of_a_period_dict.get(
                        item_date, CoinAndUSDReturnData(date=item_date)
                    ),
                )
        return Response(serialized_data)

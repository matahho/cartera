from rest_framework.response import Response

from xtra.market_data import (
    get_sliced_market_index_return_of_a_period,
)


class MarketIndexChartAPIMixin:
    def get_absolute_start_date(self):
        raise NotImplementedError

    def list(self, request, *args, **kwargs):
        first_performance = self.get_queryset().first()
        queryset = self.filter_queryset(self.get_queryset())

        page = self.paginate_queryset(queryset)
        if page is not None:
            serializer = self.get_serializer(page, many=True)
            return self.get_paginated_response(serializer.data)

        self.qs_list = list(queryset)
        if not self.qs_list:
            return Response({})
        serializer = self.get_serializer(self.qs_list, many=True)
        data = serializer.data
        start_date = self.qs_list[0].date
        end_date = self.qs_list[-1].date
        md_return_of_period = get_sliced_market_index_return_of_a_period(
            start_date, start_date, end_date
        )
        for i in range(len(md_return_of_period)):
            try:
                data[i]['market_index_return_of_period'] = md_return_of_period[i][
                    'return'
                ]
            except IndexError:
                break
        md_return_sliced = get_sliced_market_index_return_of_a_period(
            first_performance.date, start_date, end_date
        )
        for i in range(len(md_return_sliced)):
            try:
                data[i]['market_index_return'] = md_return_sliced[i]['return']
            except IndexError:
                break
        data[-1]['market_index_return'] = None
        return Response(data)

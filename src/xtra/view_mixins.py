from rest_framework.response import Response

from xtra.market_data import get_market_index_return_for_a_period


class MarketIndexChartAPIMixin:
    def list(self, request, *args, **kwargs):
        queryset = self.filter_queryset(self.get_queryset())

        page = self.paginate_queryset(queryset)
        if page is not None:
            serializer = self.get_serializer(page, many=True)
            return self.get_paginated_response(serializer.data)

        serializer = self.get_serializer(queryset, many=True)
        data = serializer.data
        start_date = queryset.first().date
        end_date = queryset.last().date
        md_return_of_period = get_market_index_return_for_a_period(start_date, end_date)
        for i in range(len(md_return_of_period)):
            try:
                data[i]['market_index_return_of_period'] = md_return_of_period[i][
                    'return'
                ]
            except IndexError:
                break

        md_return_sliced = get_market_index_return_for_a_period(start_date, end_date)
        for i in range(len(md_return_sliced)):
            try:
                data[i]['market_index_return'] = md_return_sliced[i]['return']
            except IndexError:
                break
        return Response(data)

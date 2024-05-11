import pytest
import datetime
from xtra.tasks.update_market_indices import update_market_indices_task
from xtra.market_data import get_market_indices_from_cache, MarketData
import random
from unittest import mock
from core.redis import redis_db


def mocked_fetch_market_indices_from_core():
    start_date = datetime.date(2020, 1, 1)
    end_date = datetime.date(2023, 1, 31)
    data = []
    while start_date <= end_date:
        overall_index = random.randint(1000000, 1300000)
        data.append(
            {
                'report_date': start_date.strftime('%Y-%m-%d'),
                'overall_index': overall_index,
            }
        )

        start_date += datetime.timedelta(days=1)

    return data


class TestUpdateMarketIndicesTask:
    @mock.patch(
        'xtra.tasks.update_market_indices.fetch_market_indices_from_core',
        mocked_fetch_market_indices_from_core,
    )
    @pytest.mark.django_db()
    def test_coreReturnMarketIndices_taskRunOnce_marketIndicesListSaved(self):
        redis_db.delete('market_indices')
        update_market_indices_task()
        assert redis_db.llen('market_indices') > 0

    @mock.patch(
        'xtra.tasks.update_market_indices.fetch_market_indices_from_core',
        mocked_fetch_market_indices_from_core,
    )
    @pytest.mark.django_db()
    def test_coreReturnMarketIndices_taskRunOnce_marketIndicesObjectsReturnedCorrectly(
        self,
    ):
        update_market_indices_task()
        market_indices = get_market_indices_from_cache()
        assert isinstance(market_indices[0], MarketData)
        assert len(market_indices) > 0

    @mock.patch(
        'xtra.tasks.update_market_indices.fetch_market_indices_from_core',
        mocked_fetch_market_indices_from_core,
    )
    @pytest.mark.django_db()
    def test_coreReturnMarketIndices_taskRunOnce_marketIndicesAreSorted(
        self,
    ):
        update_market_indices_task()
        market_indices = get_market_indices_from_cache()

        assert market_indices == sorted(market_indices, key=lambda x: x.date)

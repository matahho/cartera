import datetime
from unittest import mock

import pytest
from django.conf import settings
from django.utils import timezone

from core.redis import price_redis_db
from securities.price_v2 import Price


@pytest.fixture(autouse=True)
def reset_price_singleton_state():
    Price.invalidate_instance()
    yield
    Price.invalidate_instance()


class TestSecurityPrice:
    @mock.patch('securities.price_v2.Price.get_price_of_security_for_a_date')
    @pytest.mark.django_db()
    def test_coreReturnErrorForSecurityOfAPrice_getPriceMethodCalled_noExceptionRaised(
        self, mocked_price, determined_security
    ):
        price = Price()
        mocked_price.return_value = None
        security_price = price.get_price_of_security_for_a_date(
            determined_security.enigma_id, datetime.date(2023, 1, 1)
        )
        assert security_price is None

    @mock.patch('securities.price_v2.Price.get_price_of_security_for_a_date')
    @pytest.mark.django_db()
    def test_coreReturnSecurityWithNoClosePrice_getPriceMethodCalled_noExceptionRaised(
        self, mocked_price, determined_security
    ):
        price = Price()
        mocked_price.return_value = None
        security_price = price.get_price_of_security_for_a_date(
            determined_security.enigma_id, datetime.date(2023, 1, 1)
        )
        assert security_price is None

    @pytest.mark.django_db()
    def test_seurityHasNoPriceData_getPriceMethodCalled_nonReturned(
        self, determined_security
    ):
        security_id = 'a_random_enigma_id'
        price = Price()
        price_redis_db.hset(
            datetime.date(2023, 1, 2).strftime(settings.DATE_STR_FORMAT),
            security_id,
            200,
        )
        security_price = price.get_price_of_security_for_a_date(
            security_id, datetime.date(2023, 1, 1)
        )
        assert security_price is None

    @mock.patch('django.utils.timezone.now')
    @pytest.mark.django_db()
    def test_securityHasNoPriceForYesterday_getClosePriceOfYesterdayCalled_closestPriceReturned(
        self, mocked_timezone, determined_security
    ):
        mocked_timezone.return_value = datetime.datetime(2023, 10, 10, 12, 0, 0)
        yesterday = (timezone.now() - datetime.timedelta(days=1)).date()
        price = Price()
        the_day_before_yesterday = (timezone.now() - datetime.timedelta(days=2)).date()

        price_redis_db.hdel(
            yesterday.strftime(settings.DATE_STR_FORMAT),
            determined_security.enigma_id,
        )
        price_redis_db.hset(
            the_day_before_yesterday.strftime(settings.DATE_STR_FORMAT),
            determined_security.enigma_id,
            169,
        )
        assert (
            price.get_price_of_security_for_a_date(
                determined_security.enigma_id, yesterday
            )
            is None
        )

    @pytest.mark.django_db()
    def test_pricesPrefetchedForRequestedWindow_getPriceCalled_prefetchedValuesReturned(
        self,
    ):
        security_id = 'prefetched_security'
        second_security_id = 'second_prefetched_security'
        start_date = datetime.date(2023, 1, 1)
        next_date = datetime.date(2023, 1, 2)
        price_redis_db.hset(
            start_date.strftime(settings.DATE_STR_FORMAT), security_id, 100
        )
        price_redis_db.hset(
            next_date.strftime(settings.DATE_STR_FORMAT), security_id, 200
        )
        price_redis_db.hset(
            next_date.strftime(settings.DATE_STR_FORMAT), second_security_id, 300
        )

        price = Price()
        price.prewarm_close_price_cache(
            start_date, next_date, [security_id, second_security_id]
        )

        assert price.get_price_of_security_for_a_date(security_id, start_date) == 100
        assert price.get_price_of_security_for_a_date(security_id, next_date) == 200
        assert (
            price.get_price_of_security_for_a_date(second_security_id, next_date) == 300
        )

    @pytest.mark.django_db()
    def test_missingPricePrefetched_getPriceCalled_noneReturned(
        self,
    ):
        security_id = 'missing_prefetched_security'
        start_date = datetime.date(2023, 2, 1)
        price = Price()
        price.prewarm_close_price_cache(start_date, start_date, [security_id])

        assert price.get_price_of_security_for_a_date(security_id, start_date) is None
        assert price.get_price_of_security_for_a_date(security_id, start_date) is None

    @pytest.mark.django_db()
    def test_priceChangesAfterPrewarm_getPriceCalled_prefetchedValueReturned(self):
        security_id = 'prefetched_security_with_newer_redis_value'
        target_date = datetime.date(2023, 3, 1)
        price_redis_db.hset(
            target_date.strftime(settings.DATE_STR_FORMAT), security_id, 456
        )

        price = Price()
        price.prewarm_close_price_cache(target_date, target_date, [security_id])
        price_redis_db.hset(
            target_date.strftime(settings.DATE_STR_FORMAT), security_id, 789
        )

        assert price.get_price_of_security_for_a_date(security_id, target_date) == 456

    @pytest.mark.django_db()
    def test_prefetchedPriceClearedAndRedisValueChanges_getPriceCalled_currentValueReturned(
        self,
    ):
        security_id = 'cleared_prefetched_security'
        target_date = datetime.date(2023, 4, 1)
        price_redis_db.hset(
            target_date.strftime(settings.DATE_STR_FORMAT), security_id, 456
        )

        price = Price()
        price.prewarm_close_price_cache(target_date, target_date, [security_id])
        price.clear_prefetched_close_price_cache()
        price_redis_db.hset(
            target_date.strftime(settings.DATE_STR_FORMAT), security_id, 789
        )

        assert price.get_price_of_security_for_a_date(security_id, target_date) == 789

    @mock.patch('django.utils.timezone.now')
    @pytest.mark.django_db()
    def test_todayPricePrefetchedWithDifferentValue_getPriceCalled_currentTodayValueReturned(
        self, mocked_timezone
    ):
        mocked_timezone.return_value = datetime.datetime(2023, 5, 1, 12, 0, 0)
        security_id = 'today_prefetched_security'
        today = timezone.now().date()
        yesterday = today - datetime.timedelta(days=1)
        price_redis_db.hset(today.strftime(settings.DATE_STR_FORMAT), security_id, 789)
        price_redis_db.hset(
            yesterday.strftime(settings.DATE_STR_FORMAT), security_id, 456
        )

        price = Price()
        price.prewarm_close_price_cache(yesterday, today, [security_id])
        price_redis_db.hset(today.strftime(settings.DATE_STR_FORMAT), security_id, 3000)

        assert price.get_price_of_security_for_a_date(security_id, today) == 3000

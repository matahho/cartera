import datetime
from unittest import mock

import pytest
from django.conf import settings
from django.utils import timezone

from core.redis import price_redis_db
from securities.price_v2 import Price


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

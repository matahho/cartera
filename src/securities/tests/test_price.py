import datetime
from unittest import mock

import pytest
from django.conf import settings
from django.utils import timezone

from core.redis import redis_db
from portfolios.nav_calculator import get_price_of_security_for_a_date


class TestSecurityPrice:
    @mock.patch('portfolios.nav_calculator.get_price_of_security_for_a_date')
    @pytest.mark.django_db()
    def test_coreReturnErrorForSecurityOfAPrice_getPriceMethodCalled_noExceptionRaised(
        self, mocked_price, determined_security
    ):
        mocked_price.return_value = None
        security_price = get_price_of_security_for_a_date(
            determined_security.enigma_id, datetime.date(2023, 1, 1)
        )
        assert security_price is None

    @mock.patch('portfolios.nav_calculator.get_price_of_security_for_a_date')
    @pytest.mark.django_db()
    def test_coreReturnSecurityWithNoClosePrice_getPriceMethodCalled_noExceptionRaised(
        self, mocked_price, determined_security
    ):
        mocked_price.return_value = 100
        security_price = get_price_of_security_for_a_date(
            determined_security.enigma_id, datetime.date(2023, 1, 1)
        )
        assert security_price is None

    @pytest.mark.django_db()
    def test_seurityHasNoPriceData_getPriceMethodCalled_nonReturned(
        self, determined_security
    ):
        security_id = 'a_random_enigma_id'
        redis_db.hset(
            security_id,
            datetime.date(2023, 1, 2).strftime(settings.DATE_STR_FORMAT),
            200,
        )
        security_price = get_price_of_security_for_a_date(
            security_id, datetime.date(2023, 1, 1)
        )
        assert security_price is None

    @mock.patch('django.utils.timezone.now')
    @pytest.mark.django_db()
    def test_securityHasNoYesterdayPrice_yesterdayPriceCalled_closestPriceReturned(
        self, mocked_timezone, determined_security
    ):
        mocked_timezone.return_value = datetime.datetime(2023, 10, 10, 12, 0, 0)
        yesterday = (timezone.now() - datetime.timedelta(days=1)).date()
        the_day_before_yesterday = (timezone.now() - datetime.timedelta(days=2)).date()

        redis_db.hdel(
            determined_security.enigma_id, yesterday.strftime(settings.DATE_STR_FORMAT)
        )
        redis_db.hset(
            determined_security.enigma_id,
            the_day_before_yesterday.strftime(settings.DATE_STR_FORMAT),
            169,
        )
        assert (
            get_price_of_security_for_a_date(determined_security.enigma_id, yesterday)
            == 169
        )

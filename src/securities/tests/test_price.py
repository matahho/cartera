import datetime
from unittest import mock

import pytest
from django.conf import settings

from core.redis import redis_db
from securities.price import get_price_of_security_for_a_date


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

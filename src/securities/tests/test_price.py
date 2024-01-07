import datetime
from unittest import mock

import pytest

from securities.price import get_price_of_security_for_a_date


class TestSecurityPrice:
    @mock.patch('securities.price.fetch_security_price_from_core')
    @pytest.mark.django_db()
    def test_coreReturnErrorForSecurityOfAPrice_getPriceMethodCalled_noExceptionRaised(
        self, mocked_price_api, determined_security
    ):
        mocked_price_api.return_value = {}
        security_price = get_price_of_security_for_a_date(
            determined_security.enigma_id, datetime.date(2023, 1, 1)
        )
        assert security_price is None

    @mock.patch('securities.price.fetch_security_price_from_core')
    @pytest.mark.django_db()
    def test_coreReturnSecurityWithNoClosePrice_getPriceMethodCalled_noExceptionRaised(
        self, mocked_price_api, determined_security
    ):
        mocked_price_api.return_value = {'live_price': 100}
        security_price = get_price_of_security_for_a_date(
            determined_security.enigma_id, datetime.date(2023, 1, 1)
        )
        assert security_price is None

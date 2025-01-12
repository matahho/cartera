import random
import string
import pytest
from unittest import mock
from django.conf import settings
from django.utils import timezone
from model_bakery import baker
from core.redis import price_redis_db
from securities.exceptions import (
    InvalidIndustryException,
    InvalidSecurityTypeError,
    MissingYesterdayPriceError,
)
from securities.models import Security
from securities.models.industry_choices import INDUSTRY_CHOICE
from securities.price_v2 import Price
from securities.tasks.update_security_list import update_security_list_task

core_security_data = []
invalid_code_security_data = []


def mocked_fetch_security_from_core():
    global core_security_data
    if core_security_data:
        return core_security_data
    securities = baker.prepare(Security, _quantity=100, industry_code=1)
    core_security_data = [
        {
            'id': security.enigma_id,
            'name': security.name,
            'symbol': security.symbol,
            'security_type': 1,
            'industry': {
                'id': security.industry_code,
                'name': 'does not matter',
                'industry_code': 1,
            },
            'symbol_12chars': ''.join(
                random.choices(string.ascii_uppercase + string.digits, k=12)
            ),
            'latest_last_price': 200,
            'latest_close_price': 201,
            'yesterday_price': 190,
        }
        for security in securities
    ]
    return core_security_data


def mocked_fetch_security_from_core_with_invalid_close_price():
    global core_security_data
    if core_security_data:
        return core_security_data
    securities = baker.prepare(Security, _quantity=100, industry_code=1)
    core_security_data = [
        {
            'id': security.enigma_id,
            'name': security.name,
            'symbol': security.symbol,
            'security_type': 1,
            'industry': {
                'id': security.industry_code,
                'name': 'does not matter',
                'industry_code': 1,
            },
            'symbol_12chars': 'null',
            'latest_last_price': 200,
            'latest_close_price': None,
            'yesterday_price': 190,
        }
        for security in securities
    ]
    return core_security_data


def mocked_fetch_security_from_core_with_invalid_industry_code():
    global invalid_code_security_data
    if invalid_code_security_data:
        return invalid_code_security_data
    securities = baker.prepare(Security, _quantity=100, industry_code=1)
    invalid_code_security_data = [
        {
            'id': security.enigma_id,
            'name': security.name,
            'symbol': security.symbol,
            'security_type': 1,
            'industry': {
                'id': security.industry_code,
                'name': 'does not matter',
                'industry_code': 'invalid_industry_code',
            },
            'symbol_12chars': 'null',
            'latest_last_price': 202,
            'latest_close_price': 203,
            'yesterday_price': 190,
        }
        for security in securities
    ]
    return invalid_code_security_data


class TestUpdateSecurityListTask:
    @mock.patch(
        'securities.tasks.update_security_list.fetch_security_list_from_core',
        mocked_fetch_security_from_core,
    )
    @pytest.mark.django_db()
    def test_coreReturnSecurities_taskRun_securityListUpdated(self):
        update_security_list_task()
        assert Security.objects.all().count() == 100
        assert not Security.objects.filter(symbol_12chars__isnull=True).exists()

    @mock.patch('securities.tasks.update_security_list.fetch_security_list_from_core')
    @pytest.mark.django_db()
    def test_coreReturnSecuritiesWithInvalidSecurityType_taskRun_errorRaised(
        self, mocked_fetch, determined_security
    ):
        mocked_fetch.return_value = [
            {
                'id': determined_security.enigma_id,
                'name': determined_security.name,
                'symbol': determined_security.symbol,
                'security_type': 928172,
                'industry': {
                    'id': 12,
                    'name': 'does not matter',
                    'industry_code': INDUSTRY_CHOICE[0][0],
                },
                'symbol_12chars': 'null',
                'latest_last_price': 202,
                'latest_close_price': 203,
                'yesterday_price': 190,
            }
        ]
        with pytest.raises(InvalidSecurityTypeError):
            update_security_list_task()

    @mock.patch(
        'securities.tasks.update_security_list.fetch_security_list_from_core',
        mocked_fetch_security_from_core,
    )
    @pytest.mark.django_db()
    def test_coreReturnSecurities_taskRunTwice_noDuplicateEntered(self):
        update_security_list_task()
        assert Security.objects.all().count() == 100
        update_security_list_task()
        assert Security.objects.all().count() == 100

    @mock.patch(
        'securities.tasks.update_security_list.fetch_security_list_from_core',
        mocked_fetch_security_from_core_with_invalid_industry_code,
    )
    @pytest.mark.django_db()
    def test_coreReturnSecurities_invalidIndustryCode_exceptionRaised(self):
        with pytest.raises(InvalidIndustryException):
            update_security_list_task()
        assert Security.objects.all().count() == 0

    @mock.patch(
        'securities.tasks.update_security_list.fetch_security_list_from_core',
        mocked_fetch_security_from_core,
    )
    @pytest.mark.django_db()
    def test_coreReturnSecuritiesWithPrices_taskRun_cacheUpdatedSuccessfully(
        self,
    ):
        update_security_list_task()
        prices = price_redis_db.hgetall(
            timezone.now().date().strftime(settings.DATE_STR_FORMAT)
        )
        for sec_id, price in prices.items():
            assert price == b'201'

    @mock.patch(
        'securities.tasks.update_security_list.fetch_security_list_from_core',
        mocked_fetch_security_from_core_with_invalid_close_price,
    )
    @pytest.mark.django_db()
    def test_coreReturnSecuritiesWithInvalidPrices_taskRun_noErrorOccured(
        self,
    ):
        update_security_list_task()

    @mock.patch('securities.tasks.update_security_list.fetch_security_list_from_core')
    @pytest.mark.django_db()
    def test_coreReturnSecuritiesButYesterdayPriceIsNone_taskRun_noneSavedAsYesterdayPrice(
        self, mocked_fetch, determined_security
    ):
        mocked_fetch.return_value = [
            {
                'id': determined_security.enigma_id,
                'name': determined_security.name,
                'symbol': determined_security.symbol,
                'security_type': 1,
                'industry': {
                    'id': 12,
                    'name': 'does not matter',
                    'industry_code': INDUSTRY_CHOICE[0][0],
                },
                'symbol_12chars': 'null',
                'latest_last_price': 202,
                'latest_close_price': 203,
                'yesterday_price': None,
            }
        ]
        update_security_list_task()

        security = Security.objects.get(enigma_id=determined_security.enigma_id)
        assert security.name == determined_security.name
        assert security.symbol == determined_security.symbol
        assert (
            Price().get_yesterday_price_of_security_for_a_date(
                determined_security.enigma_id, timezone.now().date()
            )
            is None
        )

    @mock.patch('securities.tasks.update_security_list.fetch_security_list_from_core')
    @pytest.mark.django_db()
    def test_coreReturnSecuritiesWithoutAnyYesterdayPrice_taskRun_properErrorRaised(
        self, mocked_fetch, determined_security
    ):
        mocked_fetch.return_value = [
            {
                'id': determined_security.enigma_id,
                'name': determined_security.name,
                'symbol': determined_security.symbol,
                'security_type': 1,
                'industry': {
                    'id': 12,
                    'name': 'does not matter',
                    'industry_code': INDUSTRY_CHOICE[0][0],
                },
                'symbol_12chars': 'null',
                'latest_last_price': 202,
                'latest_close_price': 203,
            }
        ]
        with pytest.raises(MissingYesterdayPriceError):
            update_security_list_task()

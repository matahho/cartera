import datetime
import random
import string
import pytest
from unittest import mock
from django.conf import settings
from django.utils import timezone
from model_bakery import baker
from core.redis import redis_db
from securities.exceptions import (
    InvalidSecurityTypeError,
    MissingYesterdayPriceError,
)
from securities.models import Security
from securities.price_v2 import Price
from securities.tasks.update_security_list import (
    update_all_securities_price_for_a_date,
    update_security_list_task,
)

core_security_data = []
invalid_close_price_security_data = []
invalid_code_security_data = []


def mocked_fetch_security_from_core(date=None):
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


def mocked_fetch_security_from_core_with_invalid_close_price(date=None):
    global invalid_close_price_security_data
    if invalid_close_price_security_data:
        return invalid_close_price_security_data
    securities = baker.prepare(Security, _quantity=100, industry_code=1)
    invalid_close_price_security_data = [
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
    return invalid_close_price_security_data


def mocked_fetch_security_from_core_with_invalid_industry_code(date=None):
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
    def test_coreReturnSecurities_taskRun_securityListUpdated(self, industries):
        update_security_list_task()
        assert Security.objects.all().count() == 100
        assert not Security.objects.filter(symbol_12chars__isnull=True).exists()

    @mock.patch('securities.tasks.update_security_list.fetch_security_list_from_core')
    @pytest.mark.django_db()
    def test_coreReturnSecuritiesWithInvalidSecurityType_taskRun_errorRaised(
        self, mocked_fetch, determined_security, industries
    ):
        industry = industries[1]
        mocked_fetch.return_value = [
            {
                'id': determined_security.enigma_id,
                'name': determined_security.name,
                'symbol': determined_security.symbol,
                'security_type': 928172,
                'industry': {
                    'id': 12,
                    'name': 'does not matter',
                    'industry_code': industry.industry_code,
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
    def test_coreReturnSecurities_taskRunTwice_noDuplicateEntered(self, industries):
        update_security_list_task()
        assert Security.objects.all().count() == 100
        update_security_list_task()
        assert Security.objects.all().count() == 100

    @mock.patch(
        'securities.tasks.update_security_list.fetch_security_list_from_core',
        mocked_fetch_security_from_core,
    )
    @pytest.mark.django_db()
    def test_coreReturnSecuritiesWithPrices_taskRun_cacheUpdatedSuccessfully(
        self,
        industries,
    ):
        redis_db.flushall()
        update_security_list_task()
        prices = redis_db.hgetall(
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
        industries,
    ):
        update_security_list_task()

    @mock.patch('securities.tasks.update_security_list.fetch_security_list_from_core')
    @pytest.mark.django_db()
    def test_coreReturnSecuritiesButYesterdayPriceIsNone_taskRun_noneSavedAsYesterdayPrice(
        self, mocked_fetch, determined_security, industries
    ):
        redis_db.flushall()
        industry = industries[1]
        mocked_fetch.return_value = [
            {
                'id': determined_security.enigma_id,
                'name': determined_security.name,
                'symbol': determined_security.symbol,
                'security_type': 1,
                'industry': {
                    'id': 12,
                    'name': 'does not matter',
                    'industry_code': industry.industry_code,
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
        self, mocked_fetch, determined_security, industries
    ):
        industry = industries[1]
        mocked_fetch.return_value = [
            {
                'id': determined_security.enigma_id,
                'name': determined_security.name,
                'symbol': determined_security.symbol,
                'security_type': 1,
                'industry': {
                    'id': 12,
                    'name': 'does not matter',
                    'industry_code': industry.industry_code,
                },
                'symbol_12chars': 'null',
                'latest_last_price': 202,
                'latest_close_price': 203,
            }
        ]
        with pytest.raises(MissingYesterdayPriceError):
            update_security_list_task()


class TestUpdateAllSecuritiesPriceForADateTask:
    target_date = datetime.date(2024, 1, 2)

    @mock.patch('securities.tasks.update_security_list.requests.get')
    @pytest.mark.django_db()
    def test_coreReturnSecurities_taskRunForPastDate_securityListUpdated(
        self, mocked_get, industries
    ):
        mocked_get.return_value.json.return_value = {
            'data': mocked_fetch_security_from_core()
        }

        update_all_securities_price_for_a_date(self.target_date.isoformat())

        expected_url = (
            f'{settings.ENIGMA_SECURITY_CORE_BASE_URL}/api/v1/'
            f'{settings.ENIGMA_CORE_SECURITY_LIST_PATH}'
            f'?target_date={self.target_date}'
        )
        mocked_get.assert_called_once_with(
            expected_url,
            headers={'Authorization': f'Bearer {settings.ENIGMA_SECURITY_API_KEY}'},
        )
        assert Security.objects.count() == 100
        assert not Security.objects.filter(symbol_12chars__isnull=True).exists()

    @mock.patch('securities.tasks.update_security_list.fetch_security_list_from_core')
    @pytest.mark.django_db()
    def test_coreReturnSecuritiesWithInvalidSecurityType_taskRunForPastDate_errorRaised(
        self, mocked_fetch, determined_security, industries
    ):
        industry = industries[1]
        mocked_fetch.return_value = [
            {
                'id': determined_security.enigma_id,
                'name': determined_security.name,
                'symbol': determined_security.symbol,
                'security_type': 928172,
                'industry': {
                    'id': 12,
                    'name': 'does not matter',
                    'industry_code': industry.industry_code,
                },
                'symbol_12chars': 'null',
                'latest_last_price': 202,
                'latest_close_price': 203,
                'yesterday_price': 190,
            }
        ]

        with pytest.raises(InvalidSecurityTypeError):
            update_all_securities_price_for_a_date(self.target_date.isoformat())

    @mock.patch(
        'securities.tasks.update_security_list.fetch_security_list_from_core',
        mocked_fetch_security_from_core,
    )
    @pytest.mark.django_db()
    def test_coreReturnSecurities_taskRunTwiceForPastDate_noDuplicateEntered(
        self, industries
    ):
        update_all_securities_price_for_a_date(self.target_date.isoformat())
        assert Security.objects.count() == 100

        update_all_securities_price_for_a_date(self.target_date.isoformat())

        assert Security.objects.count() == 100

    @mock.patch(
        'securities.tasks.update_security_list.fetch_security_list_from_core',
        mocked_fetch_security_from_core,
    )
    @pytest.mark.django_db()
    def test_coreReturnSecuritiesWithPrices_taskRunForPastDate_cacheUpdatedSuccessfully(
        self, industries
    ):
        redis_db.flushall()

        update_all_securities_price_for_a_date(self.target_date.isoformat())

        date_key = self.target_date.strftime(settings.DATE_STR_FORMAT)
        assert set(redis_db.hgetall(date_key).values()) == {b'201'}
        assert set(redis_db.hgetall(f'yesterday_{date_key}').values()) == {b'190'}

    @mock.patch(
        'securities.tasks.update_security_list.fetch_security_list_from_core',
        mocked_fetch_security_from_core_with_invalid_close_price,
    )
    @pytest.mark.django_db()
    def test_coreReturnSecuritiesWithInvalidPrices_taskRunForPastDate_noErrorOccurred(
        self, industries
    ):
        update_all_securities_price_for_a_date(self.target_date.isoformat())

    @mock.patch('securities.tasks.update_security_list.fetch_security_list_from_core')
    @pytest.mark.django_db()
    def test_coreReturnSecuritiesButYesterdayPriceIsNone_taskRunForPastDate_noneSaved(
        self, mocked_fetch, determined_security, industries
    ):
        redis_db.flushall()
        industry = industries[1]
        mocked_fetch.return_value = [
            {
                'id': determined_security.enigma_id,
                'name': determined_security.name,
                'symbol': determined_security.symbol,
                'security_type': 1,
                'industry': {
                    'id': 12,
                    'name': 'does not matter',
                    'industry_code': industry.industry_code,
                },
                'symbol_12chars': 'null',
                'latest_last_price': 202,
                'latest_close_price': 203,
                'yesterday_price': None,
            }
        ]

        update_all_securities_price_for_a_date(self.target_date.isoformat())

        security = Security.objects.get(enigma_id=determined_security.enigma_id)
        yesterday_key = (
            f'yesterday_{self.target_date.strftime(settings.DATE_STR_FORMAT)}'
        )
        assert security.name == determined_security.name
        assert security.symbol == determined_security.symbol
        assert redis_db.hget(yesterday_key, determined_security.enigma_id) is None

    @mock.patch('securities.tasks.update_security_list.fetch_security_list_from_core')
    @pytest.mark.django_db()
    def test_coreReturnSecuritiesWithoutYesterdayPrice_taskRunForPastDate_errorRaised(
        self, mocked_fetch, determined_security, industries
    ):
        industry = industries[1]
        mocked_fetch.return_value = [
            {
                'id': determined_security.enigma_id,
                'name': determined_security.name,
                'symbol': determined_security.symbol,
                'security_type': 1,
                'industry': {
                    'id': 12,
                    'name': 'does not matter',
                    'industry_code': industry.industry_code,
                },
                'symbol_12chars': 'null',
                'latest_last_price': 202,
                'latest_close_price': 203,
            }
        ]

        with pytest.raises(MissingYesterdayPriceError):
            update_all_securities_price_for_a_date(self.target_date.isoformat())

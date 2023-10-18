from unittest import mock

import pytest
from model_bakery import baker

from securities.exceptions import InvalidIndustryException
from securities.models import Security
from securities.tasks.update_security_list_task import update_security_list_task

core_security_data = []
invalid_code_security_data = []


def mocked_fetch_security_from_core():
    global core_security_data
    if core_security_data:
        return core_security_data
    securities = baker.prepare(
        Security,
        _quantity=100,
    )
    core_security_data = [
        {
            'id': security.enigma_uuid,
            'name': security.name,
            'symbol': security.symbol,
            'security_type': 1,
            'industry': {
                'id': security.industry_id,
                'name': 'does not matter',
                'industry_code': 1,
            },
            'symbol_12chars': 'null',
        }
        for security in securities
    ]
    return core_security_data


def mocked_fetch_security_from_core_with_invalid_industry_code():
    global invalid_code_security_data
    if invalid_code_security_data:
        return invalid_code_security_data
    securities = baker.prepare(
        Security,
        _quantity=100,
    )
    invalid_code_security_data = [
        {
            'id': security.enigma_uuid,
            'name': security.name,
            'symbol': security.symbol,
            'security_type': 1,
            'industry': {
                'id': security.industry_id,
                'name': 'does not matter',
                'industry_code': 'invalid_industry_code',
            },
            'symbol_12chars': 'null',
        }
        for security in securities
    ]
    return invalid_code_security_data


class TestUpdateSecurityListTask:
    @mock.patch(
        'securities.tasks.update_security_list_task.fetch_security_list_from_core',
        mocked_fetch_security_from_core,
    )
    @pytest.mark.django_db()
    def test_coreReturnSecurities_taskRun_securityListUpdated(self):
        update_security_list_task()
        assert Security.objects.all().count() == 100

    @mock.patch(
        'securities.tasks.update_security_list_task.fetch_security_list_from_core',
        mocked_fetch_security_from_core,
    )
    @pytest.mark.django_db()
    def test_coreReturnSecurities_taskRunTwice_noDuplicateEntered(self):
        update_security_list_task()
        assert Security.objects.all().count() == 100
        update_security_list_task()
        assert Security.objects.all().count() == 100

    @mock.patch(
        'securities.tasks.update_security_list_task.fetch_security_list_from_core',
        mocked_fetch_security_from_core_with_invalid_industry_code,
    )
    @pytest.mark.django_db()
    def test_coreReturnSecurities_invalidIndustryCode_exceptionRaised(self):
        with pytest.raises(InvalidIndustryException):
            update_security_list_task()
            assert Security.objects.all().count() == 100

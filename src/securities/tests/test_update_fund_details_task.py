from unittest import mock

import pytest

from securities.exceptions import InvalidFundTypeError
from securities.models.fund_details import FundDetail, FundTypeChoices
from securities.tasks.update_fund_details import update_fund_details_task


class TestUpdateFundDetailsTask:
    @pytest.mark.django_db()
    @mock.patch('securities.tasks.update_fund_details.fetch_fund_details_from_core')
    def test_fundsExists_updateFundDetailTaskRun_fundDetailsCreated(
        self, mocked_fetch, mocked_fetch_fund_details, fund_security
    ):
        mocked_fetch.return_value = mocked_fetch_fund_details
        update_fund_details_task.run()
        assert FundDetail.objects.count() == 1
        fund_detail = fund_security.fund_detail
        assert fund_detail.fund_type == FundTypeChoices.MARKET_MAKING_FUND

    @pytest.mark.django_db()
    @mock.patch('securities.tasks.update_fund_details.fetch_fund_details_from_core')
    def test_fundsExists_updateFundDetailTaskRunWithInvalidFundType_errorRaises(
        self, mocked_fetch, fund_security
    ):
        mocked_fetch.return_value = [
            {
                'fund_type': 'asdadada',
                'security_id': fund_security.enigma_id,
            }
        ]

        with pytest.raises(InvalidFundTypeError):
            update_fund_details_task.run()

    @pytest.mark.django_db()
    @mock.patch('securities.tasks.update_fund_details.fetch_fund_details_from_core')
    def test_fundsAlreadyExists_updateFundDetailTaskRunTwice_noDuplicateCreatedAndNoErrorRaises(
        self, mocked_fetch, mocked_fetch_fund_details, fund_security
    ):
        mocked_fetch.return_value = mocked_fetch_fund_details
        update_fund_details_task.run()
        assert FundDetail.objects.count() == 1
        update_fund_details_task.run()
        assert FundDetail.objects.count() == 1

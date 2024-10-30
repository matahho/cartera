from unittest import mock

import pytest

from securities.models.market_change_log import SecurityMarketChangeLog
from securities.tasks.update_market_change_log_tasks import (
    update_market_change_log_task,
)


class TestUpdateMarketChangeLogTask:
    @mock.patch(
        'securities.tasks.update_market_change_log_tasks._get_single_page_of_market_change_logs'
    )
    @pytest.mark.django_db()
    def test_updateMarketChangeLogTaskExecuted_validDataReturned_marketChangeLogsUpdated(
        self,
        mocked_api_call,
        market_change_log_api_response,
    ):
        assert True
        assert SecurityMarketChangeLog.objects.count() == 0
        mocked_api_call.return_value = market_change_log_api_response
        update_market_change_log_task()
        assert SecurityMarketChangeLog.objects.count() == 3

from unittest import mock

import pytest

from action_importers.ddn.models import ImportStatusChoices
from action_importers.exceptions import (
    ImporterUnknownError,
)
from action_importers.trade_import_handler import TradeImportHandler


class TestTradeImportHandler:
    @pytest.mark.django_db()
    def test_noActionExists_faceWithUnexpectedExceptionExcelImportMethod_handlerMarkRequestAsFailed(
        self,
        single_portfolio,
        ddn_securities,
        ddn_json_records,
        ddn_import_request,
        snapshot,
        commissions,
    ):
        with mock.patch(
            'action_importers.trade_import_handler.TradeImportHandler._create_actions',
            side_effect=ValueError,
        ):
            with pytest.raises(ImporterUnknownError):
                TradeImportHandler(ddn_import_request).execute()

        assert ddn_import_request.status == ImportStatusChoices.FAIL
        snapshot.assert_match(ddn_import_request.error_message)

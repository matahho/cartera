import datetime

import pytest

from actions.buys.models import Buy
from actions.exceptions import InvalidActionType
from actions.underwrites.utils import reapply_underwrites_side_effect
from actions.underwrites.models import UnderwriteConversion


class TestReapplyUnderwrites:
    @pytest.mark.django_db()
    def test_noActionExists_buyActionOnUnderwriteSecurity_createCorrespondingUnderwriteConversionAction(
        self,
        underwrite_security,
        single_portfolio,
    ):
        buy_ = Buy.objects.create_manual(
            security=underwrite_security,
            portfolio=single_portfolio,
            datetime=datetime.datetime(2020, 10, 10, 12, 0, 0),
            inoperative_price=1000,
            volume=20,
            total_value=20 * 1000,
        )
        reapply_underwrites_side_effect(buy_)
        assert UnderwriteConversion.objects.count() == 1
        assert UnderwriteConversion.objects.first().volume == 20

    @pytest.mark.django_db()
    def test_underwriteExists_buyActionOnUnderwriteSecurity_underwriteConversionUpdated(
        self, underwrite_security, single_portfolio, underwrite_conversion
    ):
        assert UnderwriteConversion.objects.count() == 1
        assert UnderwriteConversion.objects.first().volume == 10

        buy_ = Buy.objects.create_manual(
            security=underwrite_security,
            portfolio=single_portfolio,
            datetime=datetime.datetime(2020, 10, 10, 12, 0, 0),
            inoperative_price=1000,
            volume=20,
            total_value=20 * 1000,
        )

        reapply_underwrites_side_effect(buy_)

        assert UnderwriteConversion.objects.count() == 1
        assert UnderwriteConversion.objects.first().volume == 30

    @pytest.mark.django_db()
    def test_someActionExists_nonebuyActionPassedToReapplyUnderwriteMethod_raisedError(
        self, underwrite_security, sale
    ):
        with pytest.raises(InvalidActionType):
            reapply_underwrites_side_effect(sale)
        assert UnderwriteConversion.objects.count() == 0

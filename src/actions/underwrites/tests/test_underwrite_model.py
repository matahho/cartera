import datetime
import pytest

from actions.buys.models import Buy
from actions.underwrites.exception import UnderwriteConversionAlreadyExistsError
from actions.underwrites.models import UnderwriteConversion
from securities.models import SecurityChange


class TestUnderwriteModel:
    @pytest.mark.django_db()
    def test_noUnderwriteExists_createNewOne_changesAppliedCorrectly(
        self, determined_security, underwrite_security, single_portfolio, dummy_action
    ):
        assert UnderwriteConversion.objects.count() == 0
        assert SecurityChange.objects.count() == 0

        SecurityChange.objects.create(
            security=underwrite_security,
            volume_change=20 * 1,
            portfolio=single_portfolio,
            action=dummy_action,
            datetime=datetime.datetime(2019, 1, 1, 12, 30),
        )
        count_changes_before = SecurityChange.objects.count()

        underwrite_ = UnderwriteConversion.objects.create_manual(
            underwrite_security=underwrite_security,
            portfolio=single_portfolio,
            underlying_asset=determined_security,
            datetime=datetime.datetime(2020, 1, 1, 12, 30),
            volume=20,
        )

        assert SecurityChange.objects.count() - count_changes_before == 2
        assert UnderwriteConversion.objects.count() == 1

        security_change1 = SecurityChange.objects.all()[1]
        security_change2 = SecurityChange.objects.all()[2]

        assert security_change1.security == underwrite_security
        assert security_change1.volume_change == -20
        assert security_change2.security == determined_security
        assert security_change2.volume_change == +20

        assert underwrite_.volume == 20

    @pytest.mark.django_db()
    def test_aUnderwriteConversionExists_createNewBuy_UnderwriteConversionReappliedCorrectly(
        self, underwrite_security, underwrite_conversion, single_portfolio
    ):
        assert UnderwriteConversion.objects.count() == 1
        assert UnderwriteConversion.objects.first().volume == 10

        Buy.objects.create_manual(
            security=underwrite_security,
            portfolio=single_portfolio,
            datetime=datetime.datetime(2020, 10, 10, 12, 0, 0),
            inoperative_price=1000,
            volume=20,
            total_value=20 * 1000,
        )

        assert UnderwriteConversion.objects.count() == 1
        assert UnderwriteConversion.objects.first().volume == 30

    @pytest.mark.django_db()
    def test_underwriteConversionExists_createNewOne_failedDueToPortflioUnderwriteSecurityUniqueConstraint(
        self, determined_security, underwrite_security, single_portfolio, dummy_action
    ):
        assert UnderwriteConversion.objects.count() == 0
        assert SecurityChange.objects.count() == 0

        SecurityChange.objects.create(
            security=underwrite_security,
            volume_change=20 * 1,
            portfolio=single_portfolio,
            action=dummy_action,
            datetime=datetime.datetime(2019, 1, 1, 12, 30),
        )

        UnderwriteConversion.objects.create_manual(
            underwrite_security=underwrite_security,
            portfolio=single_portfolio,
            underlying_asset=determined_security,
            datetime=datetime.datetime(2020, 1, 1, 12, 30),
            volume=20,
        )

        with pytest.raises(UnderwriteConversionAlreadyExistsError):
            UnderwriteConversion.objects.create_manual(
                underwrite_security=underwrite_security,
                portfolio=single_portfolio,
                underlying_asset=determined_security,
                datetime=datetime.datetime(2023, 1, 1, 12, 30),
                volume=50,
            )

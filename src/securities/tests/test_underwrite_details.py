import datetime
from django.contrib.admin.sites import AdminSite
import pytest
from django.db.models import Sum
from django.utils.timezone import make_aware

from actions.buys.models import Buy
from actions.underwrites.models import UnderwriteConversion
from securities.models import SecurityChange
from securities.models.underwrite_details import UnderwriteDetails
from securities.admin import UnderwriteDetailsAdmin


class TestAdminUnderwriteDetails:
    @pytest.mark.django_db()
    def test_haveBoughtSomeUnderwriteSecurity_adminCreateUnderwriteDetail_underwriteSecurityConvertedToUnderlyingAsset(
        self, underwrite_security, determined_security, single_portfolio
    ):
        UnderwriteDetails.objects.all().delete()
        Buy.objects.create_manual(
            portfolio=single_portfolio,
            security=underwrite_security,
            volume=20,
            inoperative_price=100,
            total_value=20 * 100,
            datetime=make_aware(datetime.datetime(2023, 1, 3, 12, 0, 0)),
            uuid='892dccda-12a5-4e8e-8b16-a1d64a9bf6db',
        )
        assert UnderwriteConversion.objects.count() == 0

        underwrite_detail_obj = UnderwriteDetails(
            security=underwrite_security,
            underlying_asset=determined_security,
            conversion_date=make_aware(datetime.datetime(2024, 1, 3, 12, 0, 0)),
        )

        UnderwriteDetailsAdmin(
            model=UnderwriteDetails, admin_site=AdminSite()
        ).save_model(obj=underwrite_detail_obj, request=None, form=None, change=None)

        assert UnderwriteConversion.objects.count() == 1

        assert (
            0
            == SecurityChange.objects.filter(
                security=underwrite_security, portfolio=single_portfolio
            ).aggregate(Sum('volume_change'))['volume_change__sum']
        )

        assert (
            20
            == SecurityChange.objects.filter(
                security=determined_security, portfolio=single_portfolio
            ).aggregate(Sum('volume_change'))['volume_change__sum']
        )

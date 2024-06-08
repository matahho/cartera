import pytest

from securities.models import SecurityChange


class TestStockRightUsagesModel:
    @pytest.mark.django_db()
    def test_aStockRightUsageExist_checkTheOriginalSecurity_theOriginalSecurityIsNotTradeable(
        self,
        stock_right_usage,
        determined_security,
    ):
        security_change = SecurityChange.objects.filter(
            security=determined_security
        ).first()
        assert security_change.is_tradable is False

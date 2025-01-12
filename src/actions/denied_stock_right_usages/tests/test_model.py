import pytest

from securities.models import SecurityChange


class TestDeniedStockRightUsagesModel:
    @pytest.mark.django_db()
    def test_aDeniedStockRightUsagesExist_checkTheOriginalSecurity_theOriginalSecurityIsNotTradeable(
        self,
        denied_stock_right_usages,
        determined_security,
        stock_right_security_with_original_security,
    ):
        original_security_change = SecurityChange.objects.filter(
            security=determined_security
        ).first()
        assert original_security_change.is_tradable is False
        assert original_security_change.volume_change == 1000

        stock_right_security_change = SecurityChange.objects.filter(
            security=stock_right_security_with_original_security
        ).first()
        assert stock_right_security_change.volume_change == -1000

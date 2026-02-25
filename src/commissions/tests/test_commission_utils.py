import datetime

import pytest

from actions.models import TradeTypeChoices
from commissions.commission_calculator import CommissionCalculatorWithCache
from securities.models import SecurityWithTradeMarket


class TestCommissionUtils:
    @pytest.mark.django_db
    def test_securityWithMarketExists_getCommissionCalled_correctAmountReturned(
        self, security_with_multiple_market_change, commissions
    ):
        security = SecurityWithTradeMarket.objects.get(
            id=security_with_multiple_market_change.id
        )
        commission_calculator = CommissionCalculatorWithCache()
        assert (
            commission_calculator.calculate_commission_amount_with_sign(
                security,
                TradeTypeChoices.BUY,
                datetime.date(2021, 12, 1),
                1_000_000,
            )
            == 1_000_000 * 0.003712
        )

        assert (
            commission_calculator.calculate_commission_amount_with_sign(
                security,
                TradeTypeChoices.SALE,
                datetime.date(2021, 12, 1),
                1_000_000,
            )
            == -1_000_000 * 0.0088
        )

    @pytest.mark.django_db()
    def test_commissionCapReached_calculateCommissionCalled_correctAmountReturned(
        self, security_with_multiple_market_change, commissions
    ):
        security = SecurityWithTradeMarket.objects.get(
            id=security_with_multiple_market_change.id
        )
        commission_calculator = CommissionCalculatorWithCache()
        assert (
            commission_calculator.calculate_commission_amount_with_sign(
                security,
                TradeTypeChoices.BUY,
                datetime.date(2021, 12, 1),
                10_000_000_000_000 + 1_000_000,
            )
            == 940000000
        )

        assert (
            commission_calculator.calculate_commission_amount_with_sign(
                security,
                TradeTypeChoices.BUY,
                datetime.date(2021, 12, 1),
                10_000_000_000_000 + 1_000_000,
            )
            == 940000000
        )
        assert commission_calculator.calculate_commission_amount_with_sign(
            security,
            TradeTypeChoices.SALE,
            datetime.date(2021, 12, 1),
            10_000_000_000_000 + 1_000_000,
        ) == -1060000000 - ((10_000_000_000_000 + 1_000_000) * 0.005)

    @pytest.mark.django_db
    def test_underwriteSecurityWithSameUnderlyingAssetExists_getCommissionCalled_correctAmountReturnedForBoth(
        self, underwrite_security, commissions, determined_security
    ):
        underwrite_security.security = determined_security
        underwrite_security.save()

        security = SecurityWithTradeMarket.objects.get(id=underwrite_security.id)
        commission_calculator = CommissionCalculatorWithCache()
        assert (
            commission_calculator.calculate_commission_amount_with_sign(
                security,
                TradeTypeChoices.BUY,
                datetime.date(2024, 7, 1),
                1_000_000,
            )
            == 1_000_000 * 0.003712
        )

        assert (
            commission_calculator.calculate_commission_amount_with_sign(
                security,
                TradeTypeChoices.BUY,
                datetime.date(2024, 5, 1),
                1_000_000,
            )
            == 1_000_000 * 0.002956
        )

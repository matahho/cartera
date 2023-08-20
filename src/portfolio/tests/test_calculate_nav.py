import pytest

from accounts.tests.fixtures import user
from securities.tests.fixtures import securities
from portfolio.tests.fixtures import (
    portfolio_items,
    portfolios
)

"""
    Unit test for calculate nav method in portfolio model
"""


class TestCalculateNAV:

    @pytest.mark.django_db()
    def test_calculateNAV_noCondition_shouldPass(self, portfolios, portfolio_items):
        for index, portfolio in enumerate(portfolios):
            # nav  = balance / units + each security price * volume / units
            # balance / units is always 10000
            # there is 5 portfolio items and each price is 15000 and volume is always 100
            # and unit is 100 * (index + 1)
            # so nav for each portfolio should be below formula
            # for example for second security:
            # balance = 10000, price = 15000, volume = 100, unit = 200
            # for each portfolio item nav increases 15000 * 100 / 200 = 7500
            # and in the end nav increases 37500 and final nav is 47500 ( + balance )
            # and 10000 + (15000 * 5) / 2 = 47500
            assert portfolio.calculate_nav() == 10000 + (15000 * 5) / (index + 1)

    @pytest.mark.django_db()
    def test_calculateNAV_withLastPrice_shouldPass(self, portfolios, portfolio_items):
        for index, portfolio in enumerate(portfolios):
            assert portfolio.calculate_nav(with_close_price=False) == 10000 + (20000 * 5) / (index + 1)

    @pytest.mark.django_db()
    def test_calculateNAV_increaseClosePrice_shouldPass(self, portfolios, portfolio_items):
        # even portfolios have 0 to 4 securities and odd portfolios have 5 to 9 securities
        # we change close price of first security of an even and an odd portfolio
        # so each portfolio will have a changed security
        security_1 = portfolios[0].portfolio_items.first().security
        security_2 = portfolios[1].portfolio_items.first().security
        for security in security_1, security_2:
            mdh = security.marketdatahistory_set.all().latest('report_date')
            mdh.close_price = 30000
            mdh.save()

        for index, portfolio in enumerate(portfolios):
            assert portfolio.calculate_nav() == 10000 + (15000 * 4) / (index + 1) + (30000 / (index + 1))

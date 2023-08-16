import datetime
import pytest
from model_bakery import baker


@pytest.fixture
def user():
    user = baker.make('accounts.User')

    return user


@pytest.fixture
def securities():
    securities = []
    for i in range(10):
        security = baker.make('securities.Security', name=f'xxx{str(i)}')
        for j in range(1, 7):
            report_date = datetime.date(2023, 7, j)
            baker.make(
                'securities.MarketDataHistory',
                security=security,
                report_date=report_date,
                close_price=15000,
                last_price=20000,
                high_price=20000,
                low_price=10000,
                open_price=10000
            )
        securities.append(security)

    return securities


@pytest.fixture
def portfolios(user, securities):
    portfolios = []
    for i in range(5):
        portfolios.append(
            baker.make(
                'portfolio.Portfolio',
                name='porfto' + str(i),
                balance=1000000 * (i + 1),
                user=user,
                user_id=user.id,
                units=100 * (i + 1)
            )
        )
        for j in range(5):
            security = securities[j + (i % 2) * 5]
            baker.make(
                'portfolio.PortfolioItem',
                security=security,
                security_id=security.id,
                portfolio=portfolios[-1],
                volume=100,
                is_sold=False
            )

    return portfolios


class TestCalculateNAV:

    @pytest.mark.django_db()
    def test_calculateNAV_noCondition_shouldPass(self, portfolios):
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
    def test_calculateNAV_withLastPrice_shouldPass(self, portfolios):
        for index, portfolio in enumerate(portfolios):
            assert portfolio.calculate_nav(with_close_price=False) == 10000 + (20000 * 5) / (index + 1)

    @pytest.mark.django_db()
    def test_calculateNAV_increaseClosePrice_shouldPass(self, portfolios):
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

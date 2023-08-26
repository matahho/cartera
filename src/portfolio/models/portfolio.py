import uuid
from collections import defaultdict

from compositefk.fields import CompositeForeignKey
from django.core.exceptions import ValidationError
from django.core.validators import MinValueValidator
from django.utils.translation import gettext_lazy as _

from django.db import models
from model_utils.models import TimeStampedModel

from accounts.models import User
from securities.models import Security


class Portfolio(TimeStampedModel):
    DEFAULT_NAV = 10000

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    name = models.CharField(max_length=256)
    balance = models.FloatField(default=0)
    user_id = models.IntegerField()
    user = CompositeForeignKey(
        User,
        on_delete=models.PROTECT,
        related_name='portfolios',
        to_fields={'id': 'user_id'},
    )
    units = models.FloatField(default=0)

    def __str__(self):
        return self.name

    def change_balance(self, amount):
        self.balance += amount

        return self.balance

    def issuance_redemption_units(self, units_to_change):
        self.units += units_to_change
        if self.units < 0:
            raise ValidationError(
                _(
                    'Units cannot have negative value, hint: you are redeeming too many units'
                )
            )

        return self.units

    def calculate_nav_from_transactions(self, with_close_price=True):
        """
        :param with_close_price: close_price: it means that we should calculate based on close price or not
        (the other option is last price)
        :return: return calculated nav with reading all transactions of portfolio
        """
        units = 0
        balance = 0
        nav = 0
        current_securities = defaultdict(int)

        transactions = self.transaction_set.select_related('cash', 'trade').order_by(
            'date'
        )
        for transaction in transactions:
            if getattr(transaction, 'cash', None):
                units += transaction.cash.units
                balance += transaction.cash.amount
            else:
                balance -= transaction.trade.value
                current_securities[
                    transaction.trade.security
                ] += transaction.trade.volume
                if current_securities[transaction.trade.security] == 0:
                    del current_securities[transaction.trade.security]
        nav += balance / units
        value = 0
        for security in current_securities:
            price = Security.get_price(security, with_close_price=with_close_price)
            value += price * current_securities[security]
            # todo: dividend

        nav += value / units

        return nav

    def calculate_nav(self, with_close_price=True) -> float:
        """
        :param with_close_price: it means that we should calculate based on close price or not
        (the other option is last price)
        :return: calculated nav from calculating portfolio items value and remaining balance
        """

        portfolio_items = self.portfolio_items.not_sold()
        nav = self.balance / self.units
        for portfolio_item in portfolio_items:
            # TODO: dividend
            price = Security.get_price(
                portfolio_item.security, with_close_price=with_close_price
            )
            value = price * portfolio_item.volume
            nav += value / self.units

        return nav

from django.db import models
from django.db.models import Prefetch

from securities.models import Security, SecurityMarketChangeLog
from securities.models.market_change_log import MarketChoice


class SecurityWithTradeMarketManager(models.Manager):
    def get_queryset(self, *args, **kwargs):
        return (
            super()
            .get_queryset(*args, **kwargs)
            .prefetch_related(
                Prefetch(
                    'market_change_logs',
                    queryset=SecurityMarketChangeLog.objects.order_by(
                        'security_id', '-date'
                    ),
                    to_attr='trade_markets',
                )
            )
        )


class SecurityWithTradeMarket(Security):
    objects = SecurityWithTradeMarketManager()

    def get_trade_market(self, date):
        if self.trade_markets:
            markets = list(filter(lambda x: x.date <= date, self.trade_markets))
            if markets:
                return max(markets, key=lambda x: x.date).active_market
        return MarketChoice.BOURSE

    class Meta:
        proxy = True
        verbose_name = 'security with trade market'
        verbose_name_plural = 'securities with trade market'
        ordering = ['id']
        constraints = (
            models.UniqueConstraint(
                fields=['enigma_id'],
                name='security_with_trade_market_enigma_id_unique_constraint',
            ),
        )

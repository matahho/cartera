from actions.models import BaseAction


class SecurityPerBrokerReport:
    def __init__(self, portfolio, target_datetime):
        self.portfolio = portfolio
        self.target_datetime = target_datetime

    def get_report(self):
        from securities.visitors.brokers_assets import (
            BrokerAssetActionVisitor,
        )

        visitor = BrokerAssetActionVisitor(target_datetime=self.target_datetime)

        for action in self._get_actions():
            action.accept(visitor)

        return visitor.get_broker_assets()

    def _get_actions(self):
        return (
            BaseAction.objects.filter(
                portfolio=self.portfolio,
                datetime__lte=self.target_datetime,
            )
            .prefetch_subclasses_and_their_security_relations()
            .order_by('datetime', 'created')
        )

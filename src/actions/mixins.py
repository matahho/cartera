from typing import Protocol


class BaseCashFlowAction:
    def get_net_cash_flow(self):
        raise NotImplementedError


class ReceivableCausalActionMixin:
    def get_total_amount(self):
        raise NotImplementedError


class ActionModelWithMeetingSideEffectMixin:
    def get_affected_security(self):
        raise NotImplementedError


class ActionModelWithMeetingSideEffectProtocol(Protocol):
    def get_affected_security(self):
        pass

    @property
    def portfolio(self):
        pass

    @property
    def uuid(self):
        pass

    @property
    def datetime(self):
        pass

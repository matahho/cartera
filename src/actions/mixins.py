class BaseCashFlowAction:
    def get_net_cash_flow(self):
        raise NotImplementedError


class ReceivableCausalActionMixin:
    def get_total_amount(self):
        raise NotImplementedError

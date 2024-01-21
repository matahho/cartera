from actions.dps.models import DPS
from actions.stock_right_dismissals.models import StockRightDismissal


class ReceivableActionVisitor:
    def __init__(self):
        self.share_count = None
        self.amount_per_share = None

    def visit_dps(self, dps: DPS):
        self.share_count, self.amount_per_share = (
            dps.share_count,
            dps.dividend_per_share,
        )

    def visit_stock_right_dismissal(self, stock_right_dismissal: StockRightDismissal):
        self.share_count = stock_right_dismissal.dismissed_volume
        self.amount_per_share = stock_right_dismissal.receivable_amount_per_share

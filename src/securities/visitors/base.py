class SecurityPerformanceVisitorMixin:
    def __init__(self, filter_kwargs):
        self.filter_kwargs = filter_kwargs
        self.cost = 0
        self.volume = 0
        self.sold_volume = 0
        self.sold_value = 0
        self.sold_value_since_first_action = 0
        self.sold_volume_since_first_action = 0
        self.total_spent_since_first_action = 0

from securities.analyzer.strategies.mapping import get_performance_strategy_class


class BaseSecurityAnalyzer:
    repository_class = None

    def __init__(
        self,
        target_datetime,
        security,
        update_snapshot=False,
        rehydrated_at=None,
        calculation_context=None,
    ):
        self.calculation_context = calculation_context
        self._security_performance_strategy = None
        self.target_datetime = target_datetime
        self.security = security
        self.filter_kwargs = self._create_filter_kwargs()
        self.security_performance = None
        self._update_snapshot = update_snapshot
        self.rehydrated_at = rehydrated_at
        if self._update_snapshot and not self.rehydrated_at:
            raise AssertionError('update_snapshot requires rehydrated_at')

    def calculate_all(self):
        if self.security_performance:
            return self.security_performance
        self._prepare_performance_strategy()
        actions = self._security_performance_strategy.get_queryset()
        security_performance_visitor = (
            self._security_performance_strategy.get_performance_visitor()
        )

        for action in actions:
            action.accept(security_performance_visitor)

        self.security_performance = security_performance_visitor.security_performance

        if self.repository_class and self._update_snapshot:
            self.repository_class().save(self, rehydrated_at=self.rehydrated_at)
        return self.security_performance

    def _prepare_performance_strategy(self):
        if not self._security_performance_strategy:
            self._security_performance_strategy = get_performance_strategy_class(
                self.security
            )(
                filter_kwargs=self.filter_kwargs,
                target_datetime=self.target_datetime,
                security=self.security,
                calculation_context=self.calculation_context,
            )

    def _create_filter_kwargs(self):
        raise NotImplementedError

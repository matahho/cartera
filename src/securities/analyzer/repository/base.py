class IPortfolioSecurityAnalyzerRepository:
    def save(self, security_analyzer):
        raise NotImplementedError

    @classmethod
    def _convert_security_analyzer_to_json(cls, security_analyzer):
        raise NotImplementedError

    @classmethod
    def conver_snapshot_document_to_security_performance(
        cls, document_json, security_with_trade_market, portfolio
    ):
        raise NotImplementedError

    def get_all_latest_snapshots_of_a_portfolio(
        self, max_datetime, min_rehydration_datetime, portfolio
    ):
        raise NotImplementedError

    def get_all_snapshots_of_a_portfolio(
        self, max_datetime, min_rehydration_datetime, portfolio
    ):
        raise NotImplementedError

class IPortfolioSecurityAnalyzerRepository:
    def save(self, security_analyzer):
        raise NotImplementedError

    def get_latest_snapshot(
        self, security, max_datetime, min_rehydration_datetime, portfolio
    ):
        raise NotImplementedError

from actions.api.v1.serializers import GeneralPortfolioActionSerializer
from actions.models import BaseAction
from portfolios.api.v1.serializers import PortfolioMinimalSerializer


class GeneralPortfolioManagerActionSerializer(GeneralPortfolioActionSerializer):
    def get_details(self, obj: BaseAction) -> dict:
        details = super().get_details(obj)
        portfolio_data = PortfolioMinimalSerializer(obj.portfolio).data
        details['portfolio'] = portfolio_data
        return details

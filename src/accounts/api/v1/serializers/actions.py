from actions.api.v1.serializers import GeneralPortfolioActionSerializer
from portfolios.api.v1.serializers import PortfolioMinimalSerializer


class GeneralPortfolioManagerActionSerializer(GeneralPortfolioActionSerializer):
    portfolio = PortfolioMinimalSerializer(read_only=True)

    class Meta(GeneralPortfolioActionSerializer.Meta):
        fields = GeneralPortfolioActionSerializer.Meta.fields + ['portfolio']

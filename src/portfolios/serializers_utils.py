class CurrentPortfolioDefault:
    requires_context = True

    def __call__(self, field):
        return field.context['request'].portfolio

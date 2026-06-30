from rest_framework import serializers

from portfolios.serializers_utils import CurrentPortfolioDefault
from securities.models import Security, SecurityFilter

from django.utils.translation import gettext_lazy as _


class SecurityFilterSerializer(serializers.ModelSerializer):
    securities = serializers.SlugRelatedField(
        many=True,
        queryset=Security.objects.all(),
        slug_field='enigma_id',
    )
    portfolio = serializers.HiddenField(default=CurrentPortfolioDefault())
    id = serializers.CharField(source='uuid', read_only=True)

    class Meta:
        model = SecurityFilter
        fields = ['id', 'name', 'securities', 'portfolio']

    def validate(self, attrs):
        if 'securities' in attrs and not attrs['securities']:
            raise serializers.ValidationError(
                {'securities': _('This list may not be empty.')}
            )
        return attrs

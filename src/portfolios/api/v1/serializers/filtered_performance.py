from django.utils import timezone
from rest_framework import serializers
from rest_framework.exceptions import ValidationError
from django.utils.translation import gettext_lazy as _


class FilterPerformanceChartRequestSerializer(serializers.Serializer):
    start_date = serializers.DateField(required=False)
    end_date = serializers.DateField(required=False)
    excluded_security_ids = serializers.ListField(
        child=serializers.CharField(), min_length=1
    )

    def validate(self, data):
        start_date = data.get('start_date')
        end_date = data.get('end_date')
        today = timezone.now().date()
        end_date = min(end_date or today, today)
        if start_date and start_date > today:
            raise ValidationError(
                {'start_date': _('Start date cannot be in the future')}
            )
        if start_date and end_date and (end_date <= start_date):
            raise ValidationError(
                {'end_date': _('End date cannot be before start date')}
            )
        return super().validate(data)

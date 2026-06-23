from rest_framework import serializers


class FilterPerformanceChartRequestSerializer(serializers.Serializer):
    start_date = serializers.DateField(required=False)
    end_date = serializers.DateField(required=False)
    excluded_security_ids = serializers.ListField(
        child=serializers.CharField(), min_length=1
    )

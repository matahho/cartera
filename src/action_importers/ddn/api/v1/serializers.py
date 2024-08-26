from rest_framework import serializers

from action_importers.ddn.models import DDNImportRequest


class DDNImportRequestSerializer(serializers.ModelSerializer):
    class Meta:
        model = DDNImportRequest
        fields = ('created', 'status', 'id')

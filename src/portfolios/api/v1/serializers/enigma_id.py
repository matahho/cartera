from rest_framework import serializers


class EnigmaIDSerializer(serializers.Serializer):
    enigma_id = serializers.IntegerField()

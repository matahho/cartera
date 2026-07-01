import copy
import urllib.request
from pathlib import Path

from confluent_kafka import Consumer
from django.conf import settings

from core.singleton import SingletonMetaClass


class CarteraKafkaConsumer(Consumer, metaclass=SingletonMetaClass):
    CONFIG = {
        'group.id': settings.KAFKA_SECURITY_EVENTS_CONSUMER_GROUP,
        'auto.offset.reset': 'earliest',
        'bootstrap.servers': settings.KAFKA_HOSTS,
        'security.protocol': 'SASL_SSL',
        'sasl.mechanisms': settings.KAFKA_SASL_MECHANISM,
        'sasl.username': settings.KAFKA_USERNAME,
        'sasl.password': settings.KAFKA_PASSWORD,
        'ssl.endpoint.identification.algorithm': 'none',
    }

    def __init__(self, config=None):
        new_config = self._append_ca_location(self.CONFIG)
        super().__init__(new_config)

    def _append_ca_location(self, config):
        new_config = copy.deepcopy(config)
        ca_file_path = self._download_ca()
        new_config['ssl.ca.location'] = ca_file_path
        return new_config

    def _download_ca(self):
        file_name = 'ca-cert.cert'
        with urllib.request.urlopen(settings.KAFKA_HOST_CA_URL) as response, open(
            file_name, 'wb'
        ) as out_file:
            data = response.read()
            out_file.write(data)

        return str(Path(file_name).resolve())

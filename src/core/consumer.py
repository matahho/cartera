from confluent_kafka import Consumer
from django.conf import settings

from core.singleton import SingletonMetaClass


class CarteraKafkaConsumer(Consumer, metaclass=SingletonMetaClass):
    DIVIDENDS_TOPIC = 'dividends'
    CAPITAL_RAISES_TOPIC = 'capitalRaises'

    CONFIG = {
        'bootstrap.servers': settings.KAFKA_HOSTS,
        'group.id': 'cartera-consumer-group',
        'auto.offset.reset': 'earliest',
    }

    def __init__(self, config=None):
        super().__init__(self.CONFIG)

from dataclasses import dataclass, field
from datetime import datetime

from brokers.models import Broker
from securities.models import Security


@dataclass
class SecurityPerBrokerEntry:
    security: Security
    target_datetime: datetime
    total_volume: int
    total_tradable_volume: int
    total_non_tradable_volume: int


@dataclass
class BrokerAssets:
    broker: Broker
    remaining_balance: int = 0
    securities: dict[int, SecurityPerBrokerEntry] = field(default_factory=dict)

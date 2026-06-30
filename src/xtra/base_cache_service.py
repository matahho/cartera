import datetime
import json
from dateutil.rrule import rrule, DAILY
from django.core.cache import cache
from django.utils import timezone

from core.singleton import SingletonMetaClass
from logging import getLogger
from dataclasses import dataclass, asdict, fields
from abc import abstractmethod, ABC, ABCMeta
from typing import Set, Dict

logger = getLogger('django')


class ABCSingletonMeta(SingletonMetaClass, ABCMeta):
    pass


@dataclass
class BaseMarketData:
    date: datetime.date = None

    def to_dict(self) -> dict:
        data = asdict(self)
        data['date'] = self.date.isoformat() if self.date else None
        return data

    @classmethod
    def from_dict(cls, data: dict) -> 'BaseMarketData':
        data = data.copy()
        data['date'] = (
            datetime.date.fromisoformat(data['date']) if 'date' in data else None
        )
        return cls(**data)

    def fill_missing_from(self, other_instance: 'BaseMarketData') -> None:
        """Fill None fields in this instance with corresponding values from another instance,
        excluding the 'date' field."""
        if other_instance is None:
            return
        field_names = [f.name for f in fields(self) if f.name != 'date']
        for field in field_names:
            if getattr(self, field) is None:
                setattr(self, field, getattr(other_instance, field))

    def copy_from(self, other_instance: 'BaseMarketData') -> None:
        """Overwrite fields in this instance with non-None values from another instance, excluding the 'date' field."""
        if other_instance is None:
            return
        field_names = [f.name for f in fields(self) if f.name != 'date']
        for field in field_names:
            if getattr(other_instance, field) is not None:
                setattr(self, field, getattr(other_instance, field))

    def has_none_fields(self) -> bool:
        field_names = [f.name for f in fields(self) if f.name != 'date']
        for field in field_names:
            if getattr(self, field) is None:
                return True
        return False


class BaseMarketDataCacheService(ABC, metaclass=ABCSingletonMeta):
    CACHE_TTL = None
    DELIMITER = ':'
    cache_key_prefix = ''
    data_class = None

    def _get_cache_key(self, date: datetime.date) -> str:
        return '{prefix}{delimiter}{time_stamp}'.format(
            prefix=self.cache_key_prefix,
            delimiter=self.DELIMITER,
            time_stamp=date.strftime('%Y:%m:%d'),
        )

    def get(self, date: datetime.date) -> BaseMarketData | None:
        cache_key = self._get_cache_key(date)
        try:
            data_str = cache.get(cache_key)
        except (ConnectionError, TimeoutError) as e:
            logger.exception(f'Error getting data from cache for key {cache_key}: {e}')
            return None
        if data_str:
            dict_data = json.loads(data_str)
            return self.data_class.from_dict(dict_data)
        return None

    def get_range(
        self, start_date: datetime.date, end_date: datetime.date
    ) -> Dict[datetime.date, BaseMarketData]:
        if start_date > end_date:
            raise ValueError('Start date must be before end date')

        cached_data_dict = {}
        dates = [d.date() for d in rrule(DAILY, dtstart=start_date, until=end_date)]
        cache_keys = [self._get_cache_key(d) for d in dates]

        try:
            raw_data = cache.get_many(cache_keys)
        except (ConnectionError, TimeoutError) as e:
            logger.exception(
                f'Error getting data from cache for {len(cache_keys)} key(s): {e}'
            )
            return cached_data_dict

        for data_str in raw_data.values():
            try:
                dict_data = json.loads(data_str)
                market_data = self.data_class.from_dict(dict_data)
                cached_data_dict[market_data.date] = market_data
            except json.decoder.JSONDecodeError as e:
                logger.exception(f'Invalid JSON in cache data: {e}')

        return cached_data_dict

    def set(self, data: BaseMarketData, timeout: int = None):
        cache_key = self._get_cache_key(data.date)
        timeout = timeout if timeout is not None and timeout > 0 else self.CACHE_TTL
        data_dict = data.to_dict()
        try:
            return cache.set(cache_key, json.dumps(data_dict), timeout=timeout)
        except (ConnectionError, TimeoutError) as e:
            logger.exception(f'Error setting data in cache for key {cache_key}: {e}')
            return False

    def delete(self, date: datetime.date) -> bool:
        cache_key = self._get_cache_key(date)
        try:
            return cache.delete(cache_key)
        except (ConnectionError, TimeoutError) as e:
            logger.exception(f'Error deleting data from cache for key {cache_key}: {e}')
            return False

    def _parse_date_from_cache_key(self, key_str: str) -> datetime.date | None:
        try:
            date_str = key_str.split(self.DELIMITER, 1)[-1]
            date_str = date_str.replace(self.DELIMITER, '-')
            return datetime.date.fromisoformat(date_str)
        except (ValueError, IndexError):
            logger.warning(f'Invalid cache_key format: {key_str}')
            return None

    def get_cached_dates(self) -> Set[datetime.date]:
        search_pattern = f'{self.cache_key_prefix}{self.DELIMITER}*'
        cached_dates = set()
        for key_str in cache.keys(search_pattern):
            date_obj = self._parse_date_from_cache_key(key_str=key_str)
            if date_obj:
                cached_dates.add(date_obj)
        return cached_dates


class BaseMarketDataPopulator(ABC):
    cache_service = None
    data_class = None

    def __init__(self):
        self._cache_service = self.cache_service()

    def populate_data(
        self, from_date: datetime.date = None, to_date: datetime.date = None
    ):
        api_response_data = self._get_data_from_api(
            from_date=from_date, to_date=to_date
        )
        mapped_data = self._get_mapped_data_from_api_response(
            api_response_data=api_response_data
        )
        full_range_mapped_data = self._forward_fill_missing_values(
            mapped_data=mapped_data
        )
        self._delete_obsolete_cache_entries(
            date_range=set(full_range_mapped_data.keys())
        )
        self._populate_cache(mapped_data=full_range_mapped_data)

    @abstractmethod
    def _get_data_from_api(
        self, from_date: datetime.date = None, to_date: datetime.date = None
    ) -> list[dict]:
        raise NotImplementedError('Must be implemented by subclass')

    @abstractmethod
    def _get_mapped_data_from_api_response(self, api_response_data: list) -> dict:
        raise NotImplementedError('Must be implemented by subclass')

    def _forward_fill_missing_values(self, mapped_data: dict) -> dict:
        if not mapped_data:
            return {}

        mapped_data_keys = mapped_data.keys()
        start_date = min(mapped_data_keys)
        end_date = timezone.now().date()

        full_date_range = [
            dt.date() for dt in rrule(DAILY, dtstart=start_date, until=end_date)
        ]

        last_values_object = self.data_class()
        updated_mapped_data = {}

        for date in full_date_range:
            if date in mapped_data:
                current_market_data = mapped_data[date]
                current_market_data.fill_missing_from(other_instance=last_values_object)
                last_values_object.copy_from(current_market_data)
            else:
                current_market_data = self.data_class(date=date)
                current_market_data.fill_missing_from(other_instance=last_values_object)

            updated_mapped_data[date] = current_market_data

        return updated_mapped_data

    def _populate_cache(self, mapped_data: dict):
        for key, data_object in mapped_data.items():
            self._cache_service.set(data=data_object)
        logger.info(
            f'Populated {self._cache_service.__class__.__name__} cache with {len(mapped_data)} entries'
        )

    def _delete_obsolete_cache_entries(self, date_range: set):
        cached_dates = self._cache_service.get_cached_dates()
        obsolete_dates = cached_dates - date_range

        deleted_entries_count = 0
        for date_obj in obsolete_dates:
            if self._cache_service.delete(date_obj):
                deleted_entries_count += 1

        if deleted_entries_count > 0:
            logger.info(
                f'Deleted {deleted_entries_count} obsolete entries from'
                f' {self._cache_service.__class__.__name__}'
            )

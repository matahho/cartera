import datetime
from dateutil.rrule import rrule, DAILY
from abc import ABC
from dataclasses import fields, is_dataclass
from bisect import bisect_left
from xtra.base_cache_service import BaseMarketData


class InvalidMarketIndexTimeFrameError(Exception):
    pass


class BaseMarketDataReturnService(ABC):
    cache_service = None
    data_class = None
    return_data_class = None

    def __init__(self):
        self._cache = self.cache_service()
        self._is_return_data_class_valid()
        assert self.cache_service is not None

    def _is_return_data_class_valid(self):
        """
        Validates that the return_data_class has '_return' fields for each field in the data_class.
        """
        if (not is_dataclass(self.return_data_class)) or (
            not is_dataclass(self.data_class)
        ):
            raise TypeError('return_data_class and data_class must both be dataclasses')

        field_names = [f.name for f in fields(self.data_class) if f.name != 'date']
        for field_name in field_names:
            return_field = f'{field_name}_return'
            assert hasattr(
                self.return_data_class, return_field
            ), f'return_data_class must have field "{return_field}"'
        return True

    def get_return_of_a_period(
        self,
        initial_date: datetime.date,
        slice_start_date: datetime.date,
        slice_end_date: datetime.date,
    ) -> dict:
        if (slice_start_date < initial_date) or (slice_end_date < slice_start_date):
            raise InvalidMarketIndexTimeFrameError

        return_data = {}

        sliced_market_data_dict = self._cache.get_range(
            start_date=initial_date, end_date=slice_end_date
        )

        if not sliced_market_data_dict:
            return return_data

        sorted_dates = sorted(sliced_market_data_dict.keys())

        ref_market_indices = self.data_class()

        for key in sorted_dates:
            cur_market_data = sliced_market_data_dict[key]
            ref_market_indices.fill_missing_from(other_instance=cur_market_data)
            if not ref_market_indices.has_none_fields():
                break

        nearest_date_to_start_date_index = bisect_left(sorted_dates, slice_start_date)
        if nearest_date_to_start_date_index == len(sorted_dates):
            return return_data

        first_slice_date = sorted_dates[nearest_date_to_start_date_index]
        return_data[first_slice_date] = self._calculate_return_of_a_period(
            ref_instance=ref_market_indices,
            cur_instance=sliced_market_data_dict[first_slice_date],
        )

        second_day = slice_start_date + datetime.timedelta(days=1)

        last_known_market_data = ref_market_indices
        for datetime_obj in rrule(DAILY, dtstart=second_day, until=slice_end_date):
            cur_date = datetime_obj.date()
            current_market_data = sliced_market_data_dict.get(
                cur_date, last_known_market_data
            )
            return_data[cur_date] = self._calculate_return_of_a_period(
                ref_instance=ref_market_indices, cur_instance=current_market_data
            )
            if cur_date in sliced_market_data_dict:
                last_known_market_data = sliced_market_data_dict[cur_date]
        return return_data

    def _calculate_return_of_a_period(
        self, ref_instance: BaseMarketData, cur_instance: BaseMarketData
    ):
        return_instance = self.return_data_class(date=cur_instance.date)

        field_names = [f.name for f in fields(self.data_class) if f.name != 'date']
        for field in field_names:
            setattr(
                return_instance,
                f'{field}_return',
                self._calculate_return(
                    initial_value=getattr(ref_instance, field),
                    current_value=getattr(cur_instance, field),
                ),
            )
        return return_instance

    @staticmethod
    def _calculate_return(initial_value, current_value):
        if not initial_value or current_value is None:
            return None
        return (current_value - initial_value) / initial_value

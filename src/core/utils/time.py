import datetime
import zoneinfo
from typing import Union

from django.conf import settings
from django.utils import timezone


def get_timezone_adjusted_max_datetime_of_a_date(
    date: Union[datetime.date, str],
) -> datetime.datetime:
    target_date = date
    if isinstance(date, str):
        target_date = datetime.datetime.strptime(date, settings.DATE_STR_FORMAT)
    target_date = datetime.datetime.combine(target_date, datetime.time.max)
    target_datetime = timezone.make_aware(
        target_date, timezone=zoneinfo.ZoneInfo('Asia/Tehran')
    )
    return target_datetime


def get_timezone_adjusted_min_datetime_of_a_date(
    date: Union[datetime.date, str],
) -> datetime.datetime:
    target_date = date
    if isinstance(date, str):
        target_date = datetime.datetime.strptime(date, settings.DATE_STR_FORMAT)
    target_date = datetime.datetime.combine(target_date, datetime.time.min)
    target_datetime = timezone.make_aware(
        target_date, timezone=zoneinfo.ZoneInfo('Asia/Tehran')
    )
    return target_datetime

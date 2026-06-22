from decimal import Decimal, InvalidOperation

import jdatetime
from django.conf import settings
from django.utils.timezone import make_naive

from core.utils.jalali import jalali_date
from dateutil import parser


def calculate_safe_percent(
    numerator: int | float | Decimal,
    denominator: int | float | Decimal,
    round_decimals=2,
) -> float | None:
    if not denominator or denominator == 0 or not numerator:
        return None
    return round((numerator / denominator) * 100, round_decimals)


def as_percent(number: int | float | Decimal, round_decimals=2):
    if isinstance(number, (int, float, Decimal)):
        return round(number * 100, round_decimals)
    return '-'


def format_percent(number: int | float | Decimal, round_decimals: int = 2) -> str:
    if not isinstance(number, (int, float, Decimal)):
        if round_decimals > 0:
            return f"0.{'0' * round_decimals}%"
        return '0%'
    formatted = f'{number:,.{round_decimals}f}' if round_decimals > 0 else f'{number:,}'
    return f'{formatted}%'


def round_and_format_number(number, round_digits: int = 0) -> str:
    if not isinstance(number, (int, float, Decimal)):
        return '-'
    rounded = round(number, round_digits) if round_digits > 0 else round(number)
    return '{:,}'.format(rounded)


def format_number(number) -> str:
    if not isinstance(number, (int, float, Decimal)):
        return '-'
    return '{:,}'.format(number)


def as_decimal(value) -> Decimal:
    if isinstance(value, (int, float)):
        return Decimal(str(value))

    elif value is None:
        return Decimal(0)

    elif isinstance(value, str):
        cleaned = value.replace(',', '').replace('%', '').strip()
        try:
            return Decimal(cleaned)
        except InvalidOperation:
            return Decimal(0)
    return Decimal(0)


def as_float(value) -> float:
    if isinstance(value, (int, float)):
        return value

    elif value is None:
        return 0.0

    elif isinstance(value, str):
        cleaned = value.replace(',', '').replace('%', '').strip()
        try:
            return float(cleaned)
        except (ValueError, TypeError):
            return 0.0
    return 0.0


def to_title_case(field: str) -> str:
    return ' '.join(word.capitalize() for word in field.split('_'))


def date_str_to_jalali_date_str(datetime_str: str) -> str:
    if not datetime_str:
        return '-'
    try:
        datetime_obj = parser.isoparse(datetime_str) if datetime_str else None
        if jalali_date_str := jalali_date(date=datetime_obj.date(), delimiter='/'):
            return jalali_date_str
    except ValueError:
        return '-'
    return '-'


def safe_jalali_datetime(datetime_str: str) -> str:
    if not datetime_str:
        return '-'
    try:
        datetime_obj = parser.isoparse(datetime_str) if datetime_str else None
        if jalali_datetime_str := jdatetime.datetime.fromgregorian(
            datetime=make_naive(datetime_obj).strftime(
                settings.EXPORT_WATERMARK_DATETIME_FORMAT
            )
        ):
            return jalali_datetime_str
    except ValueError:
        return '-'
    return '-'

import datetime

import jdatetime


def jalali_datetime(datetime_obj: datetime.datetime) -> datetime.datetime:
    return (
        jdatetime.datetime.fromgregorian(datetime=datetime_obj).strftime(
            '%Y-%m-%d %H:%M:%S'
        )
        if datetime_obj
        else None
    )


def jalali_date(date: datetime.date, delimiter='-') -> str | None:
    date_format = f'%Y{delimiter}%m{delimiter}%d'
    return (
        jdatetime.date.fromgregorian(date=date).strftime(date_format) if date else None
    )

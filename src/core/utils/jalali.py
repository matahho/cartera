import datetime

import jdatetime


def jalali_date(date: datetime.date, delimiter='-') -> str | None:
    date_format = f'%Y{delimiter}%m{delimiter}%d'
    return (
        jdatetime.date.fromgregorian(date=date).strftime(date_format) if date else None
    )

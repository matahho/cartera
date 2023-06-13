from jalali_date import datetime2jalali, date2jalali


def jalali_datetime(datetime):
    return datetime2jalali(datetime).strftime('%Y-%m-%d %H:%M:%S') if datetime else None


def jalali_date(date):
    return date2jalali(date).strftime('%Y-%m-%d') if date else None

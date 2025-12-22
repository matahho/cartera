def to_persian_digits(s: str) -> str:
    """Convert ASCII digits to Persian digits."""
    digits_map = str.maketrans('0123456789', '۰۱۲۳۴۵۶۷۸۹')
    return s.translate(digits_map)

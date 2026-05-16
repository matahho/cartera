from rest_framework.exceptions import ValidationError

from django.utils.translation import gettext_lazy as _


class CashbackOverlapError(ValidationError):
    def __init__(self):
        self.message = _('Cashback dates overlaps with an existing one.')
        super().__init__(self.message)


class CashbackInvalidDateIntervalError(ValidationError):
    def __init__(self):
        self.message = _('Invalid date interval.')
        super().__init__(self.message)

from rest_framework.exceptions import ValidationError
from django.utils.translation import gettext_lazy as _


class InvalidDateFormatError(ValidationError):
    default_detail = _('Date must be in YYYY-MM-DD format.')

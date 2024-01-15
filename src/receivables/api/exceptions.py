from django.utils.translation import gettext_lazy as _
from rest_framework.exceptions import ValidationError


class AlreadyCheckedOutError(ValidationError):
    default_detail = _('Requested receivable has been checked out before')
    default_code = 'already checked out'

from django.utils.translation import gettext_lazy as _
from rest_framework import status
from rest_framework.exceptions import ValidationError


class InvalidIndustryException(Exception):
    pass


class InvalidSecurityTypeError(Exception):
    pass


class InvalidFundTypeError(Exception):
    pass


class InvalidActionTypeForTargetSecurity(Exception):
    pass


class SnapshotSavedError(Exception):
    pass


class CommissionDoesNotExists(Exception):
    def __init__(self, commission_combination):
        super().__init__()
        self.combination = commission_combination


class NegativeTradeValue(Exception):
    pass


class NotStockRightSecurityError(ValidationError):
    default_detail = _('Provided security is not type of a stock right security')
    default_code = 'not a stock right security'


class InvalidSecurityIDError(ValidationError):
    default_detail = _('Security with given ID does not exists')
    default_code = 'security does not exists'
    status_code = status.HTTP_404_NOT_FOUND


class OriginalSecurityDoesNotExistsError(Exception):
    pass


class NotTradeError(Exception):
    pass


class MissingYesterdayPriceError(Exception):
    pass

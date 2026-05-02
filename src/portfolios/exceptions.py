from django.utils.translation import gettext_lazy as _
from rest_framework.exceptions import ValidationError


class ModelNotEditableError(Exception):
    pass


class PortfolioFiscalYearOverlapError(ValidationError):
    def __init__(self):
        self.message = _('Fiscal year overlaps with an existing fiscal year.')
        super().__init__(self.message)


class PortfolioFiscalYearInvalidDateError(ValidationError):
    pass

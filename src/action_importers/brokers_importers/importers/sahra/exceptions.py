from django.utils.translation import gettext_lazy as _

from action_importers.exceptions import ImporterRowError


class SahraRowDescriptionError(ImporterRowError):
    def __init__(self):
        self.message = _('Invalid description string.')
        super().__init__(self.message)


class SahraRowTotalValueError(ImporterRowError):
    def __init__(self):
        self.message = _('Invalid debtor or creditor amount.')
        super().__init__(self.message)


class SahraImporterRowDateStrError(ImporterRowError):
    default_message = _('Invalid date string. Date should be in YYYY/MM/DD format.')

    def __init__(self, message=default_message):
        super().__init__(message)

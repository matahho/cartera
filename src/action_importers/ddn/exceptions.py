from django.utils.translation import gettext_lazy as _

from action_importers.ddn.models import DDNImportRequest


class DDNException(Exception):
    def __init__(self, *args, **kwargs):
        super().__init__(*args)


class DDNRowExceptionWrapper(Exception):
    MESSAGE_PREFIX = _('Error in row')

    def __init__(self, ddn_exception, row_number):
        self.message = self.MESSAGE_PREFIX + _(
            ' {row_number}: {ddn_exception}'.format(
                row_number=row_number, ddn_exception=str(ddn_exception)
            )
        )
        super().__init__(self.message)


class DDNSecurityError(DDNException):
    def __init__(self, symbol, symbol_12chars):
        self.symbol = symbol
        self.symbol_12chars = symbol_12chars
        if self.symbol_12chars:
            self.message = _(
                'Invalid security symbol {symbol} or {symbol_12chars}.'.format(
                    symbol=self.symbol, symbol_12chars=self.symbol_12chars
                )
            )
        else:
            self.message = _(
                'Invalid security symbol {symbol}.'.format(symbol=self.symbol)
            )

        super().__init__(self.message)


class DDNTradeTypeError(DDNException):
    def __init__(self):
        self.message = _('Invalid action type.')
        super().__init__(self.message)


class DDNDateStrError(DDNException):
    def __init__(self):
        self.message = _('Invalid date string.')
        super().__init__(self.message)


class DDNCellTypeError(DDNException):
    def __init__(self, expected_type, actual_type):
        self.expected = expected_type
        self.actual_type = actual_type
        self.message = _(
            'Invalid cell type.expected {expected}, got {actual_type}.'.format(
                expected=self.expected, actual_type=self.actual_type
            )
        )
        super().__init__(self.message)


class DDNTemplateError(DDNException):
    def __init__(self, expected, actual):
        self.actual = actual
        self.expected = expected
        self.message = _(
            'Invalid column title {actual} ,Expected title {expected}.'.format(
                actual=self.actual, expected=self.expected
            )
        )
        super().__init__(self.message)


class DuplicateImportRequestError(DDNException):
    def __init__(self, ddn_import_request: DDNImportRequest):
        self.ddn_import_request = ddn_import_request
        self.message = _(
            'Duplicate import request for {ddn_import_request_id} '.format(
                ddn_import_request_id=self.ddn_import_request.id
            )
        )
        super().__init__(self.message)


class DDNUnknownError(Exception):
    pass


class CoreAPIError(DDNException):
    def __init__(self, api_exception):
        self.message = _('Enigma-Core API Error.')
        self.message += api_exception
        super().__init__(self.message)

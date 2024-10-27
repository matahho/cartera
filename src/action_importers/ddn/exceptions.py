from action_importers.ddn.models import DDNImportRequest

from django.utils.translation import gettext_lazy as _


class DDNRowError(Exception):
    def __init__(self, *args, **kwargs):
        super().__init__(*args)


class DDNRowErrorWrapper(Exception):
    MESSAGE_PREFIX = _('Error in row')

    def __init__(self, ddn_exception, row_number):
        self.message = self.MESSAGE_PREFIX + ' {row_number}: {ddn_exception}'.format(
            row_number=row_number, ddn_exception=str(ddn_exception)
        )
        super().__init__(self.message)


class DDNRowSecurityError(DDNRowError):
    def __init__(self, symbol, symbol_12chars):
        self.symbol = symbol
        self.symbol_12chars = symbol_12chars
        if self.symbol_12chars:
            self.message = _(
                'Invalid security symbol {symbol} or {symbol_12chars}.'
            ).format(symbol=self.symbol, symbol_12chars=self.symbol_12chars)
        else:
            self.message = _('Invalid security symbol {symbol}.').format(
                symbol=self.symbol
            )

        super().__init__(self.message)


class DDNRowTradeTypeError(DDNRowError):
    def __init__(self):
        self.message = _('Invalid action type.')
        super().__init__(self.message)


class DDNRowDateStrError(DDNRowError):
    def __init__(self):
        self.message = _('Invalid date string.')
        super().__init__(self.message)


class DDNRowCellTypeError(DDNRowError):
    def __init__(self, expected_type, actual_type, column_title):
        self.expected = expected_type
        self.actual_type = actual_type
        self.column_title = column_title
        self.message = _(
            'Invalid cell type. Expected {expected}, got {actual_type} in {column_title} column.'
        ).format(
            expected=self.expected,
            actual_type=self.actual_type,
            column_title=self.column_title,
        )
        super().__init__(self.message)


class DDNTemplateError(Exception):
    def __init__(self, expected, actual):
        self.actual = actual
        self.expected = expected
        self.message = _(
            'Invalid column title {actual} ,Expected title {expected}.'
        ).format(actual=self.actual, expected=self.expected)
        super().__init__(self.message)


class DuplicateImportRequestError(Exception):
    def __init__(self, ddn_import_request: DDNImportRequest):
        self.ddn_import_request = ddn_import_request
        self.message = _(
            'Duplicate import request for {ddn_import_request_id} '
        ).format(ddn_import_request_id=self.ddn_import_request.id)
        super().__init__(self.message)


class DDNUnknownError(Exception):
    pass


class DDNCoreAPIError(Exception):
    def __init__(self):
        self.message = _('Enigma-Core API Error.')
        super().__init__(self.message)

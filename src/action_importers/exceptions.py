from django.utils.translation import gettext_lazy as _


class ImporterRowError(Exception):
    def __init__(self, *args, **kwargs):
        super().__init__(*args)


class ImporterRowErrorWrapper(Exception):
    MESSAGE_PREFIX = _('Error in row')

    def __init__(self, importer_exception, row_number):
        self.message = (
            self.MESSAGE_PREFIX
            + ' {row_number}: {importer_exception}'.format(
                row_number=row_number, importer_exception=str(importer_exception)
            )
        )
        super().__init__(self.message)


class ImporterRowSecurityError(ImporterRowError):
    def __init__(self, symbol, symbol_12chars=None):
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


class DDNRowTradeTypeError(ImporterRowError):
    def __init__(self):
        self.message = _('Invalid action type.')
        super().__init__(self.message)


class DaraInvalidTotalPaidError(ImporterRowError):
    def __init__(self):
        self.message = _('Invalid total paid.')
        super().__init__(self.message)


class DaraInvalidSecurityDepositVolumeError(ImporterRowError):
    def __init__(self):
        self.message = _('Invalid security deposit volume.')
        super().__init__(self.message)


class ImporterRowDateStrError(ImporterRowError):
    def __init__(self):
        self.message = _('Invalid date string.')
        super().__init__(self.message)


class ImporterRowCellTypeError(ImporterRowError):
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


class ImporterTemplateError(Exception):
    def __init__(self, expected, actual):
        self.actual = actual
        self.expected = expected
        self.message = _(
            'Invalid column title {actual} ,Expected title {expected}.'
        ).format(actual=self.actual, expected=self.expected)
        super().__init__(self.message)


class DuplicateImportRequestError(Exception):
    def __init__(self, import_request):
        self.import_request = import_request
        self.message = _('Duplicate import request for {import_request_uuid}').format(
            import_request_uuid=self.import_request.uuid
        )
        super().__init__(self.message)


class ImporterUnknownError(Exception):
    pass


class ImporterCoreAPIError(Exception):
    def __init__(self):
        self.message = _('Enigma-Core API Error.')
        super().__init__(self.message)


class DDNRowDuplicationWarning(ImporterRowError):
    def __init__(self, csd_transaction_id):
        self.message = _(
            'Duplicate Action Found Based On CSD Transaction ID: {csd_transaction_id}.'
        ).format(csd_transaction_id=csd_transaction_id)
        super().__init__(self.message)

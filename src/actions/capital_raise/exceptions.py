class CapitalRaiseInvalidDataError(Exception):
    pass


class CapitalRaiseWithInvalidRaiseAmountError(CapitalRaiseInvalidDataError):
    pass


class CapitalRaiseWithInvalidCapitalBeforeRaiseError(CapitalRaiseInvalidDataError):
    pass

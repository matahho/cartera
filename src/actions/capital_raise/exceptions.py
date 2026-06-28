class CapitalRaiseInvalidDataError(Exception):
    pass


class CapitalRaiseWithInvalidRaiseAmountError(CapitalRaiseInvalidDataError):
    pass


class ZeroSumRaiseAmount(Exception):
    pass


class CapitalRaiseWithInvalidCapitalBeforeRaiseError(CapitalRaiseInvalidDataError):
    pass


class CapitalRaiseAlreadyExistsError(Exception):
    pass


class CapitalRaiseRegistrationAlreadyExistsError(Exception):
    pass

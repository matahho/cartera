import re
from typing import List, Tuple, TypedDict

from action_importers.exceptions import ImporterRowErrorWrapper


class RowErrorDict(TypedDict):
    row: int | None
    message: str


def _get_parsed_errors(error_msg: str) -> List[RowErrorDict]:
    error_strs = error_msg.splitlines()
    errors = []
    for error in error_strs:
        if is_row_error(error):
            row, message = parse_row_error(error)
            errors.append(RowErrorDict(row=row, message=message))
        else:
            errors.append(RowErrorDict(row=None, message=error))
    return errors


def is_row_error(error: str) -> bool:
    return error.startswith(str(ImporterRowErrorWrapper.MESSAGE_PREFIX))


def parse_row_error(row_error: str) -> Tuple[int | None, str]:
    try:
        row_str, message = row_error.split(':')
    except ValueError:
        return None, row_error.strip()
    try:
        row = re.findall(r'\d+', row_str)[0]
        return row, message.strip()
    except IndexError:
        return None, row_error.strip()

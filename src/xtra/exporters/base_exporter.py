from abc import ABC, abstractmethod
from typing import Callable, Any
from dataclasses import dataclass
from django.utils.translation import gettext


@dataclass
class Column:
    name: str
    verbose_name: str
    getter: Callable[[Any], Any]
    formatter: Callable[[Any], Any] | None = None
    summable: bool = False


class BaseExporter(ABC):
    """
    Abstract base for exporters. Subclasses must define 'columns' as a list of Column instances.
    Handles dynamic titles, namedtuple rows, and extra params via dataclass.
    """

    def __init__(self, serialized_data, title, *args, **kwargs):
        self.serialized_data = serialized_data
        self.title = title

    @abstractmethod
    def get_columns(self) -> list[Column]:
        raise NotImplementedError

    def get_headers(self):
        return tuple(col.verbose_name for col in self.get_columns())

    def get_title(self) -> str:
        assert self.title is not None
        return self.title

    def _get_formatted_cell(self, row: dict, col: Column) -> Any:
        value = col.getter(row)
        return col.formatter(value) if col.formatter else value

    def _get_formatted_row(self, row: dict) -> list[Any]:
        return [self._get_formatted_cell(row, col) for col in self.get_columns()]

    def get_formatted_data(self):
        return [self._get_formatted_row(row) for row in self.serialized_data]

    def get_total_row(self) -> list | None:
        """
        Returns a NamedTuple representing the total/summary row.
        Defaults to None if the formatter doesn't support summaries.
        """
        columns = self.get_columns()
        summable_columns = [col for col in columns if col.summable]
        if not summable_columns:
            return None

        total_values = {col.name: 0 for col in summable_columns}

        for data_row in self.serialized_data:
            for col in summable_columns:
                value = col.getter(data_row)
                total_values[col.name] += value if value is not None else 0

        for col in summable_columns:
            if col.formatter:
                total_values[col.name] = col.formatter(total_values[col.name])

        full_total_values = [total_values.get(col.name, ' ') for col in columns]

        if columns:
            full_total_values[0] = gettext('Total')
        return full_total_values

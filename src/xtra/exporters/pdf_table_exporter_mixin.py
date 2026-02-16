from xtra.exporters.base_exporter import BaseExporter


class PDFTableExportMixin(BaseExporter):
    table_title = None

    def _get_table_title(self):
        assert self.table_title is not None
        return self.table_title

    def get_context(self) -> dict:
        context = {
            'headers': self.get_headers(),
            'data': self.get_formatted_data(),
            'table_title': self._get_table_title(),
            'title': self.get_title(),
        }
        if total_row := self.get_total_row():
            context['total_row'] = tuple(total_row)

        return context

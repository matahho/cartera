class PDFTableExportMixin:
    def _get_headers(self) -> list:
        raise NotImplementedError

    def _get_formatted_row(self, data_row):
        raise NotImplementedError

    def _get_formatted_data(self):
        return [self._get_formatted_row(row) for row in self._data]

    def _get_table_title(self):
        return self.table_title

    def get_context(self) -> dict:
        formatted_data = self._get_formatted_data()
        return {
            'headers': self._get_headers(),
            'data': formatted_data,
            'table_title': self._get_table_title(),
            'title': self.get_title(),
            'base_url': self.get_base_url(),
        }

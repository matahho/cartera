import io
from openpyxl.workbook import Workbook
from openpyxl.worksheet.worksheet import Worksheet
from xtra.exporters.base_excel_exporter import BaseExcelExporter
from django.utils.translation import gettext as _


class PortfolioFullExcelExporter:
    def __init__(self, excel_exporters):
        self.excel_exporters = excel_exporters

    def generate_excel(self):
        output = io.BytesIO()
        workbook = Workbook()

        for sheet_name, excel_exporter in self.excel_exporters:
            new_worksheet = workbook.create_sheet(title=_(sheet_name))
            self._populate_sheet(new_worksheet, excel_exporter)

        if 'Sheet' in workbook.sheetnames:
            del workbook['Sheet']

        workbook.save(output)
        output.seek(0)
        return output

    def _populate_sheet(self, worksheet: Worksheet, exporter: BaseExcelExporter):
        offset = 2

        worksheet.sheet_view.rightToLeft = True

        for offset_index in range(offset):
            worksheet.append([])

        data_row_count = 0
        for formatted_row in exporter.get_formatted_data():
            worksheet.append(formatted_row)
            data_row_count += 1

        current_row_index = offset + data_row_count
        if summary_row := exporter.get_total_row():
            worksheet.append(summary_row)
            current_row_index += 1
            exporter._style_total_row(worksheet, current_row_index)

        exporter._insert_timestamp_row(worksheet, current_row_index)

        exporter._setup_template(worksheet)

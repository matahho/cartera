import io
from string import ascii_uppercase as auc

import jdatetime
from django.conf import settings
from django.utils import timezone
from django.utils.timezone import make_naive
from openpyxl.styles import Font
from openpyxl.styles.alignment import Alignment
from openpyxl.styles.fills import PatternFill
from openpyxl.worksheet.worksheet import Worksheet
from openpyxl.workbook import Workbook

from xtra.exporters.base_exporter import BaseExporter


class BaseExcelExporter(BaseExporter):
    def generate_excel(self):
        offset = 2

        output = io.BytesIO()
        workbook = Workbook()

        worksheet = workbook.active
        worksheet.sheet_view.rightToLeft = True

        for _ in range(offset):
            worksheet.append([])

        data_row_count = 0
        for formatted_row in self.get_formatted_data():
            worksheet.append(formatted_row)
            data_row_count += 1

        current_row_index = offset + data_row_count
        if summary_row := self.get_total_row():
            worksheet.append(summary_row)
            current_row_index += 1
            self._style_total_row(worksheet, current_row_index)

        self._insert_timestamp_row(worksheet, current_row_index)

        self._setup_template(worksheet)

        workbook.save(output)
        output.seek(0)
        return output

    def _insert_timestamp_row(self, worksheet: Worksheet, row_index: int):
        jalali_timestamp_offset = 3
        jalali_timestamp_index = jalali_timestamp_offset + row_index + 1
        for _ in range(jalali_timestamp_offset):
            worksheet.append([])
        jalali_timestamp = jdatetime.datetime.fromgregorian(
            datetime=make_naive(timezone.now())
        ).strftime(settings.EXPORT_WATERMARK_DATETIME_FORMAT)
        worksheet.append(['زمان گزارش', f'{jalali_timestamp}'])

        gray_fill = PatternFill(
            start_color='E8E8E8', end_color='E8E8E8', fill_type='solid'
        )
        for col in range(1, len(self.get_headers()) + 1):
            cell = worksheet.cell(row=jalali_timestamp_index, column=col)
            cell.fill = gray_fill

    def _style_total_row(self, worksheet: Worksheet, row_index: int):
        green_fill = PatternFill(
            start_color='6FA1FF', end_color='6FA1FF', fill_type='solid'
        )
        for col in range(1, worksheet.max_column + 1):
            cell = worksheet.cell(row=row_index, column=col)
            cell.fill = green_fill

    def _setup_title(self, worksheet: Worksheet):
        worksheet.merge_cells(
            range_string=None,
            start_column=1,
            end_column=len(self.get_headers()),
            start_row=1,
            end_row=1,
        )
        worksheet.cell(1, 1, self.get_title())

    def _setup_headers(self, worksheet: Worksheet):
        for col, header in enumerate(self.get_headers()):
            worksheet.cell(column=col + 1, row=2, value=header)

    def _setup_template(self, worksheet: Worksheet):
        self._setup_title(worksheet)
        self._setup_headers(worksheet)
        self._adjust_columns_width(worksheet)
        self._set_number_style(worksheet)
        self._set_header_background_color(worksheet)

    def _set_number_style(self, worksheet):
        vaziri_font = Font(name='Vaziri')
        for row in range(1, worksheet.max_row + 1):
            for col in range(1, worksheet.max_column + 1):
                cell = worksheet.cell(row, col)
                cell.alignment = Alignment(horizontal='center', vertical='center')
                cell.number_format = '#0.####;(#0.####);0.0;@'
                cell.font = vaziri_font

    def _adjust_columns_width(self, worksheet: Worksheet):
        for col in range(1, worksheet.max_column + 1):
            max_length = 0
            column = auc[col - 1]

            for row in range(2, worksheet.max_row + 1):
                cell = worksheet.cell(row, col)
                if cell.value:
                    max_length = max(max_length, len(str(cell.value)))

            worksheet.column_dimensions[column].width = max_length + 2

    def _set_header_background_color(self, worksheet: Worksheet):
        green_fill = PatternFill(
            start_color='6FA1FF', end_color='6FA1FF', fill_type='solid'
        )
        for row in range(1, 3):
            for col in range(1, worksheet.max_column + 1):
                cell = worksheet.cell(row, col)
                cell.fill = green_fill

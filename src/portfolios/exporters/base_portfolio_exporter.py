import datetime
import io
from string import ascii_uppercase as auc
from openpyxl.styles import Font
from openpyxl.styles.alignment import Alignment
from openpyxl.styles.fills import PatternFill
from openpyxl.worksheet.worksheet import Worksheet
from django.utils import timezone
from openpyxl.workbook import Workbook
from portfolios.models import Portfolio


class BasePortfolioExcelExporter:
    serializer_class = None
    title = None
    headers = None

    def __init__(self, portfolio: Portfolio, start_date=None, end_date=None, **kwargs):
        self.portfolio = portfolio
        self.start_date = start_date or timezone.now().date() - datetime.timedelta(
            days=365
        )
        self.end_date = end_date or timezone.now().date()

    def get_queryset(self):
        raise NotImplementedError

    def get_serializer(self, *args, **kwargs):
        assert self.serializer_class is not None
        serializer_class = self.serializer_class
        return serializer_class(*args, **kwargs)

    def get_data(self):
        queryset = self.get_queryset()
        serializer = self.get_serializer(queryset, many=True)
        return serializer.data

    def _get_row_data_for_worksheet(self, data):
        raise NotImplementedError

    def generate_excel(self):
        data = self.get_data()

        output = io.BytesIO()
        workbook = Workbook()

        worksheet = workbook.active
        worksheet.sheet_view.rightToLeft = True

        for row in data:
            worksheet.append(self._get_row_data_for_worksheet(row))
        self._setup_template(worksheet)

        workbook.save(output)
        output.seek(0)
        file_path = '/tmp/receivables_export.xlsx'
        with open(file_path, 'wb') as f:
            f.write(output.getvalue())

        return output

    def get_title(self):
        assert self.title is not None
        return self.title

    def get_headers(self):
        assert self.headers is not None
        return self.headers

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

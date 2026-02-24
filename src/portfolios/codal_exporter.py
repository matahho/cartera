import io
from string import ascii_uppercase as auc

from django.conf import settings
from django.db.models import Sum
from openpyxl import Workbook
from openpyxl.styles import Alignment, Border, Side

from core.utils.jalali import jalali_date
from core.utils.time import get_timezone_adjusted_max_datetime_of_a_date
from securities.price_v2 import Price
from securities.analyzer.concrete_analyzers import PortfolioSecurityAnalyzer
from securities.models import SecurityChange, Security
from securities.models.security import SecurityTypeChoices
from securities.security_aggregation import SecurityAggregation
from securities.utils import get_market_data_of_securities_for_a_date_from_core


class PortfolioCodalReportGenerator:
    security_change_queryset = SecurityChange.objects.exclude(
        security__security_type__in=[
            SecurityTypeChoices.OUT_OF_EXCHANGE_FUND,
            SecurityTypeChoices.OUT_OF_EXCHANGE_STOCK,
        ]
    )

    def __init__(self, portfolio, start_date, end_date):
        self.portfolio = portfolio
        self.start_date = start_date
        self.end_date = end_date

    def _get_security_data_row_for_worksheet(self, security_data):
        return [
            security_data['security_name'],
            security_data['end_capital'],
            security_data['security_nominal_price'],
            security_data['start_share_counts'],
            security_data['start_cost'],
            security_data['start_value'],
            (security_data['end_share_counts'] or 0)
            - (security_data['start_share_counts'] or 0),
            (security_data['end_cost'] or 0) - (security_data['start_cost'] or 0),
            (security_data['end_value'] or 0) - (security_data['start_value'] or 0),
            security_data['ownership_percentage'],
            security_data['end_cost'],
            security_data['end_value'],
            security_data['end_break_even_price'],
            security_data['end_price'],
            (security_data['end_value'] or 0) - (security_data['end_cost'] or 0),
        ]

    def generate_excel(self):
        data = self.get_securities_data()

        output = io.BytesIO()
        workbook = Workbook()

        worksheet = workbook.active
        worksheet.sheet_view.rightToLeft = True

        self._setup_template(worksheet)

        for item in data:
            worksheet.append(self._get_security_data_row_for_worksheet(item))

        self._set_columns_width(worksheet)
        self._set_number_style(worksheet)
        self._set_borders(worksheet)

        workbook.save(output)
        output.seek(0)

        return output

    def get_securities_data(self):
        price = Price()
        start_datetime = get_timezone_adjusted_max_datetime_of_a_date(
            self.start_date.strftime(settings.DATE_STR_FORMAT)
        )
        end_datetime = get_timezone_adjusted_max_datetime_of_a_date(
            self.end_date.strftime(settings.DATE_STR_FORMAT)
        )
        owned_securities = self.get_owned_securities_in_interval()
        security_map = {security.enigma_id: security for security in owned_securities}
        securities_market_data = get_market_data_of_securities_for_a_date_from_core(
            owned_securities, end_datetime.date()
        )
        securities_data = []
        for security_id, market_data in securities_market_data.items():
            security = security_map[security_id]
            start_analyzer = PortfolioSecurityAnalyzer(
                target_datetime=start_datetime,
                security=security,
                portfolio=self.portfolio,
            )
            start_analyzer.calculate_all()
            end_analyzer = PortfolioSecurityAnalyzer(
                target_datetime=end_datetime,
                security=security,
                portfolio=self.portfolio,
            )
            end_analyzer.calculate_all()
            start_shares_count = (
                SecurityAggregation.get_total_shares_count_of_a_security(
                    security,
                    {
                        'datetime__lte': start_datetime,
                        'portfolio': self.portfolio,
                    },
                )
            )

            end_shares_count = SecurityAggregation.get_total_shares_count_of_a_security(
                security,
                {
                    'datetime__lte': end_datetime,
                    'portfolio': self.portfolio,
                },
            )

            end_capital = market_data.get('shares_count')
            data = {
                'security_name': str(security),
                'security_nominal_price': Security.SECURITY_NOMINAL_PRICE,
                'start_share_counts': start_shares_count,
                'start_cost': start_analyzer.security_performance.cost,
                'end_share_counts': end_shares_count,
                'end_cost': end_analyzer.security_performance.cost,
                'ownership_percentage': (
                    end_shares_count / end_capital
                    if end_capital and end_capital > 0
                    else 0
                ),
                'start_value': start_shares_count
                * (
                    price.get_price_of_security_for_a_date(
                        security_enigma_id=security.enigma_id,
                        date=start_datetime.date(),
                    )
                    or 0
                ),
                'end_value': end_shares_count
                * (
                    price.get_price_of_security_for_a_date(
                        security_enigma_id=security.enigma_id, date=end_datetime.date()
                    )
                    or 0
                ),
                'end_capital': end_capital,
                'end_price': (
                    price.get_price_of_security_for_a_date(
                        security_enigma_id=security.enigma_id, date=end_datetime.date()
                    )
                    or 0
                ),
                'end_break_even_price': (
                    end_analyzer.security_performance.cost / end_shares_count
                    if end_shares_count > 0
                    else 0
                ),
            }
            securities_data.append(data)
        return securities_data

    def get_owned_securities_in_interval(self):
        start_datetime = get_timezone_adjusted_max_datetime_of_a_date(
            self.start_date.strftime(settings.DATE_STR_FORMAT)
        )
        end_datetime = get_timezone_adjusted_max_datetime_of_a_date(
            self.end_date.strftime(settings.DATE_STR_FORMAT)
        )
        start_owned_security_ids = list(
            self.security_change_queryset.filter(
                datetime__lte=start_datetime,
                portfolio=self.portfolio,
            )
            .values('security')
            .order_by('security_id')
            .annotate(total=Sum('volume_change'))
            .filter(total__gt=0)
            .values_list('security', flat=True)
        )
        end_owned_security_ids = list(
            self.security_change_queryset.filter(
                datetime__lte=end_datetime,
                portfolio=self.portfolio,
            )
            .values('security')
            .order_by('security_id')
            .annotate(total=Sum('volume_change'))
            .filter(total__gt=0)
            .values_list('security', flat=True)
        )
        return Security.objects.filter(
            id__in=start_owned_security_ids + end_owned_security_ids
        )

    def _setup_template(self, worksheet):
        worksheet.merge_cells('A1:C1')
        worksheet.cell(1, 4, jalali_date(self.start_date))

        worksheet.merge_cells('D1:F1')

        worksheet.merge_cells('G1:I1')
        worksheet.cell(1, 7, 'تغییرات طی دوره')

        worksheet.merge_cells('J1:O1')
        worksheet.cell(1, 10, jalali_date(self.end_date))

        worksheet.merge_cells('A2:A3')
        worksheet.cell(2, 1, 'نام شرکت')

        worksheet.merge_cells('B2:B3')
        worksheet.cell(2, 2, 'سرمایه')

        worksheet.merge_cells('C2:C3')
        worksheet.cell(2, 3, 'ارزش اسمی هر سهم')

        worksheet.merge_cells('D2:D3')
        worksheet.cell(2, 4, 'تعداد سهام')

        worksheet.merge_cells('E2:E3')
        worksheet.cell(2, 5, 'بهای تمام شده')

        worksheet.merge_cells('F2:F3')
        worksheet.cell(2, 6, 'ارزش بازار')

        worksheet.merge_cells('G2:G3')
        worksheet.cell(2, 7, 'تعداد سهام')

        worksheet.merge_cells('H2:H3')
        worksheet.cell(2, 8, 'بهای تمام شده')

        worksheet.merge_cells('I2:I3')
        worksheet.cell(2, 9, 'ارزش بازار')

        worksheet.merge_cells('J2:J3')
        worksheet.cell(2, 10, 'درصد مالکیت')

        worksheet.merge_cells('K2:K3')
        worksheet.cell(2, 11, 'بهای تمام شده')

        worksheet.merge_cells('L2:L3')
        worksheet.cell(2, 12, 'ارزش بازار')

        worksheet.merge_cells('M2:M3')
        worksheet.cell(2, 13, 'بهای تمام شده هر سهم')

        worksheet.merge_cells('N2:N3')
        worksheet.cell(2, 14, 'ارزش هر سهم')

        worksheet.merge_cells('O2:O3')
        worksheet.cell(2, 15, 'افزایش(کاهش)')

        worksheet._current_row = 3

    def _set_borders(self, worksheet):
        def style_column(ws, column_number):
            for row in range(1, 100):
                cell = ws.cell(row, column_number)
                cell.border = Border(right=Side(border_style='thick', color='00000000'))

        style_column(worksheet, 3)
        style_column(worksheet, 6)
        style_column(worksheet, 9)
        style_column(worksheet, 15)

    def _set_number_style(self, worksheet):
        for row in range(1, worksheet.max_row + 1):
            for col in range(1, worksheet.max_column + 1):
                cell = worksheet.cell(row, col)
                cell.alignment = Alignment(horizontal='center', vertical='center')
                cell.number_format = '#0.####;(#0.####);0.0;@'

    def _set_columns_width(self, worksheet):
        for letter in auc[: auc.index('O') + 1]:
            worksheet.column_dimensions[letter].width = 15
        worksheet.column_dimensions['A'].width = 35
        worksheet.column_dimensions['B'].width = 25
        worksheet.column_dimensions['E'].width = 25
        worksheet.column_dimensions['F'].width = 25
        worksheet.column_dimensions['I'].width = 25
        worksheet.column_dimensions['L'].width = 25
        worksheet.column_dimensions['K'].width = 25
        worksheet.column_dimensions['O'].width = 25

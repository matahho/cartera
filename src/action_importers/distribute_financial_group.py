import datetime
from copy import copy
from functools import cache
from pathlib import Path
from tempfile import mkdtemp

from jdatetime import date as jdate
from jdatetime import datetime as jdatetime
from openpyxl import Workbook, load_workbook
from openpyxl.cell import WriteOnlyCell

from action_importers.base_excel_importer import _CSDSecurityResolver
from action_importers.ddn.excel_importer import DDNExcelImporter
from securities.models.security import OPTION_TYPES, SecurityTypeChoices

PORTFOLIO_NAMES = {
    'long-term': 'پرتفوی بلند مدت-گروه مالی شهر',
    'short-term': 'پرتفوی کوتاه مدت-گروه مالی شهر',
    'arbitrage': 'پرتفوی آربیتراژی-گروه مالی شهر',
}


def _normalize(value):
    return (
        str(value or '')
        .replace('\u200c', '')
        .replace(' ', '')
        .replace('ي', 'ی')
        .replace('ك', 'ک')
    )


def _to_jalali_date(value):
    if isinstance(value, jdate):
        return value
    if isinstance(value, datetime.datetime):
        value = value.date()
    if isinstance(value, datetime.date):
        return jdate.fromgregorian(date=value)
    return jdatetime.strptime(str(value), '%Y/%m/%d').date()


@cache
def _resolve_security(security_resolver, symbol, symbol_12chars):
    security, _ = security_resolver.get_security_by_symbol_12chars(symbol_12chars)
    if not security:
        security, _ = security_resolver.get_security_by_symbol(symbol)
    if not security:
        raise ValueError(f'Unknown security: {symbol} ({symbol_12chars})')
    return security


def _resolve_row_security(row, security_resolver):
    values = tuple(cell.value for cell in row)
    return _resolve_security(security_resolver, values[3], values[4])


# -------- 3nd Portfolio --------
ARBITRAGE_STOCKS = {'طعام', 'وبملت', 'خودرو'}
ARBITRAGE_STOCKS_START_DATE = jdate(1405, 4, 16)
PASARGAD_FUND_START_DATE = jdate(1405, 2, 1)
PAD_START_DATE = jdate(1404, 7, 1)
PAD_END_DATE = jdate(1404, 12, 29)
FUND_TYPES = {
    SecurityTypeChoices.FUND,
    SecurityTypeChoices.OUT_OF_EXCHANGE_FUND,
}


def is_arbitrage(row, security_resolver):
    values = tuple(cell.value for cell in row)
    security = _resolve_row_security(row, security_resolver)
    trade_date = _to_jalali_date(values[5])
    broker_name = _normalize(values[10])
    security_symbol = _normalize(security.symbol)
    security_name = _normalize(security.name)

    if security.security_type in OPTION_TYPES:
        return True
    if security_symbol == 'اعتماد' or 'اعتمادآفرین پارسیان' in security_name:
        return True
    if (
        security_symbol in ARBITRAGE_STOCKS
        and trade_date is not None
        and trade_date >= ARBITRAGE_STOCKS_START_DATE
        and 'پارسیان' in broker_name
    ):
        return True
    if (
        security.security_type in FUND_TYPES
        and (security_symbol == 'پاسارگاد' or 'درآمدثابت پاسارگاد' in security_name)
        and trade_date is not None
        and trade_date >= PASARGAD_FUND_START_DATE
        and 'پاسارگاد' in broker_name
    ):
        return True
    return (
        (security_symbol == 'مشترک هزاره سوم پاد')
        and trade_date is not None
        and PAD_START_DATE <= trade_date <= PAD_END_DATE
    )


# -------- 1st Portfolio --------
LONG_TERM_SYMBOLS = {'کالا', 'خبرنا', 'پرسپولیس', 'بپردیس'}


def is_long_term(row, security_resolver):
    security = _resolve_row_security(row, security_resolver)
    security_symbol = _normalize(security.symbol)
    return security_symbol in LONG_TERM_SYMBOLS


def is_short_term(row, security_resolver):
    security = _resolve_row_security(row, security_resolver)
    security_symbol = _normalize(security.symbol)
    return security_symbol not in LONG_TERM_SYMBOLS and not is_arbitrage(
        row, security_resolver
    )


def _target(row, security_resolver):
    if is_arbitrage(row, security_resolver):
        return 'arbitrage'
    if is_long_term(row, security_resolver):
        return 'long-term'
    if is_short_term(row, security_resolver):
        return 'short-term'
    security = _resolve_row_security(row, security_resolver)
    raise ValueError(f'No portfolio rule matched: {security.symbol}')


def _check_rules():
    class Cell:
        def __init__(self, value=''):
            self.value = value

    class Security:
        def __init__(self, symbol, security_type=SecurityTypeChoices.STOCK, name=''):
            self.symbol = symbol
            self.security_type = security_type
            self.name = name

    class Resolver:
        securities = {
            'کالا': Security('کالا'),
            'فملی': Security('فملی'),
            'اختیار': Security('اختیار', SecurityTypeChoices.OPTION),
            'وبملت': Security('وبملت'),
        }

        def get_security_by_symbol_12chars(self, symbol_12chars):
            return None, None

        def get_security_by_symbol(self, symbol):
            return self.securities.get(symbol), None

    def row(symbol, trade_date='1405/01/01', broker_name=''):
        cells = [Cell() for _ in range(13)]
        cells[3] = Cell(symbol)
        cells[5] = Cell(trade_date)
        cells[10] = Cell(broker_name)
        return cells

    resolver = Resolver()
    assert is_long_term(row('کالا'), resolver)
    assert is_short_term(row('فملی'), resolver)
    assert is_arbitrage(row('اختیار'), resolver)
    assert is_short_term(row('وبملت', '1405/04/15', 'پارسیان'), resolver)
    assert is_arbitrage(row('وبملت', '1405/04/16', 'پارسیان'), resolver)


def _copy_row(row, sheet):
    copied_row = []
    for source_cell in row:
        cell = WriteOnlyCell(sheet, value=source_cell.value)
        for style in ('font', 'fill', 'border', 'alignment', 'protection'):
            setattr(cell, style, copy(getattr(source_cell, style)))
        cell.number_format = source_cell.number_format
        copied_row.append(cell)
    return copied_row


def _validate_ddn_headers(headers):
    expected_headers = tuple(
        column['title'] for column in DDNExcelImporter.columns_info.values()
    )
    if headers[: len(expected_headers)] != expected_headers:
        raise ValueError('The file is not a supported DDN report')
    return len(expected_headers)


def split_excel_with_side_effect(report_path):
    _check_rules()
    report_path = Path(report_path).resolve()
    if report_path.suffix.lower() != '.xlsx' or not report_path.is_file():
        raise ValueError(f'Excel file does not exist: {report_path}')

    source = load_workbook(report_path, read_only=True, data_only=False)
    source_sheet = source.active
    # CSD exports incorrectly declare their range as A1.
    source_sheet.reset_dimensions()
    rows = source_sheet.iter_rows()
    header_row = next(rows)
    column_count = _validate_ddn_headers(tuple(cell.value for cell in header_row))

    workbooks = {}
    sheets = {}
    output_paths = {}
    output_dir = Path(
        mkdtemp(prefix=f'{report_path.stem}-split-', dir=report_path.parent)
    )
    for target, portfolio_name in PORTFOLIO_NAMES.items():
        workbook = Workbook(write_only=True)
        sheet = workbook.create_sheet(source_sheet.title)
        sheet.sheet_view.rightToLeft = True
        sheet.append(_copy_row(header_row[:column_count], sheet))
        workbooks[target] = workbook
        sheets[target] = sheet
        output_paths[portfolio_name] = output_dir / f'{report_path.stem}-{target}.xlsx'

    security_resolver = _CSDSecurityResolver()
    for row in rows:
        row = row[:column_count]
        if not any(cell.value is not None for cell in row):
            continue
        target = _target(row, security_resolver)
        security = _resolve_row_security(row, security_resolver)
        copied_row = _copy_row(row, sheets[target])
        copied_row[3].value = security.symbol
        sheets[target].append(copied_row)
    source.close()

    for target, portfolio_name in PORTFOLIO_NAMES.items():
        workbooks[target].save(output_paths[portfolio_name])

    return {portfolio_name: str(path) for portfolio_name, path in output_paths.items()}

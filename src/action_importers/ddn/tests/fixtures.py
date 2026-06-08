import datetime
import pytest
from model_bakery import baker

from action_importers.ddn.models import (
    ImportStatusChoices,
    DDNImportRequest,
    SecuritySymbolAlias,
)
from securities.models.option_details import OptionTypeChoices
from securities.models.security import SecurityTypeChoices


@pytest.fixture
def ddn_import_request(single_portfolio) -> DDNImportRequest:
    return baker.make(
        'ddn.DDNImportRequest',
        portfolio=single_portfolio,
        apply_capital_raise=False,
        apply_dps=False,
        uuid='c502ded7-7b1f-4e12-8350-542f022ce118',
        status=ImportStatusChoices.PENDING,
        created=datetime.datetime(2024, 1, 1, 12, 12, 12),
        import_file='http://testserver/f9a81ad9-3a66-4a30-879d-d2aaa58bd3ff/mock_file_MKC438I.xlsx',
    )


@pytest.fixture
def ddn_securities():
    return [
        baker.make(
            'securities.Security',
            name='Asia',
            symbol='Asia',
            symbol_12chars='IRO1ASIA0001',
            industry_code=1,
            security_type=SecurityTypeChoices.STOCK,
        ),
        baker.make(
            'securities.Security',
            name='Akhaber',
            symbol='Akhaber',
            symbol_12chars='IRO1MKBT0001',
            industry_code=1,
            security_type=SecurityTypeChoices.STOCK,
        ),
        baker.make(
            'securities.Security',
            name='Shapna',
            symbol='Shapna',
            symbol_12chars='IRO1PNES0001',
            industry_code=1,
            security_type=SecurityTypeChoices.STOCK,
        ),
    ]


@pytest.fixture
def ddn_json_records(ddn_securities, broker):
    return [
        {
            'security_symbol': ddn_securities[i % 3].symbol,
            'security_symbol_12chars': ddn_securities[i % 3].symbol_12chars,
            'date_str': '1398/05/26',
            'buy_volume': (i % 2) * 100,
            'sale_volume': (1 - i % 2) * 100,
            'buy_average_price': (i % 2) * 50,
            'sale_average_price': (1 - i % 2) * 40,
            'broker_name': broker.name,
            'broker_csd_code': broker.csd_code,
            'csd_transaction_id': f'IRP00{i}',
        }
        for i in range(20)
    ]


@pytest.fixture
def ddn_json_records_with_option(ddn_securities, determined_security, broker):
    ddn_securities[0].security_type = SecurityTypeChoices.OPTION
    ddn_securities[0].save(update_fields=['security_type'])
    baker.make(
        'securities.OptionDetail',
        security=ddn_securities[0],
        underlying_asset=determined_security,
        contract_size=2000,
        expiration_date=datetime.date(2024, 1, 1),
        strike_price=1100,
        option_type=OptionTypeChoices.CALL,
    )
    return [
        {
            'security_symbol': ddn_securities[0].symbol,
            'security_symbol_12chars': ddn_securities[0].symbol_12chars,
            'date_str': '1398/05/26',
            'buy_volume': 100,
            'sale_volume': 0,
            'buy_average_price': 50,
            'sale_average_price': 0,
            'broker_name': broker.name,
            'broker_csd_code': broker.csd_code,
            'csd_transaction_id': f'IRP00{i}',
        }
        for i in range(20)
    ] + [
        {
            'security_symbol': ddn_securities[0].symbol,
            'security_symbol_12chars': ddn_securities[0].symbol_12chars,
            'date_str': '1398/05/26',
            'buy_volume': 0,
            'sale_volume': 100,
            'buy_average_price': 0,
            'sale_average_price': 40,
            'broker_name': broker.name,
            'broker_csd_code': broker.csd_code,
            'csd_transaction_id': f'OPT00{i}',
        }
        for i in range(20)
    ]


@pytest.fixture
def capital_raise_data_from_core(ddn_securities):
    return [
        {
            'security_id': ddn_securities[0].enigma_id,
            'decision_date': str(datetime.date(2023, 2, 1)),
            'tracing_number': '71827398127398',
            'license_id': '71827398127398',
            'capital_before_raise': '300_000',
            'outsiders_equity_amount': '0',
            'outsiders_equity_with_stock_right_denial_amount': '0',
            'accumulated_profit_amount': '50_000',
            'retained_earnings_amount': '50_000',
            'revaluation_amount': '50_000',
            'share_premium_amount': '50_000',
            'market_cap_before_raise': '600_000',
            'is_revised': False,
        },
        {
            'security_id': ddn_securities[1].enigma_id,
            'decision_date': str(datetime.date(2023, 2, 2)),
            'tracing_number': '94781254839136',
            'license_id': '94781254839136',
            'capital_before_raise': '100_000',
            'outsiders_equity_amount': '0',
            'outsiders_equity_with_stock_right_denial_amount': '0',
            'accumulated_profit_amount': '20_000',
            'retained_earnings_amount': '30_000',
            'revaluation_amount': '30_000',
            'share_premium_amount': '10_000',
            'market_cap_before_raise': '400_000',
            'is_revised': False,
        },
    ]


@pytest.fixture
def dps_data_from_core(ddn_securities):
    return [
        {
            'security_id': ddn_securities[0].enigma_id,
            'decision_date': '2023-12-02',
            'tracing_number': '71827398127398',
            'dps': '1000',
            'is_revised': False,
        }
    ]


@pytest.fixture
def capital_raise_registration_data_from_core(ddn_securities):
    return [
        {
            'security_id': ddn_securities[0].enigma_id,
            'registration_date': str(datetime.date(2023, 10, 2)),
            'license_id': 'a-trace-num',
            'is_revised': False,
        }
    ]


@pytest.fixture
def security_symbol_aliases():
    special_cases = {
        'ضتن': 'ضتوان',
        'گکه 3س 01پ': 'سکه0312پ01',
        'گکه 2ب 02پ': 'سكه0211پ02',
        'گکه 4س 03پ': 'سكه0412پ03',
        'گکه 3د 04پ': 'سكه0310پ04',
        'گکه 4ب 05پ': 'سكه0411پ05',
        'غپاذر': 'غپآذر',
    }
    for key, value in special_cases.items():
        SecuritySymbolAlias.objects.create(text_to_replace=key, replaced_text=value)


@pytest.fixture
def ddn_call_and_put_securities(determined_security):
    call_security_herm = baker.make(
        'securities.Security',
        name='Ahrom call option',
        symbol='ضهرم0120',
        industry_code=1,
        security_type=SecurityTypeChoices.OPTION,
    )
    baker.make(
        'securities.OptionDetail',
        security=call_security_herm,
        underlying_asset=determined_security,
        contract_size=1000,
        expiration_date=datetime.date(2025, 4, 16),
        strike_price=24000,
        option_type=OptionTypeChoices.CALL,
    )

    call_security_seta = baker.make(
        'securities.Security',
        name='Shasta call option',
        symbol='ضستا2041',
        industry_code=1,
        security_type=SecurityTypeChoices.OPTION,
    )
    baker.make(
        'securities.OptionDetail',
        security=call_security_seta,
        underlying_asset=determined_security,
        contract_size=1000,
        expiration_date=datetime.date(2025, 4, 30),
        strike_price=1500,
        option_type=OptionTypeChoices.CALL,
    )

    put_security_khod = baker.make(
        'securities.Security',
        name='Khod put option',
        symbol='طخود3098',
        industry_code=1,
        security_type=SecurityTypeChoices.INSURER_OPTION,
    )
    baker.make(
        'securities.OptionDetail',
        security=put_security_khod,
        underlying_asset=determined_security,
        contract_size=1000,
        expiration_date=datetime.date(2025, 5, 28),
        strike_price=588,
        option_type=OptionTypeChoices.PUT,
    )

    put_security_behpak = baker.make(
        'securities.Security',
        name='Behpak insurer put option',
        symbol='طبهپاک1',
        industry_code=1,
        security_type=SecurityTypeChoices.INSURER_OPTION,
    )
    baker.make(
        'securities.OptionDetail',
        security=put_security_behpak,
        underlying_asset=determined_security,
        contract_size=1000,
        expiration_date=datetime.date(2025, 5, 19),
        strike_price=4080,
        option_type=OptionTypeChoices.PUT,
    )

    return [
        call_security_herm,
        call_security_seta,
        put_security_khod,
        put_security_behpak,
    ]

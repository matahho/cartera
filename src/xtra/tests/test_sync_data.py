import json
from datetime import date, datetime, timezone

import pytest
from django.core.management import call_command

from portfolios.models.preferences import (
    PortfolioPreferencesLog,
    ReturnRateFormulaChoices,
)
from securities.models import Industry, SecurityMarketChangeLog
from securities.models.market_change_log import MarketChoice


class TestSyncData:
    @pytest.mark.django_db()
    def test_industriesExist_exportCalled_exportsIndustries(self, tmp_path):
        Industry.objects.create(industry_code='01', name='Agriculture')
        Industry.objects.create(industry_code='02', name='Mining')
        output_path = tmp_path / 'sync-data.json'

        call_command('sync_data', 'export', '--output', output_path)

        with open(output_path) as output_file:
            export_data = json.load(output_file)

        assert export_data['industries'] == [
            {
                'industry_code': '01',
                'name': 'Agriculture',
            },
            {
                'industry_code': '02',
                'name': 'Mining',
            },
        ]

    @pytest.mark.django_db()
    def test_industriesExist_exportCalledForIndustriesOnly_exportsOnlyIndustries(
        self, tmp_path
    ):
        Industry.objects.create(industry_code='01', name='Agriculture')
        output_path = tmp_path / 'sync-data.json'

        call_command(
            'sync_data',
            'export',
            '--output',
            output_path,
            '--model',
            'industries',
        )

        with open(output_path) as output_file:
            export_data = json.load(output_file)

        assert export_data == {
            'version': 1,
            'industries': [
                {
                    'industry_code': '01',
                    'name': 'Agriculture',
                }
            ],
        }

    @pytest.mark.django_db()
    def test_marketChangeLogsExist_exportCalled_exportsSecurityEnigmaId(
        self, tmp_path, determined_security
    ):
        SecurityMarketChangeLog.objects.create(
            security=determined_security,
            date=date(2024, 1, 15),
            active_market=MarketChoice.FARA_BOURSE,
        )
        output_path = tmp_path / 'sync-data.json'

        call_command(
            'sync_data',
            'export',
            '--output',
            output_path,
            '--model',
            'security_market_change_logs',
        )

        with open(output_path) as output_file:
            export_data = json.load(output_file)

        assert export_data == {
            'version': 1,
            'security_market_change_logs': [
                {
                    'security_enigma_id': determined_security.enigma_id,
                    'date': '2024-01-15',
                    'active_market': MarketChoice.FARA_BOURSE,
                }
            ],
        }

    @pytest.mark.django_db()
    def test_portfolioPreferencesLogsExist_exportCalled_exportsPortfolioPreferencesLogs(
        self, tmp_path, single_portfolio, brokers
    ):
        portfolio_preferences_log = PortfolioPreferencesLog.objects.create(
            portfolio=single_portfolio,
            interest_rate=0.35,
            return_rate_formula=ReturnRateFormulaChoices.TWRR,
            default_broker=brokers[0],
        )
        PortfolioPreferencesLog.objects.filter(pk=portfolio_preferences_log.pk).update(
            created=datetime(2024, 1, 15, 9, 30, tzinfo=timezone.utc),
            modified=datetime(2024, 1, 15, 10, 45, tzinfo=timezone.utc),
        )
        output_path = tmp_path / 'sync-data.json'

        call_command(
            'sync_data',
            'export',
            '--output',
            output_path,
            '--model',
            'portfolio_preferences_logs',
        )

        with open(output_path) as output_file:
            export_data = json.load(output_file)

        assert export_data == {
            'version': 1,
            'portfolio_preferences_logs': [
                {
                    'portfolio_uuid': str(single_portfolio.uuid),
                    'created': '2024-01-15T09:30:00+00:00',
                    'modified': '2024-01-15T10:45:00+00:00',
                    'interest_rate': 0.35,
                    'return_rate_formula': ReturnRateFormulaChoices.TWRR,
                    'default_broker_csd_code': brokers[0].csd_code,
                }
            ],
        }

    @pytest.mark.django_db()
    def test_industriesExist_restoreCalled_restoresIndustries(self, tmp_path):
        input_path = tmp_path / 'sync-data.json'
        export_data = {
            'version': 1,
            'industries': [
                {
                    'industry_code': '01',
                    'name': 'Agriculture',
                }
            ],
        }
        with open(input_path, 'w') as input_file:
            json.dump(export_data, input_file)

        call_command('sync_data', 'restore', '--input', input_path)

        assert Industry.objects.get(industry_code='01').name == 'Agriculture'

    @pytest.mark.django_db()
    def test_marketChangeLogsExist_restoreCalled_restoresSecurityByEnigmaId(
        self, tmp_path, determined_security
    ):
        input_path = tmp_path / 'sync-data.json'
        export_data = {
            'version': 1,
            'security_market_change_logs': [
                {
                    'security_enigma_id': determined_security.enigma_id,
                    'date': '2024-01-15',
                    'active_market': MarketChoice.BOURSE,
                }
            ],
        }
        with open(input_path, 'w') as input_file:
            json.dump(export_data, input_file)

        call_command('sync_data', 'restore', '--input', input_path)

        market_change_log = SecurityMarketChangeLog.objects.get(
            security=determined_security,
            date=date(2024, 1, 15),
        )
        assert market_change_log.active_market == MarketChoice.BOURSE

    @pytest.mark.django_db()
    def test_portfolioPreferencesLogsExist_restoreCalled_restoresPortfolioPreferencesLogs(
        self, tmp_path, single_portfolio, brokers
    ):
        input_path = tmp_path / 'sync-data.json'
        export_data = {
            'version': 1,
            'portfolio_preferences_logs': [
                {
                    'portfolio_uuid': str(single_portfolio.uuid),
                    'created': '2024-01-15T09:30:00+00:00',
                    'modified': '2024-01-15T10:45:00+00:00',
                    'interest_rate': 0.35,
                    'return_rate_formula': ReturnRateFormulaChoices.TWRR,
                    'default_broker_csd_code': brokers[0].csd_code,
                }
            ],
        }
        with open(input_path, 'w') as input_file:
            json.dump(export_data, input_file)

        call_command('sync_data', 'restore', '--input', input_path)

        portfolio_preferences_log = PortfolioPreferencesLog.objects.get(
            portfolio=single_portfolio,
            created=datetime(2024, 1, 15, 9, 30, tzinfo=timezone.utc),
        )
        assert portfolio_preferences_log.modified == datetime(
            2024, 1, 15, 10, 45, tzinfo=timezone.utc
        )
        assert portfolio_preferences_log.interest_rate == 0.35
        assert (
            portfolio_preferences_log.return_rate_formula
            == ReturnRateFormulaChoices.TWRR
        )
        assert portfolio_preferences_log.default_broker == brokers[0]

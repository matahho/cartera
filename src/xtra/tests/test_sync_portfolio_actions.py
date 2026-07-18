import json
from datetime import date, datetime

import pytest
from django.core.management import call_command
from django.core.management.base import CommandError
from django.utils.timezone import make_aware

from actions.income.models import Income
from actions.models import BaseAction
from commissions.cashbacks.models import Cashback
from portfolios.models.fiscal_year import PortfolioFiscalYear
from portfolios.models.preferences import PortfolioPreferencesLog
from receivables.models import Receivable


@pytest.mark.django_db()
class TestSyncPortfolioActions:
    def test_portfolioWithFiscalYearsAndCashbacks_commandCalled_recordsRestoredIntoAnotherPortfolio(
        self, brokers, single_portfolio, portfolios, tmp_path
    ):
        fiscal_year_fields = (
            'uuid',
            'start_date',
            'end_date',
            'created',
            'modified',
        )
        cashback_fields = (
            'uuid',
            'broker_id',
            'start_date',
            'end_date',
            'cashback_rate',
            'created',
            'modified',
        )
        PortfolioFiscalYear.objects.create(
            uuid='098f24eb-9901-45ff-8d45-ab01987755f1',
            portfolio=single_portfolio,
            start_date=date(2024, 1, 1),
            end_date=date(2024, 12, 31),
        )
        PortfolioFiscalYear.objects.create(
            uuid='098f24eb-9901-45ff-8d45-ab01987755f2',
            portfolio=single_portfolio,
            start_date=date(2025, 1, 1),
            end_date=date(2025, 12, 31),
        )
        Cashback.objects.create(
            uuid='098f24eb-9901-45ff-8d45-ab01987755c1',
            portfolio=single_portfolio,
            broker=brokers[0],
            start_date=date(2024, 1, 1),
            end_date=date(2024, 12, 31),
            cashback_rate='0.25',
        )
        Cashback.objects.create(
            uuid='098f24eb-9901-45ff-8d45-ab01987755c2',
            portfolio=single_portfolio,
            broker=brokers[1],
            start_date=date(2025, 1, 1),
            end_date=date(2025, 12, 31),
            cashback_rate='0.50',
        )
        source_cashbacks = list(
            Cashback.objects.filter(portfolio=single_portfolio)
            .order_by('start_date')
            .values_list(*cashback_fields)
        )
        source_fiscal_years = list(
            PortfolioFiscalYear.objects.filter(portfolio=single_portfolio)
            .order_by('start_date')
            .values_list(*fiscal_year_fields)
        )
        target_portfolio = portfolios[0]
        PortfolioFiscalYear.objects.create(
            portfolio=target_portfolio,
            start_date=date(2023, 1, 1),
            end_date=date(2023, 12, 31),
        )
        Cashback.objects.create(
            portfolio=target_portfolio,
            broker=brokers[2],
            start_date=date(2023, 1, 1),
            end_date=date(2023, 12, 31),
            cashback_rate='0.75',
        )
        output_path = tmp_path / 'portfolio-actions.json'

        call_command(
            'sync_portfolio_actions',
            'export',
            '--portfolio-id',
            single_portfolio.id,
            '--output',
            output_path,
        )
        PortfolioFiscalYear.objects.filter(portfolio=single_portfolio).delete()
        Cashback.objects.filter(portfolio=single_portfolio).delete()

        call_command(
            'sync_portfolio_actions',
            'restore',
            '--portfolio-id',
            target_portfolio.id,
            '--input',
            output_path,
        )

        restored_fiscal_years = list(
            PortfolioFiscalYear.objects.filter(portfolio=target_portfolio)
            .order_by('start_date')
            .values_list(*fiscal_year_fields)
        )
        restored_cashbacks = list(
            Cashback.objects.filter(portfolio=target_portfolio)
            .order_by('start_date')
            .values_list(*cashback_fields)
        )

        assert restored_fiscal_years == source_fiscal_years
        assert restored_cashbacks == source_cashbacks

    def test_sameDatetimeActionsWithReverseUUIDOrder_restoreCommandCalled_sourceIDOrderPreserved(
        self, single_portfolio, portfolios, tmp_path
    ):
        action_datetime = make_aware(datetime(2023, 1, 1, 12, 0, 0))
        first_action = Income.objects.create_manual(
            portfolio=single_portfolio,
            amount=100,
            datetime=action_datetime,
            uuid='ffffffff-ffff-4fff-bfff-ffffffffffff',
        )
        second_action = Income.objects.create_manual(
            portfolio=single_portfolio,
            amount=200,
            datetime=action_datetime,
            uuid='00000000-0000-4000-8000-000000000000',
        )
        source_action_uuids = [first_action.uuid, second_action.uuid]
        target_portfolio = portfolios[0]
        output_path = tmp_path / 'portfolio-actions.json'

        assert first_action.id < second_action.id
        assert first_action.uuid > second_action.uuid

        call_command(
            'sync_portfolio_actions',
            'export',
            '--portfolio-id',
            single_portfolio.id,
            '--output',
            output_path,
        )
        BaseAction.objects.filter(portfolio=single_portfolio).delete()

        call_command(
            'sync_portfolio_actions',
            'restore',
            '--portfolio-id',
            target_portfolio.id,
            '--input',
            output_path,
        )

        restored_action_uuids = list(
            BaseAction.objects.filter(portfolio=target_portfolio)
            .order_by('id')
            .values_list('uuid', flat=True)
        )
        assert restored_action_uuids == source_action_uuids

    def test_portfolioWithAction_restoreCommandCalled_commandErrorRaised(
        self, dummy_action, single_portfolio, tmp_path
    ):
        input_path = tmp_path / 'portfolio-actions.json'
        with open(input_path, 'w') as input_file:
            json.dump(
                {
                    'version': 1,
                    'actions': [],
                    'portfolio_preferences_logs': [],
                },
                input_file,
            )

        with pytest.raises(CommandError):
            call_command(
                'sync_portfolio_actions',
                'restore',
                '--portfolio-id',
                single_portfolio.id,
                '--input',
                input_path,
            )

        assert BaseAction.objects.filter(
            id=dummy_action.id, portfolio=single_portfolio
        ).exists()

    def test_singlePortfolioWithPreferences_exportCommandCalled_preferencesLogsIncluded(
        self, brokers, single_portfolio, tmp_path
    ):
        first_preferences_log = PortfolioPreferencesLog.objects.create(
            portfolio=single_portfolio,
            interest_rate=0.15,
            return_rate_formula='mwrr',
            default_broker=brokers[0],
        )
        second_preferences_log = PortfolioPreferencesLog.objects.create(
            portfolio=single_portfolio,
            interest_rate=0.35,
            return_rate_formula='twrr',
            default_broker=brokers[1],
        )
        output_path = tmp_path / 'portfolio-actions.json'

        call_command(
            'sync_portfolio_actions',
            'export',
            '--portfolio-id',
            single_portfolio.id,
            '--output',
            output_path,
        )

        with open(output_path) as output_file:
            export_data = json.load(output_file)

        assert export_data['portfolio_preferences_logs'] == [
            {
                'fields': {
                    'portfolio': str(single_portfolio.uuid),
                    'interest_rate': 0.15,
                    'return_rate_formula': 'mwrr',
                    'default_broker': {
                        'lookup': 'csd_code',
                        'value': brokers[0].csd_code,
                    },
                    'created': first_preferences_log.created.isoformat(),
                    'modified': first_preferences_log.modified.isoformat(),
                }
            },
            {
                'fields': {
                    'portfolio': str(single_portfolio.uuid),
                    'interest_rate': 0.35,
                    'return_rate_formula': 'twrr',
                    'default_broker': {
                        'lookup': 'csd_code',
                        'value': brokers[1].csd_code,
                    },
                    'created': second_preferences_log.created.isoformat(),
                    'modified': second_preferences_log.modified.isoformat(),
                }
            },
        ]

    def test_portfolioWithAllActions_commandCalled_actionsRestoredIntoAnotherPortfolio(
        self, all_actions, brokers, single_portfolio, portfolios, tmp_path
    ):
        source_preferences_log = PortfolioPreferencesLog.objects.create(
            portfolio=single_portfolio,
            interest_rate=0.12,
            return_rate_formula='mwrr',
            default_broker=brokers[0],
        )
        second_source_preferences_log = PortfolioPreferencesLog.objects.create(
            portfolio=single_portfolio,
            interest_rate=0.42,
            return_rate_formula='twrr',
            default_broker=brokers[1],
        )
        target_portfolio = portfolios[0]
        stale_target_preferences_log = PortfolioPreferencesLog.objects.create(
            portfolio=target_portfolio,
            interest_rate=0.88,
            return_rate_formula='mwrr',
            default_broker=brokers[2],
        )
        output_path = tmp_path / 'portfolio-actions.json'

        call_command(
            'sync_portfolio_actions',
            'export',
            '--portfolio-id',
            single_portfolio.id,
            '--output',
            output_path,
        )

        with open(output_path) as output_file:
            export_data = json.load(output_file)

        exported_action_types = [
            action['action_type'] for action in export_data['actions']
        ]
        source_actions_count = BaseAction.objects.filter(
            portfolio=single_portfolio
        ).count()

        BaseAction.objects.filter(portfolio=single_portfolio).delete()

        call_command(
            'sync_portfolio_actions',
            'restore',
            '--portfolio-id',
            target_portfolio.id,
            '--input',
            output_path,
        )

        restored_actions = BaseAction.objects.filter(portfolio=target_portfolio)
        restored_action_types = list(
            restored_actions.order_by('action_type').values_list(
                'action_type', flat=True
            )
        )
        restored_preferences_logs = list(
            PortfolioPreferencesLog.objects.filter(portfolio=target_portfolio).order_by(
                'created', 'id'
            )
        )

        assert source_actions_count == len(export_data['actions'])
        assert restored_actions.count() == len(export_data['actions'])
        assert restored_action_types == sorted(exported_action_types)
        assert Receivable.objects.filter(portfolio=target_portfolio).count() == 3
        assert stale_target_preferences_log not in restored_preferences_logs
        assert len(restored_preferences_logs) == 2
        assert [log.interest_rate for log in restored_preferences_logs] == [0.12, 0.42]
        assert [log.return_rate_formula for log in restored_preferences_logs] == [
            'mwrr',
            'twrr',
        ]
        assert [log.default_broker_id for log in restored_preferences_logs] == [
            brokers[0].id,
            brokers[1].id,
        ]
        assert [log.created for log in restored_preferences_logs] == [
            source_preferences_log.created,
            second_source_preferences_log.created,
        ]

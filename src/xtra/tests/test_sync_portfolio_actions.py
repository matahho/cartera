import json

import pytest
from django.core.management import call_command
from django.core.management.base import CommandError

from actions.models import BaseAction
from portfolios.models.preferences import PortfolioPreferencesLog
from receivables.models import Receivable


@pytest.mark.django_db()
class TestSyncPortfolioActions:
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

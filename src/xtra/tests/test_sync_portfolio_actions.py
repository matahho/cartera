import json

import pytest
from django.core.management import call_command

from actions.models import BaseAction
from receivables.models import Receivable


@pytest.mark.django_db()
class TestSyncPortfolioActions:
    def test_portfolioWithAllActions_commandCalled_actionsRestoredIntoAnotherPortfolio(
        self, all_actions, single_portfolio, portfolios, tmp_path
    ):
        target_portfolio = portfolios[0]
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

        assert source_actions_count == len(export_data['actions'])
        assert restored_actions.count() == len(export_data['actions'])
        assert restored_action_types == sorted(exported_action_types)
        assert Receivable.objects.filter(portfolio=target_portfolio).count() == 3

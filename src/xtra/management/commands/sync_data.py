import json
from datetime import date, datetime
from decimal import Decimal

from django.core.management.base import BaseCommand, CommandError
from django.db import transaction
from django.utils.dateparse import parse_date, parse_datetime

from action_importers.brokers_importers.models.sahra import SahraSecurityMap
from action_importers.ddn.models import SecuritySymbolAlias
from brokers.models import Broker
from brokers.repository import BrokerRepository
from commissions.models import TradeCommission
from portfolios.models import Portfolio
from portfolios.models.preferences import PortfolioPreferencesLog
from securities.models import Industry, SecurityMarketChangeLog
from securities.repository import SecurityRepository


class Command(BaseCommand):
    EXPORT_MODELS = (
        'brokers',
        'industries',
        'sahra_security_mappings',
        'trade_commissions',
        'security_symbol_aliases',
        'security_market_change_logs',
        'portfolio_preferences_logs',
        'periodic_tasks',
    )

    help = (
        'Export or restore brokers, industries, Sahra security mappings, trade commissions, '
        'security symbol aliases, security market change logs, portfolio preferences logs, and '
        'Celery periodic tasks.'
    )

    def add_arguments(self, parser):
        subparsers = parser.add_subparsers(dest='action', required=True)

        export_parser = subparsers.add_parser('export')
        export_parser.add_argument('--output', required=True)
        export_parser.add_argument('--model', choices=self.EXPORT_MODELS)

        restore_parser = subparsers.add_parser('restore')
        restore_parser.add_argument('--input', required=True)

    def handle(self, *args, **options):
        if options['action'] == 'export':
            self._export_to_path_with_side_effect(options['output'], options['model'])
            return

        self._restore_from_path_with_side_effect(options['input'])

    def _export_to_path_with_side_effect(self, output_path, model_name=None):
        exporters = {
            'brokers': self._export_brokers,
            'industries': self._export_industries,
            'sahra_security_mappings': self._export_sahra_security_mappings,
            'trade_commissions': self._export_trade_commissions,
            'security_symbol_aliases': self._export_security_symbol_aliases,
            'security_market_change_logs': self._export_security_market_change_logs,
            'portfolio_preferences_logs': self._export_portfolio_preferences_logs,
            'periodic_tasks': self._export_periodic_tasks,
        }
        if model_name is not None:
            exporters = {model_name: exporters[model_name]}

        export_data = {
            'version': 1,
            **{
                section_name: export_model()
                for section_name, export_model in exporters.items()
            },
        }

        with open(output_path, 'w') as output_file:
            json.dump(export_data, output_file, ensure_ascii=False, indent=2)
            output_file.write('\n')

        self.stdout.write(
            self.style.SUCCESS(f'Exported reference data to {output_path}')
        )

    @transaction.atomic
    def _restore_from_path_with_side_effect(self, input_path):
        with open(input_path) as input_file:
            import_data = json.load(input_file)

        if import_data.get('version') != 1:
            raise CommandError('Unsupported reference data export version')

        restore_counts = {
            'brokers': self._restore_brokers_with_side_effect(
                import_data.get('brokers', [])
            ),
            'industries': self._restore_industries_with_side_effect(
                import_data.get('industries', [])
            ),
            'sahra_security_mappings': self._restore_sahra_security_mappings_with_side_effect(
                import_data.get('sahra_security_mappings', [])
            ),
            'trade_commissions': self._restore_trade_commissions_with_side_effect(
                import_data.get('trade_commissions', [])
            ),
            'security_symbol_aliases': self._restore_security_symbol_aliases_with_side_effect(
                import_data.get('security_symbol_aliases', [])
            ),
            'security_market_change_logs': self._restore_security_market_change_logs_with_side_effect(
                import_data.get('security_market_change_logs', [])
            ),
            'portfolio_preferences_logs': self._restore_portfolio_preferences_logs_with_side_effect(
                import_data.get('portfolio_preferences_logs', [])
            ),
            'periodic_tasks': self._restore_periodic_tasks_with_side_effect(
                import_data.get('periodic_tasks', [])
            ),
        }

        for section_name, count in restore_counts.items():
            self.stdout.write(f'{section_name}: {count} restored')

        self.stdout.write(
            self.style.SUCCESS(f'Restored reference data from {input_path}')
        )

    def _export_brokers(self):
        return [
            {
                'name': broker.name,
                'proposed_name': broker.proposed_name,
                'uuid': str(broker.uuid),
                'csd_code': broker.csd_code,
                'oms': broker.oms,
            }
            for broker in Broker.objects.order_by('csd_code')
        ]

    def _restore_brokers_with_side_effect(self, brokers):
        for broker in brokers:
            Broker.objects.update_or_create(
                csd_code=broker['csd_code'],
                defaults={
                    'name': broker['name'],
                    'proposed_name': broker['proposed_name'],
                    'uuid': broker['uuid'],
                    'oms': broker['oms'],
                },
            )

        BrokerRepository.invalidate_instance()
        return len(brokers)

    def _export_industries(self):
        return [
            {
                'industry_code': industry.industry_code,
                'name': industry.name,
            }
            for industry in Industry.objects.order_by('industry_code')
        ]

    def _restore_industries_with_side_effect(self, industries):
        for industry in industries:
            Industry.objects.update_or_create(
                industry_code=industry['industry_code'],
                defaults={'name': industry['name']},
            )

        return len(industries)

    def _export_sahra_security_mappings(self):
        return [
            {
                'security_name': mapping.security_name,
                'security_enigma_id': mapping.security.enigma_id,
            }
            for mapping in SahraSecurityMap.objects.select_related('security').order_by(
                'security_name'
            )
        ]

    def _restore_sahra_security_mappings_with_side_effect(self, mappings):
        sec_repo = SecurityRepository()
        for mapping in mappings:
            security = sec_repo.get_by_enigma_id(mapping['security_enigma_id'])
            if not security:
                raise CommandError(
                    (
                        'Security with enigma_id {security_enigma_id} '
                        'does not exist for Sahra mapping'
                    ).format(
                        security_enigma_id=mapping['security_enigma_id'],
                    )
                )

            SahraSecurityMap.objects.update_or_create(
                security_name=mapping['security_name'],
                defaults={'security': security},
            )

        return len(mappings)

    def _export_trade_commissions(self):
        commission_fields = [
            'trade_type',
            'trade_market',
            'start_date',
            'asset_type',
            'brokers_rate',
            'bourse_retail_trades_rate',
            'central_depository_rate',
            'IT_management_rate',
            'bourse_supervision_rate',
            'rayan_rate',
            'tax_rate',
            'brokers_cap',
            'bourse_retail_trades_cap',
            'central_depository_cap',
            'IT_management_cap',
            'bourse_supervision_cap',
            'rayan_cap',
        ]

        return [
            self._serialize_model_fields(commission, commission_fields)
            for commission in TradeCommission.objects.order_by(
                'trade_type', 'trade_market', 'asset_type', 'start_date'
            )
        ]

    def _restore_trade_commissions_with_side_effect(self, trade_commissions):
        identity_fields = ('trade_type', 'trade_market', 'start_date', 'asset_type')

        for trade_commission in trade_commissions:
            defaults = {
                key: self._deserialize_value(value)
                for key, value in trade_commission.items()
                if key not in identity_fields
            }
            identity = {
                key: self._deserialize_value(trade_commission[key])
                for key in identity_fields
            }

            TradeCommission.objects.update_or_create(**identity, defaults=defaults)

        return len(trade_commissions)

    def _export_security_symbol_aliases(self):
        return [
            {
                'text_to_replace': alias.text_to_replace,
                'replaced_text': alias.replaced_text,
            }
            for alias in SecuritySymbolAlias.objects.order_by('text_to_replace')
        ]

    def _restore_security_symbol_aliases_with_side_effect(self, aliases):
        for alias in aliases:
            SecuritySymbolAlias.objects.update_or_create(
                text_to_replace=alias['text_to_replace'],
                defaults={'replaced_text': alias['replaced_text']},
            )

        return len(aliases)

    def _export_security_market_change_logs(self):
        return [
            {
                'security_enigma_id': market_change_log.security.enigma_id,
                'date': self._serialize_value(market_change_log.date),
                'active_market': market_change_log.active_market,
            }
            for market_change_log in SecurityMarketChangeLog.objects.select_related(
                'security'
            ).order_by('security__enigma_id', 'date')
        ]

    def _restore_security_market_change_logs_with_side_effect(self, market_change_logs):
        if not market_change_logs:
            return 0

        sec_repo = SecurityRepository()

        for market_change_log in market_change_logs:
            security_enigma_id = market_change_log['security_enigma_id']
            security = sec_repo.get_by_enigma_id(security_enigma_id)
            if not security:
                self.style.WARNING(
                    (
                        'SKIPPING SECURITY MARKET CHANGE LOG as Security with enigma_id {security_enigma_id} '
                        'does not exists'
                    ).format(
                        security_enigma_id=security_enigma_id,
                    )
                )
                continue

            SecurityMarketChangeLog.objects.update_or_create(
                security=security,
                date=self._deserialize_value(market_change_log['date']),
                defaults={'active_market': market_change_log['active_market']},
            )

        return len(market_change_logs)

    def _export_portfolio_preferences_logs(self):
        portfolio_preference_fields = [
            'created',
            'modified',
            'interest_rate',
            'return_rate_formula',
        ]

        return [
            {
                **self._serialize_model_fields(
                    portfolio_preferences_log, portfolio_preference_fields
                ),
                'portfolio_uuid': str(portfolio_preferences_log.portfolio.uuid),
                'default_broker_csd_code': portfolio_preferences_log.default_broker.csd_code,
            }
            for portfolio_preferences_log in PortfolioPreferencesLog.objects.select_related(
                'portfolio',
                'default_broker',
            ).order_by(
                'portfolio__uuid', 'created'
            )
        ]

    def _restore_portfolio_preferences_logs_with_side_effect(
        self, portfolio_preferences_logs
    ):
        from portfolios.preferences_utils import get_portfolio_preferences

        portfolio_by_uuid = Portfolio.objects.in_bulk(field_name='uuid')
        broker_repository = BrokerRepository()

        for portfolio_preferences_log in portfolio_preferences_logs:
            portfolio_uuid = portfolio_preferences_log['portfolio_uuid']
            portfolio = portfolio_by_uuid.get(portfolio_uuid)
            if portfolio is None:
                raise CommandError(
                    (
                        'Portfolio with uuid {portfolio_uuid} does not exist for '
                        'portfolio preferences log'
                    ).format(portfolio_uuid=portfolio_uuid)
                )

            default_broker_csd_code = portfolio_preferences_log[
                'default_broker_csd_code'
            ]
            default_broker = broker_repository.get_by_csd_code(default_broker_csd_code)
            if default_broker is None:
                raise CommandError(
                    (
                        'Broker with csd_code {default_broker_csd_code} does not exist for '
                        'portfolio preferences log'
                    ).format(default_broker_csd_code=default_broker_csd_code)
                )

            created = self._deserialize_value(portfolio_preferences_log['created'])
            modified = self._deserialize_value(portfolio_preferences_log['modified'])
            defaults = {
                'interest_rate': self._deserialize_value(
                    portfolio_preferences_log['interest_rate']
                ),
                'return_rate_formula': portfolio_preferences_log['return_rate_formula'],
                'default_broker': default_broker,
                'modified': modified,
            }
            existing_portfolio_preferences_log = PortfolioPreferencesLog.objects.filter(
                portfolio=portfolio,
                created=created,
            ).first()

            if existing_portfolio_preferences_log is None:
                restored_portfolio_preferences_log = (
                    PortfolioPreferencesLog.objects.create(
                        portfolio=portfolio,
                        interest_rate=defaults['interest_rate'],
                        return_rate_formula=defaults['return_rate_formula'],
                        default_broker=default_broker,
                    )
                )
                PortfolioPreferencesLog.objects.filter(
                    pk=restored_portfolio_preferences_log.pk
                ).update(created=created, **defaults)
            else:
                PortfolioPreferencesLog.objects.filter(
                    pk=existing_portfolio_preferences_log.pk
                ).update(**defaults)

        get_portfolio_preferences.cache_clear()
        PortfolioPreferencesLog.get_list_for_a_portfolio.cache_clear()
        return len(portfolio_preferences_logs)

    def _export_periodic_tasks(self):
        from django_celery_beat.models import PeriodicTask

        task_fields = [
            'name',
            'task',
            'args',
            'kwargs',
            'queue',
            'exchange',
            'routing_key',
            'headers',
            'priority',
            'expires',
            'expire_seconds',
            'one_off',
            'start_time',
            'enabled',
            'description',
        ]

        return [
            {
                **self._serialize_model_fields(periodic_task, task_fields),
                'schedule': self._serialize_schedule(periodic_task),
            }
            for periodic_task in PeriodicTask.objects.select_related(
                'interval',
                'crontab',
                'solar',
                'clocked',
            ).order_by('name')
        ]

    def _restore_periodic_tasks_with_side_effect(self, periodic_tasks):
        from django_celery_beat.models import PeriodicTask

        for periodic_task in periodic_tasks:
            schedule_field, schedule = self._restore_schedule_with_side_effect(
                periodic_task['schedule']
            )
            defaults = {
                key: self._deserialize_value(value)
                for key, value in periodic_task.items()
                if key not in ('name', 'schedule')
            }
            defaults.update(
                {
                    'interval': None,
                    'crontab': None,
                    'solar': None,
                    'clocked': None,
                    schedule_field: schedule,
                    'last_run_at': None,
                    'total_run_count': 0,
                }
            )

            PeriodicTask.objects.update_or_create(
                name=periodic_task['name'],
                defaults=defaults,
            )

        return len(periodic_tasks)

    def _serialize_schedule(self, periodic_task):
        schedule_config = (
            ('interval', periodic_task.interval, ['every', 'period']),
            (
                'crontab',
                periodic_task.crontab,
                [
                    'minute',
                    'hour',
                    'day_of_week',
                    'day_of_month',
                    'month_of_year',
                    'timezone',
                ],
            ),
            ('solar', periodic_task.solar, ['event', 'latitude', 'longitude']),
            ('clocked', periodic_task.clocked, ['clocked_time']),
        )

        for schedule_type, schedule, schedule_fields in schedule_config:
            if schedule is not None:
                return {
                    'type': schedule_type,
                    'fields': self._serialize_model_fields(schedule, schedule_fields),
                }

        raise CommandError(
            f'Periodic task {periodic_task.name} does not have a schedule'
        )

    def _restore_schedule_with_side_effect(self, schedule):
        from django_celery_beat.models import (
            ClockedSchedule,
            CrontabSchedule,
            IntervalSchedule,
            SolarSchedule,
        )

        schedule_models = {
            'interval': ('interval', IntervalSchedule),
            'crontab': ('crontab', CrontabSchedule),
            'solar': ('solar', SolarSchedule),
            'clocked': ('clocked', ClockedSchedule),
        }

        schedule_type = schedule['type']
        try:
            schedule_field, schedule_model = schedule_models[schedule_type]
        except KeyError as error:
            raise CommandError(
                f'Unsupported periodic task schedule type: {schedule_type}'
            ) from error

        schedule_values = {
            key: self._deserialize_value(value)
            for key, value in schedule['fields'].items()
        }
        restored_schedule, _ = schedule_model.objects.get_or_create(**schedule_values)

        return schedule_field, restored_schedule

    def _serialize_model_fields(self, model_instance, fields):
        return {
            field: self._serialize_value(getattr(model_instance, field))
            for field in fields
        }

    def _serialize_value(self, value):
        if isinstance(value, datetime):
            return value.isoformat()

        if isinstance(value, date):
            return value.isoformat()

        if isinstance(value, Decimal):
            return str(value)

        if hasattr(value, 'key'):
            return value.key

        return value

    def _deserialize_value(self, value):
        if not isinstance(value, str):
            return value

        parsed_datetime = parse_datetime(value)
        if parsed_datetime is not None:
            return parsed_datetime

        parsed_date = parse_date(value)
        if parsed_date is not None:
            return parsed_date

        return value

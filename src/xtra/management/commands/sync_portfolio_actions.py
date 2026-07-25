import json
import uuid
from datetime import date, datetime
from decimal import Decimal

from django.apps import apps as django_apps
from django.core.management.base import BaseCommand, CommandError
from django.db import models, transaction
from django.utils.dateparse import parse_date, parse_datetime

from accounts.models import User
from actions.models import ACTION_SUBCLASS_MAP, ActorChoice, BaseAction
from brokers.models import Broker
from brokers.repository import BrokerRepository
from commissions.cashbacks.models import Cashback
from portfolios.models import Portfolio
from portfolios.models.fiscal_year import PortfolioFiscalYear
from portfolios.models.portfolio import PortfolioAccess
from portfolios.models.preferences import PortfolioPreferencesLog
from receivables.models import Receivable
from securities.models import Security
from securities.repository import SecurityRepository


class Command(BaseCommand):
    help = 'Export or restore portfolio actions and related records.'

    def add_arguments(self, parser):
        subparsers = parser.add_subparsers(dest='action', required=True)

        export_parser = subparsers.add_parser('export')
        export_parser.add_argument('--portfolio-id', required=True)
        export_parser.add_argument('--output', required=True)

        restore_parser = subparsers.add_parser('restore')
        restore_parser.add_argument('--input', required=True)

    def handle(self, *args, **options):
        if options['action'] == 'export':
            self._export_to_path_with_side_effect(
                options['portfolio_id'], options['output']
            )
            return

        self._restore_from_path_with_side_effect(options['input'])

    def _export_to_path_with_side_effect(self, portfolio_id, output_path):
        portfolio = self._get_portfolio(portfolio_id)
        export_data = {
            'version': 1,
            'source_portfolio': {
                'uuid': str(portfolio.uuid),
                'name': portfolio.name,
                'portfolio_manager_enigma_id': portfolio.portfolio_manager_id,
            },
            'portfolio_accesses': self._export_portfolio_accesses(portfolio),
            'actions': self._export_actions(portfolio),
            'portfolio_preferences_logs': self._export_portfolio_preferences_logs(
                portfolio
            ),
            'fiscal_years': self._export_fiscal_years(portfolio),
            'cashbacks': self._export_cashbacks(portfolio),
        }

        with open(output_path, 'w') as output_file:
            json.dump(export_data, output_file, ensure_ascii=False, indent=2)
            output_file.write('\n')

        actions_count = len(export_data['actions'])
        portfolio_accesses_count = len(export_data['portfolio_accesses'])
        portfolio_preferences_logs_count = len(
            export_data['portfolio_preferences_logs']
        )
        fiscal_years_count = len(export_data['fiscal_years'])
        cashbacks_count = len(export_data['cashbacks'])
        self.stdout.write(
            self.style.SUCCESS(
                (
                    f'Exported {actions_count} actions, '
                    f'{portfolio_accesses_count} portfolio accesses, '
                    f'{portfolio_preferences_logs_count} portfolio preferences logs, '
                    f'{fiscal_years_count} fiscal years, and '
                    f'{cashbacks_count} cashbacks '
                    f'to {output_path}'
                )
            )
        )

    @transaction.atomic
    def _restore_from_path_with_side_effect(self, input_path):
        with open(input_path) as input_file:
            import_data = json.load(input_file)

        if import_data.get('version') != 1:
            raise CommandError('Unsupported portfolio actions export version')

        portfolio = self._restore_portfolio_with_side_effect(
            import_data.get('source_portfolio')
        )
        portfolio_accesses = import_data.get('portfolio_accesses', [])
        actions = import_data.get('actions', [])
        portfolio_preferences_logs = import_data.get('portfolio_preferences_logs')
        fiscal_years = import_data.get('fiscal_years')
        cashbacks = import_data.get('cashbacks')

        self._restore_portfolio_accesses_with_side_effect(portfolio, portfolio_accesses)

        if fiscal_years is not None:
            self._restore_fiscal_years_with_side_effect(portfolio, fiscal_years)

        if cashbacks is not None:
            self._restore_cashbacks_with_side_effect(portfolio, cashbacks)

        for action in self._sort_actions_for_restore(actions):
            self._restore_action_with_side_effect(portfolio, action)

        if portfolio_preferences_logs is not None:
            self._restore_portfolio_preferences_logs_with_side_effect(
                portfolio, portfolio_preferences_logs
            )

        self.stdout.write(
            self.style.SUCCESS(
                (
                    f'Restored {len(actions)} actions, '
                    f'{len(portfolio_accesses)} portfolio accesses, '
                    f'{len(portfolio_preferences_logs or [])} portfolio preferences '
                    f'logs, {len(fiscal_years or [])} fiscal years, and '
                    f'{len(cashbacks or [])} cashbacks '
                    f'into portfolio {portfolio.id}'
                )
            )
        )

    def _restore_portfolio_with_side_effect(self, source_portfolio):
        try:
            portfolio_uuid = source_portfolio['uuid']
            portfolio_name = source_portfolio['name']
            portfolio_manager_enigma_id = source_portfolio[
                'portfolio_manager_enigma_id'
            ]
        except (KeyError, TypeError) as error:
            raise CommandError(
                'Export does not contain valid portfolio details'
            ) from error

        if Portfolio.objects.filter(uuid=portfolio_uuid).exists():
            raise CommandError(f'Portfolio with uuid {portfolio_uuid} already exists')

        portfolio_manager = self._get_or_create_user_with_side_effect(
            portfolio_manager_enigma_id
        )
        return Portfolio.objects.create(
            uuid=portfolio_uuid,
            name=portfolio_name,
            portfolio_manager=portfolio_manager,
        )

    def _restore_portfolio_accesses_with_side_effect(
        self, portfolio, portfolio_accesses
    ):
        for portfolio_access in portfolio_accesses:
            user = self._get_or_create_user_with_side_effect(
                portfolio_access['user_enigma_id']
            )
            PortfolioAccess.objects.create(
                portfolio=portfolio,
                user=user,
                has_view_access=portfolio_access['has_view_access'],
                has_edit_access=portfolio_access['has_edit_access'],
            )

    def _get_or_create_user_with_side_effect(self, enigma_id):
        user, _ = User.objects.get_or_create(
            enigma_id=enigma_id,
            defaults={'username': str(enigma_id)},
        )
        return user

    def _get_portfolio(self, portfolio_id):
        try:
            return Portfolio.objects.get(id=portfolio_id)
        except Portfolio.DoesNotExist as error:
            raise CommandError(
                f'Portfolio with id {portfolio_id} does not exist'
            ) from error

    def _export_actions(self, portfolio):
        actions = (
            BaseAction.objects.filter(portfolio=portfolio)
            .prefetch_subclasses_and_their_security_relations()
            .order_by('datetime', 'id')
        )

        return [self._serialize_action(action) for action in actions]

    def _export_portfolio_accesses(self, portfolio):
        return [
            {
                'user_enigma_id': portfolio_access.user_id,
                'has_view_access': portfolio_access.has_view_access,
                'has_edit_access': portfolio_access.has_edit_access,
            }
            for portfolio_access in portfolio.user_accesses.order_by('id')
        ]

    def _serialize_action(self, action):
        subclass_action = action.get_subclass_related_instance()
        fields = self._get_exportable_fields(subclass_action.__class__)

        return {
            'action_type': action.action_type,
            'model': self._get_model_label(subclass_action.__class__),
            'fields': {
                field.name: self._serialize_field(subclass_action, field)
                for field in fields
            },
        }

    def _export_portfolio_preferences_logs(self, portfolio):
        portfolio_preferences_logs = PortfolioPreferencesLog.objects.filter(
            portfolio=portfolio
        ).select_related('default_broker')

        return [
            self._serialize_portfolio_preferences_log(portfolio_preferences_log)
            for portfolio_preferences_log in portfolio_preferences_logs.order_by(
                'created', 'id'
            )
        ]

    def _serialize_portfolio_preferences_log(self, portfolio_preferences_log):
        return {
            'fields': {
                'portfolio': str(portfolio_preferences_log.portfolio.uuid),
                'interest_rate': self._serialize_value(
                    portfolio_preferences_log.interest_rate
                ),
                'return_rate_formula': portfolio_preferences_log.return_rate_formula,
                'default_broker': self._serialize_related_model(
                    portfolio_preferences_log.default_broker,
                    PortfolioPreferencesLog._meta.get_field('default_broker'),
                ),
                'created': self._serialize_value(portfolio_preferences_log.created),
                'modified': self._serialize_value(portfolio_preferences_log.modified),
            }
        }

    def _export_fiscal_years(self, portfolio):
        fiscal_years = PortfolioFiscalYear.objects.filter(portfolio=portfolio)
        return [
            self._serialize_fiscal_year(fiscal_year)
            for fiscal_year in fiscal_years.order_by('start_date', 'id')
        ]

    def _serialize_fiscal_year(self, fiscal_year):
        return {
            'fields': {
                'uuid': self._serialize_value(fiscal_year.uuid),
                'portfolio': str(fiscal_year.portfolio.uuid),
                'start_date': self._serialize_value(fiscal_year.start_date),
                'end_date': self._serialize_value(fiscal_year.end_date),
                'created': self._serialize_value(fiscal_year.created),
                'modified': self._serialize_value(fiscal_year.modified),
            }
        }

    def _export_cashbacks(self, portfolio):
        cashbacks = Cashback.objects.filter(portfolio=portfolio).select_related(
            'broker'
        )
        return [
            self._serialize_cashback(cashback)
            for cashback in cashbacks.order_by('start_date', 'id')
        ]

    def _serialize_cashback(self, cashback):
        return {
            'fields': {
                'uuid': self._serialize_value(cashback.uuid),
                'portfolio': str(cashback.portfolio.uuid),
                'start_date': self._serialize_value(cashback.start_date),
                'end_date': self._serialize_value(cashback.end_date),
                'cashback_rate': self._serialize_value(cashback.cashback_rate),
                'broker': self._serialize_related_model(
                    cashback.broker,
                    Cashback._meta.get_field('broker'),
                ),
                'created': self._serialize_value(cashback.created),
                'modified': self._serialize_value(cashback.modified),
            }
        }

    def _restore_action_with_side_effect(self, portfolio, action):
        model_class = self._get_action_model(action)
        fields = self._get_exportable_fields(model_class)
        values = {
            field.name: self._deserialize_field(
                action['fields'].get(field.name),
                field,
                portfolio,
            )
            for field in fields
            if field.name in action['fields']
        }
        values['portfolio'] = portfolio

        actor = values.pop('actor', ActorChoice.MANUAL)
        restored_action = model_class(**values)
        restored_action.set_actor(actor)
        restored_action.save()

    def _restore_portfolio_preferences_logs_with_side_effect(
        self, portfolio, portfolio_preferences_logs
    ):
        PortfolioPreferencesLog.objects.filter(portfolio=portfolio).delete()

        for portfolio_preferences_log in portfolio_preferences_logs:
            self._restore_portfolio_preferences_log_with_side_effect(
                portfolio, portfolio_preferences_log
            )

    def _restore_portfolio_preferences_log_with_side_effect(
        self, portfolio, portfolio_preferences_log
    ):
        fields = portfolio_preferences_log['fields']
        restored_portfolio_preferences_log = PortfolioPreferencesLog.objects.create(
            portfolio=portfolio,
            interest_rate=fields['interest_rate'],
            return_rate_formula=fields['return_rate_formula'],
            default_broker=self._get_broker(fields['default_broker'], 'default_broker'),
        )
        self._restore_timestamps_with_side_effect(
            restored_portfolio_preferences_log, fields
        )

    def _restore_fiscal_years_with_side_effect(self, portfolio, fiscal_years):
        PortfolioFiscalYear.objects.filter(portfolio=portfolio).delete()

        for fiscal_year in fiscal_years:
            fields = fiscal_year['fields']
            restored_fiscal_year = PortfolioFiscalYear.objects.create(
                uuid=fields['uuid'],
                portfolio=portfolio,
                start_date=self._deserialize_value(fields['start_date']),
                end_date=self._deserialize_value(fields['end_date']),
            )
            self._restore_timestamps_with_side_effect(restored_fiscal_year, fields)

    def _restore_cashbacks_with_side_effect(self, portfolio, cashbacks):
        Cashback.objects.filter(portfolio=portfolio).delete()

        for cashback in cashbacks:
            fields = cashback['fields']
            restored_cashback = Cashback.objects.create(
                uuid=fields['uuid'],
                portfolio=portfolio,
                start_date=self._deserialize_value(fields['start_date']),
                end_date=self._deserialize_value(fields['end_date']),
                cashback_rate=fields['cashback_rate'],
                broker=self._get_broker(fields['broker'], 'broker'),
            )
            self._restore_timestamps_with_side_effect(restored_cashback, fields)

    def _restore_timestamps_with_side_effect(self, model_instance, fields):
        model_instance.__class__.objects.filter(id=model_instance.id).update(
            created=self._deserialize_value(fields['created']),
            modified=self._deserialize_value(fields['modified']),
        )

    def _get_action_model(self, action):
        try:
            model_label = ACTION_SUBCLASS_MAP[action['action_type']]
        except KeyError as error:
            action_type = action['action_type']
            raise CommandError(f'Unsupported action type: {action_type}') from error

        model_class = django_apps.get_model(model_label)
        if action.get('model') and action['model'] != self._get_model_label(
            model_class
        ):
            raise CommandError(
                (
                    'Action type {action_type} points to {model_label}, '
                    'but export contains {export_model}'
                ).format(
                    action_type=action['action_type'],
                    model_label=self._get_model_label(model_class),
                    export_model=action['model'],
                )
            )

        return model_class

    def _get_exportable_fields(self, model_class):
        return [
            field
            for field in model_class._meta.fields
            if self._is_exportable_field(field)
        ]

    def _is_exportable_field(self, field):
        if field.primary_key or field.auto_created:
            return False

        if field.name in ('created', 'modified', 'action_type'):
            return False

        if field.name in ('re_portfolio', 'security_type'):
            return False

        return True

    def _serialize_field(self, action, field):
        if field.name == 'portfolio':
            return str(action.portfolio.uuid)

        value = getattr(action, field.name)
        return self._serialize_value(value, field)

    def _serialize_value(self, value, field=None):
        if value is None:
            return None

        if isinstance(value, models.Model):
            return self._serialize_related_model(value, field)

        if isinstance(value, datetime):
            return value.isoformat()

        if isinstance(value, date):
            return value.isoformat()

        if isinstance(value, Decimal):
            return str(value)

        if isinstance(value, uuid.UUID):
            return str(value)
        return value

    def _serialize_related_model(self, model_instance, field):
        if isinstance(model_instance, Security):
            return {'lookup': 'enigma_id', 'value': model_instance.enigma_id}

        if isinstance(model_instance, Broker):
            return {'lookup': 'csd_code', 'value': model_instance.csd_code}

        if isinstance(model_instance, Portfolio):
            return {'lookup': 'uuid', 'value': str(model_instance.uuid)}

        if isinstance(model_instance, Receivable):
            return {
                'lookup': 'causal_action_uuid',
                'value': str(model_instance.causal_action.uuid),
            }

        if isinstance(model_instance, BaseAction):
            return {'lookup': 'uuid', 'value': str(model_instance.uuid)}

        raise CommandError(
            (
                'Unsupported related model {model} on field {field_name}; '
                'add a stable lookup before exporting this action'
            ).format(
                model=model_instance.__class__.__name__,
                field_name=field.name,
            )
        )

    def _deserialize_field(self, value, field, portfolio):
        if value is None:
            return None

        if field.name == 'portfolio':
            return portfolio

        if field.is_relation:
            return self._deserialize_related_field(value, field, portfolio)

        return self._deserialize_value(value)

    def _deserialize_related_field(self, value, field, portfolio):
        if field.related_model is Security:
            return self._get_security(value, field.name)

        if field.related_model is Broker:
            return self._get_broker(value, field.name)

        if field.related_model is Portfolio:
            return portfolio

        if field.related_model is Receivable:
            return self._get_receivable(value, portfolio, field.name)

        if field.related_model is BaseAction:
            return self._get_base_action(value, portfolio, field.name)

        raise CommandError(
            (
                'Unsupported related field {field_name} pointing to {model}; '
                'add a stable restore lookup before importing this action'
            ).format(
                field_name=field.name,
                model=field.related_model.__name__,
            )
        )

    def _get_security(self, value, field_name):
        self._validate_lookup(value, 'enigma_id', field_name)
        sec_repo = SecurityRepository()
        try:
            return sec_repo.get_by_enigma_id(value['value'])
        except KeyError as error:
            raise CommandError(
                (
                    'Security with enigma_id {enigma_id} does not exist for field '
                    '{field_name}'
                ).format(enigma_id=value['value'], field_name=field_name)
            ) from error

    def _get_broker(self, value, field_name):
        self._validate_lookup(value, 'csd_code', field_name)
        broker_repo = BrokerRepository()

        try:
            return broker_repo.get_by_csd_code(value['value'])
        except KeyError as error:
            raise CommandError(
                (
                    'Broker with csd_code {csd_code} does not exist for field '
                    '{field_name}'
                ).format(csd_code=value['value'], field_name=field_name)
            ) from error

    def _get_receivable(self, value, portfolio, field_name):
        self._validate_lookup(value, 'causal_action_uuid', field_name)
        try:
            return Receivable.objects.get(
                portfolio=portfolio,
                causal_action__uuid=value['value'],
            )
        except Receivable.DoesNotExist as error:
            raise CommandError(
                (
                    'Receivable for causal action uuid {uuid} does not exist for '
                    'field {field_name}'
                ).format(uuid=value['value'], field_name=field_name)
            ) from error

    def _get_base_action(self, value, portfolio, field_name):
        self._validate_lookup(value, 'uuid', field_name)
        try:
            return BaseAction.objects.get(portfolio=portfolio, uuid=value['value'])
        except BaseAction.DoesNotExist as error:
            raise CommandError(
                'Action with uuid {uuid} does not exist for field {field_name}'.format(
                    uuid=value['value'], field_name=field_name
                )
            ) from error

    def _validate_lookup(self, value, lookup, field_name):
        if not isinstance(value, dict) or value.get('lookup') != lookup:
            raise CommandError(
                f'Field {field_name} must be restored by {lookup}, got {value}'
            )

    def _deserialize_value(self, value):
        if not isinstance(value, str):
            return value

        parsed_date = parse_date(value)
        if parsed_date is not None:
            return parsed_date

        parsed_datetime = parse_datetime(value)
        if parsed_datetime is not None:
            return parsed_datetime

        return value

    def _sort_actions_for_restore(self, actions):
        return sorted(actions, key=self._get_restore_sort_key)

    def _get_restore_sort_key(self, action):
        checkout_action_types = {
            'checkout_and_deposit',
            'checkout_and_withdrawal',
        }
        if action['action_type'] in checkout_action_types:
            return 1, action['fields']['datetime']
        return 0, action['fields']['datetime']

    def _get_model_label(self, model_class):
        return f'{model_class._meta.app_label}.{model_class.__name__}'

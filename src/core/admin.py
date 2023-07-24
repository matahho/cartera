from typing import Optional

from django.conf import settings
from django.contrib.admin import ModelAdmin
from django.core.exceptions import FieldDoesNotExist
from django.db.models.constants import LOOKUP_SEP
from django.apps import apps as django_apps
from django.db import models
from django.utils.text import (
    smart_split,
    unescape_string_literal,
)
from django.contrib.admin.utils import lookup_spawns_duplicates

from core.utils.persian import get_full_terms


def split_expression(search_field: str) -> tuple[list[str], str]:
    """
    This method takes a search field and split it to list of fields and a search symbol

    >>> split_expression('@security__symbol')
    (['security', 'symbol'], '@')
    """
    search_symbol = ''
    if search_field.startswith(('^', '=', '@')):
        search_symbol = search_field[0]
    fields = search_field.split('__')

    return fields, search_symbol


def find_model_by_name(model_name: str) -> Optional[models.Model]:
    """Find model by name between all models in installed apps"""
    all_models = django_apps.get_models()
    for model in all_models:
        if model.__name__.lower() == model_name.lower():
            return model

    return None


def find_composite(fields: list[str]) -> Optional[str]:
    """
    Return the composite field in expression if it exists

    >>> find_composite(['security', 'symbol'])
    'security'
    >>> find_composite(['last_capital'])
    'None'
    """
    for field in fields:
        if field in settings.COMPOSITE_MODELS:
            return field

    return None


def rebuild_expressions(fields: list[str], foreign_key_field: str, search_symbol: str) -> tuple[str, str]:
    """
    Return two expression. One to filter on Composite model,
    another one to filter returned IDs from last filter on queryset
    :param fields: splited search expression
    :param search_symbol: can be '@', '=', or '^'

    >>> rebuild_expressions(['security', 'symbol'], 'security', '@')
    ('security', '@symbol')
    >>> rebuild_expressions(['raise_in_capital', 'security', 'symbol'], 'security', '@')
    ('raise_in_capital__security', '@symbol')
    """
    field_index = fields.index(foreign_key_field)
    return '__'.join(fields[:field_index + 1]), search_symbol + '__'.join(fields[field_index + 1:])


class CarteraAdmin(ModelAdmin):
    """
    Admin class for the local database's models.
    Since `LogEntry` is routed to the core's database, local models admin should avoid
    creating any logs. See `DatabaseRouter` for more information.
    """

    readonly_fields = ['created', 'modified']

    def log_addition(self, request, object, message):
        return None

    def log_change(self, request, object, message):
        return None

    def log_deletion(self, request, object, object_repr):
        return None

    @staticmethod
    def create_term_queries(search_term: str, orm_lookups: list) -> list[models.Q]:
        """
        Creates term queries for persian arabic combination of search term
        :param search_term: the string client searched for
        :param orm_lookups: list of orm_lookups such as ['security_id__in', 'last_capital__icontains']
        :return: list of model Q term queries
        """
        term_queries = []
        for bit in smart_split(search_term):

            # if bit is string literal
            # which in a = '"example"' means the string value <"example"> is string literal,
            # but b = "another example" string value <another example> is not string literal
            if bit.startswith(('"', "'")) and bit[0] == bit[-1]:
                bit = unescape_string_literal(bit)

            persian_arabic_bits = get_full_terms([bit])
            # OR all occurrence of same bit in search_field columns like
            # Q(a=bit[persian]) | Q(b=bit[persian) | Q(a=bit[arabic]) | Q(b=bit[arabic])
            # bit is various arabic-persian form of original bit
            or_queries = models.Q.create(
                [(orm_lookup, bit) for orm_lookup in orm_lookups for bit in persian_arabic_bits],
                connector=models.Q.OR,
            )
            term_queries.append(or_queries)

        return term_queries

    def get_search_results(self, request, queryset, search_term):
        """
        Return a tuple containing a queryset to implement the search
        and a boolean indicating if the results may contain duplicates.
        This method first realize if there is any composite foreign key is in search field.
        If there is, it searches through the composite foreign key model in another database and
        make a list of IDs that matches the search. Then search the foreign key IDs and return the result.
        Moreover, it searches for every persian-arabic combination of the search term.
        """

        # django default construct_search function, which is in parents get_search_results method.
        # we can't reuse function inside method, so we have to copy this function here
        # Apply keyword searches.
        def construct_search(field_name):
            if field_name.startswith("^"):
                return "%s__istartswith" % field_name[1:]
            elif field_name.startswith("="):
                return "%s__iexact" % field_name[1:]
            elif field_name.startswith("@"):
                return "%s__search" % field_name[1:]
            # Use field_name if it includes a lookup.
            opts = queryset.model._meta
            lookup_fields = field_name.split(LOOKUP_SEP)
            # Go through the fields, following all relations.
            prev_field = None
            for path_part in lookup_fields:
                if path_part == "pk":
                    path_part = opts.pk.name
                try:
                    field = opts.get_field(path_part)
                except FieldDoesNotExist:
                    # Use valid query lookups.
                    if prev_field and prev_field.get_lookup(path_part):
                        return field_name
                else:
                    prev_field = field
                    if hasattr(field, "path_infos"):
                        # Update opts to follow the relation.
                        opts = field.path_infos[-1].to_opts
            # Otherwise, use the field with icontains.
            return "%s__icontains" % field_name

        may_have_duplicates = False
        search_fields = self.get_search_fields(request)
        if search_fields and search_term:
            orm_lookups = []
            search_by_ids_query = []
            for search_field in search_fields:
                fields, search_symbol = split_expression(str(search_field))
                possible_foreign_key_model_name = find_composite(fields)
                if possible_foreign_key_model_name:
                    expression_before_composite_foreign_key, expression_on_composite_foreign_key = rebuild_expressions(
                        fields, possible_foreign_key_model_name, search_symbol
                    )
                    # the lookup we use to find IDs from external model. lhs: left hand side
                    lhs_lookup_on_composite_model = construct_search(expression_on_composite_foreign_key)
                    model = find_model_by_name(possible_foreign_key_model_name)
                    term_queries = self.create_term_queries(search_term, [lhs_lookup_on_composite_model])

                    ids = list(model.objects.filter(
                        models.Q.create(term_queries, connector=models.Q.AND)
                    ).values_list('id', flat=True))
                    # the lookup we use to search by IDs on internal model
                    lhs_lookup_for_ids = '%s_id__in' % expression_before_composite_foreign_key
                    # for instance: [(security_id__in, [23, 72, 198])]
                    search_by_ids_query = [(lhs_lookup_for_ids, ids)]
                else:
                    orm_lookups.append(construct_search(str(search_field)))

            term_queries = self.create_term_queries(search_term, orm_lookups)

            # AND all bits to make sure all bits are occurred together in a column
            # Q(
            #   Q( a=bit[0][persian] ) | Q( b=bit[0][persian] ) | Q( a=bit[0][arabic] ) | Q( b=bit[0][arabic] )
            # ),
            # Q(
            #   Q( a=bit[1][persian] ) | Q( b=bit[1][persian] ) | Q( a=bit[1][arabic] ) | Q( b=bit[1][arabic] )
            # )
            term_and_ids_queries = [models.Q.create(term_queries, connector=models.Q.AND)]

            # OR id__in=[IDs] with last query in last step
            queryset = queryset.filter(
                models.Q.create(term_and_ids_queries + search_by_ids_query, connector=models.Q.OR)
            )

            may_have_duplicates |= any(
                lookup_spawns_duplicates(self.opts, search_spec)
                for search_spec in orm_lookups
            )
        return queryset, may_have_duplicates

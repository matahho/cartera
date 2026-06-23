from django.utils import timezone

from securities.query_utils.base import BaseSecurityQueryUtils
from securities.query_utils.options_query_utils import OptionQueryUtils
from securities.query_utils.stock_query_utils import StockQueryUtils
from securities.query_utils.stock_right_query_utils import StockRightQueryUtils
import pytest


class TestQueryUtils:
    @pytest.mark.django_db()
    def test_allActionsExists_callQuerySetForEachAction_exactlyOneActionReturnedForEach(
        self, all_actions
    ):
        query_util_classes = [OptionQueryUtils, StockQueryUtils, StockRightQueryUtils]
        assert len(BaseSecurityQueryUtils.__subclasses__()) == len(query_util_classes)

        for query_util_subclass in query_util_classes:
            for action in all_actions:
                try:
                    method_sec_field_name_tuple = (
                        query_util_subclass.QUERY_METHODS_AND_SECURITY_FIELD_REGISTRY[
                            action.action_type
                        ]
                    )
                except KeyError:
                    raise AssertionError(
                        f'Make sure to add {action.__class__.__name__} to {query_util_subclass.__name__}'
                    )
                if method_sec_field_name_tuple:
                    method = getattr(
                        query_util_subclass, method_sec_field_name_tuple[0]
                    )
                    action_objs = method(
                        action.portfolio,
                        [query_util_subclass.get_related_security_of_action(action)],
                        timezone.now(),
                        True,
                    )
                    assert len(action_objs) == 1

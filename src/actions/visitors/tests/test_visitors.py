import importlib
import os

import pytest
from django.contrib.admin.sites import AlreadyRegistered

from actions.visitors.base_visitor import BaseVisitor
from core.settings.base import BASE_DIR

EXCLUDE_DIRS = ['migrations', 'venv', '__pycache__']


class TestVisitors:
    @pytest.mark.django_db()
    def test_allVisitorsRetrived_checkIfAllActionImplementAllVisitors_allOK(
        self, all_actions
    ):
        visitor_classes = self.__find_and_import_all_subclasses_of_base_visitor()
        assert visitor_classes, 'No visitor classes found'
        for subclass in BaseVisitor.__subclasses__():
            visitor = subclass()
            for action in all_actions:
                action.accept(visitor)

    def __find_and_import_all_subclasses_of_base_visitor(self):
        subclasses = BaseVisitor.__subclasses__()
        for root, dirs, files in os.walk(BASE_DIR):
            dirs[:] = [d for d in dirs if d not in EXCLUDE_DIRS]

            for file in files:
                if 'visitor' in file:
                    module_name = os.path.splitext(file)[0]

                    try:
                        module_spec = importlib.util.spec_from_file_location(
                            module_name, os.path.join(root, file)
                        )
                        module = importlib.util.module_from_spec(module_spec)
                        module_spec.loader.exec_module(module)

                        for name in dir(module):
                            obj = getattr(module, name)
                            if (
                                isinstance(obj, type)
                                and issubclass(obj, BaseVisitor)
                                and obj not in subclasses
                            ):
                                subclasses.append(obj)

                    except (RuntimeError, AlreadyRegistered):
                        pass
        return BaseVisitor.__subclasses__()

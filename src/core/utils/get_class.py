#!/usr/bin/env python
# vim: ts=4 sw=4 et
from importlib import import_module


def get_classes(module, superclass=None):
    if isinstance(module, str):
        module = import_module(module)

    objects = []
    for name in dir(module):
        if not name.startswith("_"):
            objects.append(getattr(module, name))

    classes = []
    for obj in objects:
        if isinstance(obj, type) and (obj.__module__.startswith(module.__name__)):
            classes.append(obj)

    if superclass is not None:
        classes = list(filter(lambda cls: issubclass(cls, superclass), classes))

    return classes

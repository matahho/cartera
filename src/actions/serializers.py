import copy
import traceback

from django.db import transaction
from rest_framework import serializers
from rest_framework.serializers import raise_errors_on_nested_writes
from rest_framework.utils import model_meta

from actions.models import ActorChoice, BaseAction
from actions.reapply_meetings import reapply_meetings_side_effect


class ManualActionModelSerializer(serializers.ModelSerializer):
    def create(self, validated_data):
        raise_errors_on_nested_writes('create', self, validated_data)

        ModelClass = self.Meta.model

        # Remove many-to-many relationships from validated_data.
        # They are not valid arguments to the default `.create()` method,
        # as they require that the instance has already been saved.
        info = model_meta.get_field_info(ModelClass)
        many_to_many = {}
        for field_name, relation_info in info.relations.items():
            if relation_info.to_many and (field_name in validated_data):
                many_to_many[field_name] = validated_data.pop(field_name)

        try:
            # TODO We change these lines only to call `set_actor`. Any improvement or better solution is welcome.
            instance = ModelClass(**validated_data)
            instance.set_actor(ActorChoice.MANUAL)
            instance.save()
        except TypeError:
            tb = traceback.format_exc()
            msg = (
                'Got a `TypeError` when calling `%s.%s.create()`. '
                'This may be because you have a writable field on the '
                'serializer class that is not a valid argument to '
                '`%s.%s.create()`. You may need to make the field '
                'read-only, or override the %s.create() method to handle '
                'this correctly.\nOriginal exception was:\n %s'
                % (
                    ModelClass.__name__,
                    ModelClass._default_manager.name,
                    ModelClass.__name__,
                    ModelClass._default_manager.name,
                    self.__class__.__name__,
                    tb,
                )
            )
            raise TypeError(msg)

        # Save many-to-many relationships after the instance is created.
        if many_to_many:
            for field_name, value in many_to_many.items():
                field = getattr(instance, field_name)
                field.set(value)

        return instance

    def update(self, instance: BaseAction, validated_data):
        instance.set_actor(ActorChoice.MANUAL)
        return super().update(instance, validated_data)


class ManualActionWithMeetingSideEffectModelSerializer(ManualActionModelSerializer):
    def create(self, validated_data):
        with transaction.atomic():
            instance = super().create(validated_data)
            reapply_meetings_side_effect(instance)
            return instance

    def update(self, instance: BaseAction, validated_data):
        with transaction.atomic():
            old_instance = copy.deepcopy(instance)
            instance = super().update(instance, validated_data)
            reapply_meetings_side_effect(
                self._get_reapply_action_instance(instance, old_instance)
            )
            return instance

    def _get_reapply_action_instance(
        self, instance: BaseAction, old_instance: BaseAction
    ):
        if instance.datetime.date() > old_instance.datetime.date():
            return old_instance
        return instance

from django.forms import (
    Form,
    ModelChoiceField,
    Select,
    ChoiceField,
)
from django.utils.translation import gettext_lazy as _l

from accounting.models.entity import EntityModel
from accounting.models.journal_entry import JournalEntryModel
from accounting.settings import DJANGO_LEDGER_FORM_INPUT_CLASSES


class EntityFilterForm(Form):
    entity_model = ModelChoiceField(
        queryset=EntityModel.objects.none(),
        widget=Select(
            attrs={
                'class': DJANGO_LEDGER_FORM_INPUT_CLASSES
                + ' djetler-set-entity-form-input',
            }
        ),
    )

    def __init__(
        self, *args, user_model, current_entity_uuid=None, form_id=None, **kwargs
    ):
        super().__init__(*args, **kwargs)
        self.USER_MODEL = user_model
        self.form_id = form_id
        self.fields['entity_model'].queryset = EntityModel.objects.for_user(
            user_model=self.USER_MODEL
        ).only('slug', 'name')
        if form_id:
            self.fields['entity_model'].widget.attrs[
                'class'
            ] += f' djetler-default-entity-input-{self.form_id}'

        if current_entity_uuid:
            self.initial = {'entity_model': current_entity_uuid}


class ActivityFilterForm(Form):
    CHOICES = [('all', _l('All'))] + JournalEntryModel.ACTIVITIES
    activity = ChoiceField(
        choices=CHOICES,
        label=_l('Activity'),
        initial='all',
        widget=Select(
            attrs={
                'class': DJANGO_LEDGER_FORM_INPUT_CLASSES
                + ' is-small djetler-activity-select-form-input',
            }
        ),
    )

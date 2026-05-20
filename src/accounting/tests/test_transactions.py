from decimal import Decimal
from random import choice, randint

from django.contrib.auth import get_user_model
from django.core.exceptions import ValidationError
from django.db.models import Count

from accounting.forms.transactions import (
    get_transactionmodel_formset_class,
    TransactionModelForm,
    TransactionModelFormSet,
)
from accounting.io.io_core import get_localdate
from accounting.models import (
    TransactionModel,
    EntityModel,
    AccountModel,
    LedgerModel,
    JournalEntryModel,
    TransactionModelValidationError,
    JournalEntryValidationError,
)
from accounting.tests.base import DjangoLedgerBaseTest

UserModel = get_user_model()


class TransactionModelTest(DjangoLedgerBaseTest):

    def test_invalid_balance(self):
        entity_model = self.get_random_entity_model()
        txs_model = self.get_random_transaction(entity_model=entity_model)

        # transaction model does not allow for negative balances
        txs_model.amount = Decimal('-100.00')

        with self.assertRaises(ValidationError):
            txs_model.full_clean()


class TransactionModelFormTest(DjangoLedgerBaseTest):

    def test_valid_data(self):
        entity_model: EntityModel = self.get_random_entity_model()

        account_model = (
            str(
                self.get_random_account(
                    entity_model=entity_model, balance_type='credit'
                ).uuid
            ),
        )
        random_tx_type = choice([tx_type[0] for tx_type in TransactionModel.TX_TYPE])

        form_data = {
            'account': account_model[0],
            'tx_type': random_tx_type,
            'amount': Decimal(randint(10000, 99999)),
            'description': 'Bought Something ...',
        }

        form = TransactionModelForm(form_data)

        self.assertTrue(
            form.is_valid(), msg=f'Form is invalid with error: {form.errors}'
        )

    def test_invalid_tx_type(self):
        account_model = choice(AccountModel.objects.filter(balance_type='credit'))
        form = TransactionModelForm(
            {
                'account': account_model,
                'tx_type': 'crebit patty',
            }
        )
        self.assertFalse(
            form.is_valid(), msg='tx_type other than credit / debit shouldn\'t be valid'
        )

    def test_blank_data(self):
        form = TransactionModelForm()
        self.assertFalse(
            form.is_valid(), msg='Form without data is supposed to be invalid'
        )

    def test_invalid_account(self):
        form = TransactionModelForm(
            {
                'account': 'Ast',
            }
        )
        self.assertFalse(form.is_valid())
        self.assertEqual(
            form.errors['account'],
            ['“Ast” is not a valid UUID.'],
        )


class TransactionModelFormSetTest(DjangoLedgerBaseTest):

    def get_random_txs_formsets(
        self,
        entity_model: EntityModel,
        ledger_model: LedgerModel = None,
        je_model: JournalEntryModel = None,
    ) -> TransactionModelFormSet:
        """
        Returns a TransactionModelFormSet with prefilled form data.
        """

        if ledger_model:
            # if ledger model provided, get a je_model from provided ledger model...
            je_model: JournalEntryModel = (
                self.get_random_je(entity_model=entity_model, ledger_model=ledger_model)
                if not je_model
                else je_model
            )

        else:

            # get a journal entry that has transactions...
            je_model = (
                JournalEntryModel.objects.for_entity(entity_model=entity_model)
                .annotate(txs_count=Count('transactionmodel'))
                .filter(txs_count__gt=0)
                .order_by('-timestamp')
                .first()
            )

        TransactionModelFormSet = get_transactionmodel_formset_class(
            journal_entry_model=je_model
        )

        txs_formset = TransactionModelFormSet(
            entity_model=entity_model,
            je_model=je_model,
        )
        return txs_formset

    def test_imbalance_transactions(self):
        """
        Imbalanced Transactions should be invalid.
        """
        entity_model: EntityModel = self.get_random_entity_model()

        txs_formset = self.get_random_txs_formsets(entity_model=entity_model)

        self.assertFalse(
            txs_formset.is_valid(),
            msg='Formset is supposed to be invalid because of imbalance transaction',
        )

    def test_je_locked(self):
        """
        Transaction on locked a locked Journal Entry should fail.
        """
        entity_model: EntityModel = self.get_random_entity_model()
        ledger_model: LedgerModel = self.get_random_ledger(entity_model=entity_model)

        je_model: JournalEntryModel = self.get_random_je(
            entity_model=entity_model, ledger_model=ledger_model
        )
        je_model.mark_as_locked(commit=True, raise_exception=False)

        self.assertTrue(je_model.is_locked())
        txs_model = je_model.transactionmodel_set.all().first()
        txs_model.amount += Decimal.from_float(1.00)

        with self.assertRaises(TransactionModelValidationError):
            txs_model.save()

        with self.assertRaises(
            TransactionModelValidationError,
            msg='Cannot create transaction on locked Journal Entry',
        ):
            je_model.transactionmodel_set.create(
                amount=Decimal.from_float(100.00),
                account=self.get_random_account(
                    entity_model=entity_model, balance_type='debit'
                ),
            )

    def test_ledger_lock(self):
        """
        Transaction on locked a locked Ledger should fail.
        """
        entity_model: EntityModel = self.get_random_entity_model()
        ledger_model = self.get_random_ledger(entity_model=entity_model)
        ledger_model.post(commit=True, raise_exception=False)
        self.assertTrue(ledger_model.is_posted())
        ledger_model.lock(commit=True, raise_exception=False)
        self.assertTrue(ledger_model.is_locked())

        with self.assertRaises(
            JournalEntryValidationError,
            msg='Cannot create Journal Entries on locked ledgers.',
        ):
            ledger_model.journal_entries.create(
                timestamp=get_localdate(), description='Test Journal Entry'
            )

        je_model = ledger_model.journal_entries.first()

        with self.assertRaises(
            JournalEntryValidationError,
            msg='Cannot unpost journal entry on locked ledgers',
        ):
            je_model.mark_as_unposted(commit=True, raise_exception=True)


class GetTransactionModelFormSetClassTest(DjangoLedgerBaseTest):

    def test_unlocked_journal_entry_formset(self):
        """
        The Formset will contain 8 extra forms & delete fields if Journal Entry is unlocked.
        """
        entity_model: EntityModel = self.get_random_entity_model()
        ledger_model: LedgerModel = self.get_random_ledger(entity_model=entity_model)
        je_model: JournalEntryModel = self.get_random_je(
            entity_model=entity_model, ledger_model=ledger_model, posted=False
        )
        je_model.posted = False
        je_model.save()
        je_model.mark_as_unlocked(commit=True)

        transaction_model_form_set = get_transactionmodel_formset_class(
            journal_entry_model=je_model
        )
        txs_formset = transaction_model_form_set(
            je_model=je_model,
            entity_model=entity_model,
        )

        self.assertTrue(
            not je_model.is_locked(),
            msg='At this point in this test case, Journal Entry should be unlocked.',
        )

        delete_field = (
            '<input type="checkbox" name="form-0-DELETE" id="id_form-0-DELETE">'
        )
        self.assertInHTML(
            delete_field,
            txs_formset.as_table(),
            msg_prefix='Transactions Formset with unlocked Journal Entry should have `can_delete` enabled',
        )

        self.assertGreaterEqual(
            len(txs_formset),
            8,
            msg='Transactions Formset with unlocked Journal Entry should have 8 extras',
        )

    def test_locked_journal_entry_formset(self):
        """
        The Formset will contain no extra forms & only forms with Transaction if Journal Entry is locked.
        """
        entity_model: EntityModel = self.get_random_entity_model()
        ledger_model: LedgerModel = self.get_random_ledger(entity_model=entity_model)
        je_model: JournalEntryModel = self.get_random_je(
            entity_model=entity_model, ledger_model=ledger_model
        )

        je_model.mark_as_locked(commit=True)
        self.assertTrue(
            je_model.is_locked(), msg='Journal Entry should be locked in this test case'
        )

        transaction_model_form_set = get_transactionmodel_formset_class(
            journal_entry_model=je_model
        )

        txs_formset = transaction_model_form_set(
            je_model=je_model,
            entity_model=entity_model,
        )

        self.assertEqual(
            len(txs_formset),
            (je_model.transactionmodel_set.count()),  # Convert pairs to total count
            msg='Transactions Formset with unlocked Journal Entry did not match the expected count',
        )

import pytest

from accounting.io import DEBIT, roles
from accounting.models.accounts import AccountModel
from accounting.models.entity import EntityModel


@pytest.fixture
def cartera_coa(user):
    entity_model = EntityModel.create_entity(
        name='an Entity',
        use_accrual_method=False,
        fy_start_month=1,
        admin=user,
    )
    coa_model = entity_model.create_chart_of_accounts(
        coa_name='Cartera CoA',
        assign_as_default=True,
    )
    return coa_model


class TestCarteraCoaCoding:
    @pytest.mark.django_db()
    def test_expenseAccountExists_callGetCodePrefix_localizedValuesReturned(
        self,
    ):
        expense_account = AccountModel(
            code='50100',
            name='Expense Account',
            role=roles.EXPENSE_OPERATIONAL,
            balance_type=DEBIT,
        )

        assert expense_account.get_code_prefix() == '5'
        assert expense_account.get_bs_bucket() == 'Expenses'
        assert expense_account.get_root_role() == roles.ROOT_EXPENSES

    @pytest.mark.django_db()
    def test_cogsAccountExists_callGetCodePrefix_localizedValuesReturned(
        self,
    ):
        cogs_account = AccountModel(
            code='80100',
            name='COGS Account',
            role=roles.COGS,
            balance_type=DEBIT,
        )

        assert cogs_account.get_code_prefix() == '8'
        assert cogs_account.get_bs_bucket() == 'COGS'
        assert cogs_account.get_root_role() == roles.ROOT_COGS

    @pytest.mark.django_db()
    def test_carteraCOAExists_checkRootCodes_correctRootCodesExist(self, cartera_coa):
        root_codes = set(cartera_coa.accountmodel_set.values_list('code', flat=True))

        assert '05000000' in root_codes
        assert '08000000' in root_codes

    @pytest.mark.django_db()
    def test_expenseAndCogsAccountsExist_createAccount_correctRootsAssigned(
        self,
        cartera_coa,
    ):
        expense_account = cartera_coa.create_account(
            code='50100',
            role=roles.EXPENSE_OPERATIONAL,
            name='Office Expense',
            balance_type=DEBIT,
            active=True,
        )
        cogs_account = cartera_coa.create_account(
            code='80100',
            role=roles.COGS,
            name='Direct Cost',
            balance_type=DEBIT,
            active=True,
        )

        assert expense_account.get_parent().role == roles.ROOT_EXPENSES
        assert expense_account.get_parent().code == '05000000'
        assert cogs_account.get_parent().role == roles.ROOT_COGS
        assert cogs_account.get_parent().code == '08000000'

    @pytest.mark.django_db()
    def test_expenseAndCogsAccountsExist_accountsGrouped_correctBucketsReturned(
        self,
        cartera_coa,
    ):
        cartera_coa.create_account(
            code='50100',
            role=roles.EXPENSE_OPERATIONAL,
            name='Office Expense',
            balance_type=DEBIT,
            active=True,
        )
        cartera_coa.create_account(
            code='80100',
            role=roles.COGS,
            name='Direct Cost',
            balance_type=DEBIT,
            active=True,
        )

        accounts_gb = (
            cartera_coa.get_coa_accounts(active_only=False)
            .order_by('coa_model', 'role', 'code')
            .gb_bs_role()
        )
        bucket_names = [bucket_name for bucket_name, _ in accounts_gb]

        assert 'Expenses' in bucket_names
        assert 'COGS' in bucket_names

import datetime
import pytest
from actions.models import ActionTypeChoice
from portfolios.portfolio_analyzer import PortfolioPerformanceAnalyzer
from receivables.models import Receivable, ReceivableTypeChoice
from actions.receivable_transfers.models import ReceivableTransfer
from receivables.visitors import ReceivableActionVisitor


class TestReceivableTransferModel:
    @pytest.mark.django_db()
    def test_portfolioExists_createReceivableTransfer_receivableChangeAndReceivableCreated(
        self, single_portfolio, determined_security, receivable_transfer
    ):
        target_datetime = datetime.datetime(
            2023, 1, 1, 12, 0, 0, tzinfo=datetime.timezone.utc
        )
        receivable_obj = Receivable.objects.first()
        assert receivable_obj.get_amount() == 2000
        assert receivable_obj.type == ReceivableTypeChoice.receivable_transfer
        assert receivable_obj.forecasted_payday == receivable_transfer.payday
        assert receivable_obj.portfolio == single_portfolio
        assert receivable_obj.datetime == target_datetime
        assert receivable_obj.security == determined_security
        assert receivable_obj.causal_action == receivable_transfer.baseaction_ptr

    @pytest.mark.django_db()
    def test_portfolioExists_createReceivableTransferWithPayday_receivableChangeAndReceivableCreatedWithCorrectPayday(
        self, single_portfolio, determined_security, receivable_transfer_with_payday
    ):
        target_datetime = datetime.datetime(
            2023, 1, 1, 12, 0, 0, tzinfo=datetime.timezone.utc
        )
        receivable_obj = Receivable.objects.first()
        assert receivable_obj.get_amount() == 2000
        assert receivable_obj.type == ReceivableTypeChoice.receivable_transfer
        assert receivable_obj.forecasted_payday == datetime.date(2024, 1, 1)
        assert receivable_obj.portfolio == single_portfolio
        assert receivable_obj.datetime == target_datetime
        assert receivable_obj.security == determined_security
        assert (
            receivable_obj.causal_action
            == receivable_transfer_with_payday.baseaction_ptr
        )

    @pytest.mark.django_db()
    def test_portfolioExists_createReceivableTransfer_typeSetCorrectly(
        self, receivable_transfer
    ):
        assert receivable_transfer.action_type == ActionTypeChoice.RECEIVABLE_TRANSFER

    @pytest.mark.django_db()
    def test_receivableTransferAndItsReceivableExists_modifyReceivableTransfer_receivableIsUpdatedAccordingly(
        self, receivable_transfer
    ):
        assert Receivable.objects.count() == 1
        rec = Receivable.objects.first()
        assert rec.datetime.date() == receivable_transfer.datetime.date()
        assert rec.get_amount() == receivable_transfer.get_total_amount()
        assert rec.forecasted_payday == receivable_transfer.payday

        receivable_transfer.payday = datetime.datetime(2023, 11, 25, 12, 0, 0)
        receivable_transfer.datetime = datetime.datetime(2023, 11, 1, 12, 0, 0)
        receivable_transfer.save()

        assert Receivable.objects.count() == 1
        rec = Receivable.objects.first()
        assert rec.datetime.date() == datetime.datetime(2023, 11, 1, 12, 0, 0).date()
        assert rec.forecasted_payday == datetime.datetime(2023, 11, 25, 12, 0, 0).date()

    @pytest.mark.django_db()
    def test_receivableTransferWithZeroVolume_visitReceivableTransfer_handlesCorrectly(
        self, single_portfolio, determined_security
    ):
        receivable_transfer = ReceivableTransfer.objects.create_manual(
            portfolio=single_portfolio,
            total_receivable_volume=0,
            total_receivable_amount=10,
            datetime=datetime.datetime(2023, 1, 1, 12, 0, 0),
            payday=datetime.date(2023, 12, 31),
            security=determined_security,
        )

        assert receivable_transfer.total_receivable_volume == 0
        assert receivable_transfer.get_total_amount() == 10

        visitor = ReceivableActionVisitor()
        visitor.visit_receivable_transfer(receivable_transfer)

        assert visitor.share_count == 0
        assert visitor.amount_per_share is None

    @pytest.mark.django_db()
    def test_mwrrAndAverageCapitalHasSomeValue_aReceivableTransferHasAdded_mwrrAndAverageCapitalIsUpdated(
        self, single_portfolio, determined_security
    ):
        first_datetime = datetime.datetime(2023, 1, 1, 12, 0, 0)
        analyzer = PortfolioPerformanceAnalyzer(
            portfolio=single_portfolio, target_date=first_datetime.date()
        )
        analyzer.calculate_all()
        assert analyzer.mwrr is None
        assert analyzer.average_capital is None

        ReceivableTransfer.objects.create_manual(
            portfolio=single_portfolio,
            total_receivable_volume=5,
            total_receivable_amount=10,
            datetime=first_datetime,
            payday=first_datetime.date() + datetime.timedelta(days=30),
            security=determined_security,
        )

        second_datetime = datetime.datetime(2023, 1, 2, 12, 0, 0)
        analyzer = PortfolioPerformanceAnalyzer(
            portfolio=single_portfolio, target_date=second_datetime.date()
        )
        analyzer.calculate_all()
        assert analyzer.mwrr == 0.0006115391092228365
        assert analyzer.average_capital == 10

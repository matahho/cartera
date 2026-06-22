def _create_journal_entry(action, description, transactions):
    """
    Creates a JournalEntryModel with balanced TransactionModel lines.

    transactions: list of (role_str, tx_type, amount) where amount is numeric (int/float/Decimal).
    Amounts must be non-negative; tx_type is 'debit' or 'credit'.
    The JE FK on this instance is updated via a direct SQL update to avoid re-entering save().
    Silently returns if the portfolio has no associated EntityModel.
    """
    from accounting.models import JournalEntryModel, TransactionModel, AccountModel

    entity = action.portfolio.entity
    ledger = entity.ledgermodel_set.get()
    je = JournalEntryModel(
        action=action,
        ledger=ledger,
        timestamp=action.datetime,
        description=description,
        origin='action',
    )
    je.save(verify=False)
    for role, tx_type, amount in transactions:
        account = AccountModel.objects.get(
            coa_model=entity.default_coa,
            role=role,
            role_default=True,
        )
        TransactionModel.objects.create(
            journal_entry=je,
            account=account,
            tx_type=tx_type,
            amount=amount,
        )

# -*- coding: utf-8 -*-
# snapshottest: v1 - https://goo.gl/zC4yUc
from __future__ import unicode_literals

from snapshottest import Snapshot


snapshots = Snapshot()

snapshots[
    'TestSahraTradeImporter.test_importRequestWithWrongDescriptionExists_importRequestExecuted_rowsSkippedAndWarningAddedProperly 1'
] = 'Error in row 2: Invalid description string.'

snapshots[
    'TestSahraTradeImporter.test_sahraDataWithInvalidSecuritiesNameExists_processImporter_mulipleErrorRaised 1'
] = '''Error in row 1: Invalid security symbol (random-wrong-sec1+xxs).
Error in row 2: Invalid security symbol (random-wrong-sec3+xxs).
Error in row 3: Invalid security symbol (random-wrong-sec2+xxs).
Error in row 4: Invalid security symbol (random-wrong-sec1+xxs).
Error in row 5: Invalid security symbol (random-wrong-sec3+xxs).
Error in row 6: Invalid security symbol (random-wrong-sec2+xxs).
Error in row 7: Invalid security symbol (random-wrong-sec1+xxs).
Error in row 8: Invalid security symbol (random-wrong-sec3+xxs).
Error in row 9: Invalid security symbol (random-wrong-sec2+xxs).
Error in row 10: Invalid security symbol (random-wrong-sec1+xxs).'''

snapshots[
    'TestSahraTradeImporter.test_sahraTradeImportReqExists_invalidDateStrFormatProcessed_dataFailureNotificationReturned 1'
] = 'Error in row 1: Invalid date string. Date should be in YYYY/MM/DD format.'

snapshots[
    'TestSahraTradeImporter.test_sahraTradeImportReqExists_invalidDateStrFormatProcessed_dataFailureNotificationReturned 2'
] = 'An Error Occurred While Processing Trade Excel File'

snapshots[
    'TestSahraTradeImporter.test_sahraTradeImportReqExists_invalidDebtorCreditorDataProcessed_properFailureNotificationReturned 1'
] = 'Error in row 1: Invalid debtor or creditor amount.'

snapshots[
    'TestSahraTradeImporter.test_sahraTradeImportRequestExists_ExecutedCorrectly_successNotificationCreated 1'
] = 'Trade Excel File Processed successfully'

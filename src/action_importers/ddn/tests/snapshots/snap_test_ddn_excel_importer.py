# -*- coding: utf-8 -*-
# snapshottest: v1 - https://goo.gl/zC4yUc
from __future__ import unicode_literals

from snapshottest import Snapshot


snapshots = Snapshot()

snapshots[
    'TestDDNExcelImporter.test_actionsWithCSDTransactionIDExists_actionsImportedWithSameCSDTransactionID_DuplicatedIDsAreNotImpoted 1'
] = '''Error in row 21: Duplicate Action Found Based On CSD Transaction ID: IRP987654321.
Error in row 22: Duplicate Action Found Based On CSD Transaction ID: IRP123.'''

snapshots[
    'TestDDNExcelImporter.test_ddnRequestExists_ddnExecutedCorrectly_successNotificationCreated 1'
] = 'Trade Excel File Processed successfully'

snapshots[
    'TestDDNExcelImporter.test_ddnRequestExists_ddnExecutionFails_failNotificationCreated 1'
] = 'An Error Occurred While Processing Trade Excel File'

snapshots[
    'TestDDNExcelImporter.test_ddnWithAppliDPSAndCapitalRaise_tradesFailedToCreate_noDPSAndCapitalRaiseApplied 1'
] = 'Error in row 1: Invalid security symbol Random.'

snapshots[
    'TestDDNExcelImporter.test_noActionExists_faceWithUnexpectedExceptionInBaseActionSaveMethod_handlerMarkRequestAsFailed 1'
] = 'Unknown error.'

snapshots[
    'TestDDNExcelImporter.test_noActionExists_importActionsUsingDDNimporterWithInvalidDate_noActionCreated 1'
] = 'Error in row 6: Invalid date string.'

snapshots[
    'TestDDNExcelImporter.test_noActionExists_importActionsUsingDDNimporterWithInvalidDate_noActionCreated2 1'
] = 'Error in row 6: Invalid date string.'

snapshots[
    'TestDDNExcelImporter.test_noActionExists_importActionsUsingDDNimporterWithNoSecuritySymbol12CharsAndWrongSymbol_noActionCreated 1'
] = 'Error in row 6: Invalid security symbol Random.'

snapshots[
    'TestDDNExcelImporter.test_noActionExists_importActionsUsingDDNimporterWithWrongPrice_noActionCreated 1'
] = 'Error in row 6: Invalid action type.'

snapshots[
    'TestDDNExcelImporter.test_noActionExists_importActionsUsingDDNimporterWithWrongVolume_noActionCreated 1'
] = 'Error in row 6: Invalid action type.'

snapshots[
    'TestDDNExcelImporter.test_noActionExists_tryToImportExcelWithMultipleErrors_allExceptionsReturned 1'
] = '''Error in row 4: Invalid date string.
Error in row 6: Invalid action type.'''

# -*- coding: utf-8 -*-
# snapshottest: v1 - https://goo.gl/zC4yUc
from __future__ import unicode_literals

from snapshottest import Snapshot


snapshots = Snapshot()

snapshots[
    'TestDaraExcelImporter.test_DaraRequestImportedBefore_tryToCreateItAgain_failed 1'
] = 'Duplicate import request for e4c2ff2e-5a17-448f-aace-56062b7e93a5'

snapshots[
    'TestDaraExcelImporter.test_daraRequestExistsForAPortfolioWhichMultipleUsersHaveAccessToIt_daraExecutedCorrectly_successNotificationCreated 1'
] = 'Dara Excel File Processed successfully'

snapshots[
    'TestDaraExcelImporter.test_daraRequestExists_daraExecutedCorrectly_successNotificationCreated 1'
] = 'Dara Excel File Processed successfully'

snapshots[
    'TestDaraExcelImporter.test_daraRequestExists_daraExecutionFails_failNotificationCreated 1'
] = 'An Error Occurred While Processing Dara Excel File'

snapshots[
    'TestDaraExcelImporter.test_noActionExists_daraImporterFaceWithUnexpectedExceptionInBaseActionSaveMethod_handlerMarkRequestAsFailed 1'
] = 'Unknown error.'

snapshots[
    'TestDaraExcelImporter.test_noActionExists_importActionsUsingDaraimporterWithNoSecuritySymbol_noActionCreated 1'
] = 'Error in row 6: Invalid security symbol .'

snapshots[
    'TestDaraExcelImporter.test_noActionExists_importActionsUsingDaraimporterWithWrongPrice_noActionCreated 1'
] = 'Error in row 6: Invalid total paid.'

snapshots[
    'TestDaraExcelImporter.test_noActionExists_importActionsUsingDaraimporterWithWrongVolume_noActionCreated 1'
] = 'Error in row 6: Invalid security deposit volume.'

snapshots[
    'TestDaraExcelImporter.test_noActionExists_importActionsUsingDaraimporterWithWrongVolume_noActionCreated 2'
] = 'Error in row 6: Invalid security deposit volume.'

snapshots[
    'TestDaraExcelImporter.test_noActionExists_tryToImportDaraExcelWithMultipleErrors_allExceptionsReturned 1'
] = '''Error in row 6: Invalid total paid.
Error in row 11: Invalid total paid.'''

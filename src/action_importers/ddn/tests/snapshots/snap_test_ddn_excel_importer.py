# -*- coding: utf-8 -*-
# snapshottest: v1 - https://goo.gl/zC4yUc
from __future__ import unicode_literals

from snapshottest import Snapshot


snapshots = Snapshot()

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

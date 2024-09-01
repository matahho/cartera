# -*- coding: utf-8 -*-
# snapshottest: v1 - https://goo.gl/zC4yUc
from __future__ import unicode_literals

from snapshottest import Snapshot


snapshots = Snapshot()

snapshots[
    'TestReadNotificationAPI.test_multipleNotificationsExists_readMultipleNotifications_notificationsRead 1'
] = b'{"notification_ids":["f9a81ad9-3a66-4a30-879d-d2aaa58bd400","f9a81ad9-3a66-4a30-879d-d2aaa58bd401"]}'

snapshots[
    'TestReadNotificationAPI.test_unReadNotificationExists_readSingleNotificationWithData_dataIgnored 1'
] = b'{"id":"f9a81ad9-3a66-4a30-879d-d2aaa58bd3ff","message":"notification for portfolio porfto","read_at":"2024-10-10T10:10:10.000010Z","portfolio":{"uuid":"f9a81ad9-3a66-4a30-879d-d2aaa58bd3ff","name":"porfto"}}'

snapshots[
    'TestReadNotificationAPI.test_unReadNotificationExists_readSingleNotificationWithPut_methodNotAllowed 1'
] = b'{"detail":"Method \\"PUT\\" not allowed."}'

snapshots[
    'TestReadNotificationAPI.test_unReadNotificationExists_readSingleNotification_notificationRead 1'
] = b'{"id":"f9a81ad9-3a66-4a30-879d-d2aaa58bd3ff","message":"notification for portfolio porfto","read_at":"2024-10-10T10:10:10.000010Z","portfolio":{"uuid":"f9a81ad9-3a66-4a30-879d-d2aaa58bd3ff","name":"porfto"}}'

snapshots[
    'TestReadNotificationAPI.test_userIsNotOwnerOfNotification_readSingleNotification_errorReturned 1'
] = b'{"detail":"You do not have permission to perform this action."}'

snapshots[
    'TestReadNotificationAPI.test_userNotOwningAllNotifications_readMultipleNotifications_errorReturned 1'
] = b'["Wrong Notification IDs"]'

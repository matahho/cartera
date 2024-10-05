# -*- coding: utf-8 -*-
# snapshottest: v1 - https://goo.gl/zC4yUc
from __future__ import unicode_literals

from snapshottest import Snapshot


snapshots = Snapshot()

snapshots[
    'TestReadNotificationAPI.test_multipleNotificationsExists_readAllNotifications_notificationsRead 1'
] = b'{"updated_count":5}'

snapshots[
    'TestReadNotificationAPI.test_multipleNotificationsExists_readMultipleNotificationsByDateFilter_notificationsRead 1'
] = b'{"updated_count":1}'

snapshots[
    'TestReadNotificationAPI.test_multipleNotificationsExists_readMultipleNotificationsByPortfolioFilter_notificationsRead 1'
] = b'{"updated_count":1}'

snapshots[
    'TestReadNotificationAPI.test_unReadNotificationExists_readSingleNotificationWithData_dataIgnored 1'
] = b'{"id":"f9a81ad9-3a66-4a30-879d-d2aaa58bd3ff","content":"notification for portfolio porfto","read_at":"2024-10-10T10:10:10.000010Z","portfolio":{"uuid":"f9a81ad9-3a66-4a30-879d-d2aaa58bd3ff","name":"porfto"},"created":"2023-10-11T10:10:10Z"}'

snapshots[
    'TestReadNotificationAPI.test_unReadNotificationExists_readSingleNotificationWithPut_methodNotAllowed 1'
] = b'{"detail":"Method \\"PUT\\" not allowed."}'

snapshots[
    'TestReadNotificationAPI.test_unReadNotificationExists_readSingleNotification_notificationRead 1'
] = b'{"id":"f9a81ad9-3a66-4a30-879d-d2aaa58bd3ff","content":"notification for portfolio porfto","read_at":"2024-10-10T10:10:10.000010Z","portfolio":{"uuid":"f9a81ad9-3a66-4a30-879d-d2aaa58bd3ff","name":"porfto"},"created":"2023-10-11T10:10:10Z"}'

snapshots[
    'TestReadNotificationAPI.test_userIsNotOwnerOfNotification_readSingleNotification_errorReturned 1'
] = b'{"detail":"Not found."}'

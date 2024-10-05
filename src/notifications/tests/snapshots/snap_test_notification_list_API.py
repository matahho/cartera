# -*- coding: utf-8 -*-
# snapshottest: v1 - https://goo.gl/zC4yUc
from __future__ import unicode_literals

from snapshottest import Snapshot


snapshots = Snapshot()

snapshots[
    'TestNotificationsAPI.test_notificationsExists_listAPICalledWithPortfolioFilter_correctResponseReturned 1'
] = b'{"count":1,"next":null,"previous":null,"results":[{"id":"f9a81ad9-3a66-4a30-879d-d2aaa58bd400","message":"notification for portfolio porfto0","read_at":null,"portfolio":{"uuid":"f9a81ad9-3a66-4a30-879d-d2aaa58bd400","name":"porfto0"},"created":"2023-10-10T10:10:10Z"}],"total_pages":1}'

snapshots[
    'TestNotificationsAPI.test_notificationsExists_listAPICalledWithTimeFilter_correctResponseReturned 1'
] = b'{"count":1,"next":null,"previous":null,"results":[{"id":"f9a81ad9-3a66-4a30-879d-d2aaa58bd401","message":"notification for portfolio porfto1","read_at":null,"portfolio":{"uuid":"f9a81ad9-3a66-4a30-879d-d2aaa58bd401","name":"porfto1"},"created":"2100-10-10T10:10:10Z"}],"total_pages":1}'

snapshots[
    'TestNotificationsAPI.test_notificationsExists_listAPICalledWithTimeFilter_correctResponseReturned 2'
] = b'{"count":1,"next":null,"previous":null,"results":[{"id":"f9a81ad9-3a66-4a30-879d-d2aaa58bd400","message":"notification for portfolio porfto0","read_at":null,"portfolio":{"uuid":"f9a81ad9-3a66-4a30-879d-d2aaa58bd400","name":"porfto0"},"created":"1980-10-10T10:10:10Z"}],"total_pages":1}'

snapshots[
    'TestNotificationsAPI.test_notificationsExists_listAPICalledWithUnreadFilter_correctResponseReturned 1'
] = b'{"count":4,"next":null,"previous":null,"results":[{"id":"f9a81ad9-3a66-4a30-879d-d2aaa58bd404","message":"notification for portfolio porfto4","read_at":null,"portfolio":{"uuid":"f9a81ad9-3a66-4a30-879d-d2aaa58bd404","name":"porfto4"},"created":"2023-10-10T10:14:10Z"},{"id":"f9a81ad9-3a66-4a30-879d-d2aaa58bd403","message":"notification for portfolio porfto3","read_at":null,"portfolio":{"uuid":"f9a81ad9-3a66-4a30-879d-d2aaa58bd403","name":"porfto3"},"created":"2023-10-10T10:13:10Z"},{"id":"f9a81ad9-3a66-4a30-879d-d2aaa58bd402","message":"notification for portfolio porfto2","read_at":null,"portfolio":{"uuid":"f9a81ad9-3a66-4a30-879d-d2aaa58bd402","name":"porfto2"},"created":"2023-10-10T10:12:10Z"},{"id":"f9a81ad9-3a66-4a30-879d-d2aaa58bd401","message":"notification for portfolio porfto1","read_at":null,"portfolio":{"uuid":"f9a81ad9-3a66-4a30-879d-d2aaa58bd401","name":"porfto1"},"created":"2023-10-10T10:11:10Z"}],"total_pages":1}'

snapshots[
    'TestNotificationsAPI.test_notificationsExists_listAPICalledWithUnreadFilter_correctResponseReturned 2'
] = b'{"count":5,"next":null,"previous":null,"results":[{"id":"f9a81ad9-3a66-4a30-879d-d2aaa58bd404","message":"notification for portfolio porfto4","read_at":null,"portfolio":{"uuid":"f9a81ad9-3a66-4a30-879d-d2aaa58bd404","name":"porfto4"},"created":"2023-10-10T10:14:10Z"},{"id":"f9a81ad9-3a66-4a30-879d-d2aaa58bd403","message":"notification for portfolio porfto3","read_at":null,"portfolio":{"uuid":"f9a81ad9-3a66-4a30-879d-d2aaa58bd403","name":"porfto3"},"created":"2023-10-10T10:13:10Z"},{"id":"f9a81ad9-3a66-4a30-879d-d2aaa58bd402","message":"notification for portfolio porfto2","read_at":null,"portfolio":{"uuid":"f9a81ad9-3a66-4a30-879d-d2aaa58bd402","name":"porfto2"},"created":"2023-10-10T10:12:10Z"},{"id":"f9a81ad9-3a66-4a30-879d-d2aaa58bd401","message":"notification for portfolio porfto1","read_at":null,"portfolio":{"uuid":"f9a81ad9-3a66-4a30-879d-d2aaa58bd401","name":"porfto1"},"created":"2023-10-10T10:11:10Z"},{"id":"f9a81ad9-3a66-4a30-879d-d2aaa58bd400","message":"notification for portfolio porfto0","read_at":"2024-01-01T10:10:10Z","portfolio":{"uuid":"f9a81ad9-3a66-4a30-879d-d2aaa58bd400","name":"porfto0"},"created":"2023-10-10T10:10:10Z"}],"total_pages":1}'

snapshots[
    'TestNotificationsAPI.test_notificationsExists_listAPICalledWithUnreadFilter_correctResponseReturned 3'
] = b'{"count":5,"next":null,"previous":null,"results":[{"id":"f9a81ad9-3a66-4a30-879d-d2aaa58bd404","message":"notification for portfolio porfto4","read_at":null,"portfolio":{"uuid":"f9a81ad9-3a66-4a30-879d-d2aaa58bd404","name":"porfto4"},"created":"2023-10-10T10:14:10Z"},{"id":"f9a81ad9-3a66-4a30-879d-d2aaa58bd403","message":"notification for portfolio porfto3","read_at":null,"portfolio":{"uuid":"f9a81ad9-3a66-4a30-879d-d2aaa58bd403","name":"porfto3"},"created":"2023-10-10T10:13:10Z"},{"id":"f9a81ad9-3a66-4a30-879d-d2aaa58bd402","message":"notification for portfolio porfto2","read_at":null,"portfolio":{"uuid":"f9a81ad9-3a66-4a30-879d-d2aaa58bd402","name":"porfto2"},"created":"2023-10-10T10:12:10Z"},{"id":"f9a81ad9-3a66-4a30-879d-d2aaa58bd401","message":"notification for portfolio porfto1","read_at":null,"portfolio":{"uuid":"f9a81ad9-3a66-4a30-879d-d2aaa58bd401","name":"porfto1"},"created":"2023-10-10T10:11:10Z"},{"id":"f9a81ad9-3a66-4a30-879d-d2aaa58bd400","message":"notification for portfolio porfto0","read_at":"2024-01-01T10:10:10Z","portfolio":{"uuid":"f9a81ad9-3a66-4a30-879d-d2aaa58bd400","name":"porfto0"},"created":"2023-10-10T10:10:10Z"}],"total_pages":1}'

snapshots[
    'TestNotificationsAPI.test_notificationsExists_listAPICalled_correctResponseReturned 1'
] = b'{"count":5,"next":null,"previous":null,"results":[{"id":"f9a81ad9-3a66-4a30-879d-d2aaa58bd404","message":"notification for portfolio porfto4","read_at":null,"portfolio":{"uuid":"f9a81ad9-3a66-4a30-879d-d2aaa58bd404","name":"porfto4"},"created":"2023-10-10T10:14:10Z"},{"id":"f9a81ad9-3a66-4a30-879d-d2aaa58bd403","message":"notification for portfolio porfto3","read_at":null,"portfolio":{"uuid":"f9a81ad9-3a66-4a30-879d-d2aaa58bd403","name":"porfto3"},"created":"2023-10-10T10:13:10Z"},{"id":"f9a81ad9-3a66-4a30-879d-d2aaa58bd402","message":"notification for portfolio porfto2","read_at":null,"portfolio":{"uuid":"f9a81ad9-3a66-4a30-879d-d2aaa58bd402","name":"porfto2"},"created":"2023-10-10T10:12:10Z"},{"id":"f9a81ad9-3a66-4a30-879d-d2aaa58bd401","message":"notification for portfolio porfto1","read_at":null,"portfolio":{"uuid":"f9a81ad9-3a66-4a30-879d-d2aaa58bd401","name":"porfto1"},"created":"2023-10-10T10:11:10Z"},{"id":"f9a81ad9-3a66-4a30-879d-d2aaa58bd400","message":"notification for portfolio porfto0","read_at":null,"portfolio":{"uuid":"f9a81ad9-3a66-4a30-879d-d2aaa58bd400","name":"porfto0"},"created":"2023-10-10T10:10:10Z"}],"total_pages":1}'

snapshots[
    'TestNotificationsAPI.test_userIsNotOwnerOfNotifications_listAPICalled_emptyResponseReturned 1'
] = b'{"count":0,"next":null,"previous":null,"results":[],"total_pages":1}'

# -*- coding: utf-8 -*-
# snapshottest: v1 - https://goo.gl/zC4yUc
from __future__ import unicode_literals

from snapshottest import Snapshot


snapshots = Snapshot()

snapshots[
    'TestNotificationsAPI.test_notificationsExists_listAPICalled_correctResponseReturned 1'
] = b'{"count":5,"next":null,"previous":null,"results":[{"id":"f9a81ad9-3a66-4a30-879d-d2aaa58bd404","message":"notification for portfolio porfto4","read_at":null,"portfolio":{"uuid":"f9a81ad9-3a66-4a30-879d-d2aaa58bd404","name":"porfto4"}},{"id":"f9a81ad9-3a66-4a30-879d-d2aaa58bd403","message":"notification for portfolio porfto3","read_at":null,"portfolio":{"uuid":"f9a81ad9-3a66-4a30-879d-d2aaa58bd403","name":"porfto3"}},{"id":"f9a81ad9-3a66-4a30-879d-d2aaa58bd402","message":"notification for portfolio porfto2","read_at":null,"portfolio":{"uuid":"f9a81ad9-3a66-4a30-879d-d2aaa58bd402","name":"porfto2"}},{"id":"f9a81ad9-3a66-4a30-879d-d2aaa58bd401","message":"notification for portfolio porfto1","read_at":null,"portfolio":{"uuid":"f9a81ad9-3a66-4a30-879d-d2aaa58bd401","name":"porfto1"}},{"id":"f9a81ad9-3a66-4a30-879d-d2aaa58bd400","message":"notification for portfolio porfto0","read_at":null,"portfolio":{"uuid":"f9a81ad9-3a66-4a30-879d-d2aaa58bd400","name":"porfto0"}}],"total_pages":1}'

snapshots[
    'TestNotificationsAPI.test_userIsNotOwnerOfNotifications_listAPICalled_emptyResponseReturned 1'
] = b'{"count":0,"next":null,"previous":null,"results":[],"total_pages":1}'

# -*- coding: utf-8 -*-
# snapshottest: v1 - https://goo.gl/zC4yUc
from __future__ import unicode_literals

from snapshottest import Snapshot


snapshots = Snapshot()

snapshots[
    'TestUnreadNotificationsCountAPI.test_notificationsExists_unreadAPICalledWithDateFilter_correctResponseReturned 1'
] = b'{"count":1}'

snapshots[
    'TestUnreadNotificationsCountAPI.test_notificationsExists_unreadAPICalledWithDateFilter_correctResponseReturned 2'
] = b'{"count":5}'

snapshots[
    'TestUnreadNotificationsCountAPI.test_notificationsExists_unreadAPICalledWithPortfolioFilter_correctResponseReturned 1'
] = b'{"count":0}'

snapshots[
    'TestUnreadNotificationsCountAPI.test_notificationsExists_unreadAPICalledWithPortfolioFilter_correctResponseReturned 2'
] = b'{"count":1}'

snapshots[
    'TestUnreadNotificationsCountAPI.test_notificationsExists_unreadAPICalledWithUnreadFilter_filterIsIgnored 1'
] = b'{"count":5}'

snapshots[
    'TestUnreadNotificationsCountAPI.test_notificationsExists_unreadAPICalled_correctResponseReturned 1'
] = b'{"count":4}'

# -*- coding: utf-8 -*-
# snapshottest: v1 - https://goo.gl/zC4yUc
from __future__ import unicode_literals

from snapshottest import Snapshot


snapshots = Snapshot()

snapshots['TestBrokerAPI.test_someBrokerExists_listAPICalled_allListedCorrectly 1'] = [
    {
        'csd_code': 'CSD Iran code - 0',
        'name': 'Broker 10',
        'oms': 'Sahra',
        'uuid': '55f1362a-4ab9-4121-9b6b-8c515fe71810',
    },
    {
        'csd_code': 'CSD Iran code - 1',
        'name': 'Broker 11',
        'oms': 'Sahra',
        'uuid': '55f1362a-4ab9-4121-9b6b-8c515fe71811',
    },
    {
        'csd_code': 'CSD Iran code - 2',
        'name': 'Broker 12',
        'oms': 'Sahra',
        'uuid': '55f1362a-4ab9-4121-9b6b-8c515fe71812',
    },
    {
        'csd_code': 'CSD Iran code - 3',
        'name': 'Broker 13',
        'oms': 'Sahra',
        'uuid': '55f1362a-4ab9-4121-9b6b-8c515fe71813',
    },
    {
        'csd_code': 'CSD Iran code - 4',
        'name': 'Broker 14',
        'oms': 'Sahra',
        'uuid': '55f1362a-4ab9-4121-9b6b-8c515fe71814',
    },
    {
        'csd_code': 'WITHOUT_OMS',
        'name': 'Broker without OMS',
        'oms': None,
        'uuid': '0dffe1fd-0fb3-4ef8-b303-4100943fc4ba',
    },
    {
        'csd_code': 'DEFAULT_BROKER_CSD_IRAN_CODE',
        'name': 'Enigma Default Broker',
        'oms': 'Sahra',
        'uuid': 'f5cab324-665c-49a7-b4a5-6ba823982251',
    },
]

snapshots[
    'TestBrokerAPI.test_someBrokerWithOMSExists_listBrokersWithHasOMSFilterIsCalled_responseIsFilteredCorrectly 1'
] = [
    {
        'csd_code': 'DEFAULT_BROKER_CSD_IRAN_CODE',
        'name': 'Enigma Default Broker',
        'oms': 'Sahra',
        'uuid': 'f5cab324-665c-49a7-b4a5-6ba823982251',
    }
]

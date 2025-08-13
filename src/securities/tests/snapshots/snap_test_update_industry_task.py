# -*- coding: utf-8 -*-
# snapshottest: v1 - https://goo.gl/zC4yUc
from __future__ import unicode_literals

from snapshottest import Snapshot


snapshots = Snapshot()

snapshots[
    'TestUpdateIndustryTask.test_coreReturnIndustryWithSameIndustryCodeAndDifferentName_taskRun_industryModelUpdateName 1'
] = [
    {'industry_code': '14', 'name': 'استخراج سایر معادن'},
    {'industry_code': '90', 'name': 'فعاليت هاي هنري، سرگرمي و خلاقانه'},
    {'industry_code': '33', 'name': 'ابزارپزشکی، اپتیکی و اندازه\u200cگیری'},
    {'industry_code': '1', 'name': 'زراعت و خدمات وابسته'},
    {'industry_code': '98', 'name': 'فقط اسم جدید'},
    {'industry_code': '207', 'name': 'صنعت جدید'},
]

import json

import pytest
from unittest import mock
from securities.models.industry import Industry
from securities.tasks.update_industry import update_industry_task


class TestUpdateIndustryTask:
    @mock.patch('securities.tasks.update_industry.fetch_industry_from_core')
    @pytest.mark.django_db()
    def test_coreReturnIndustries_taskRun_industryModelUpdated(
        self,
        mocked_fetch,
        industries,
    ):
        initial_count = Industry.objects.all().count()
        mocked_fetch.return_value = [
            {
                'industry_code': '207',
                'name': 'صنعت جدید',
            }
        ]
        update_industry_task()
        final_count = Industry.objects.all().count()
        assert final_count == initial_count + 1

    @mock.patch('securities.tasks.update_industry.fetch_industry_from_core')
    @pytest.mark.django_db()
    def test_coreReturnIndustryButNoNewIndustryIncluded_taskRun_industryModelDidNotUpdate(
        self,
        mocked_fetch,
        industries,
    ):
        initial_count = Industry.objects.all().count()
        mocked_fetch.return_value = [
            {
                'industry_code': '1',
                'name': 'زراعت و خدمات وابسته',
            },
            {'industry_code': '98', 'name': 'گروه اوراق غيرفعال'},
        ]
        update_industry_task()
        final_count = Industry.objects.all().count()
        assert initial_count == final_count

    @mock.patch('securities.tasks.update_industry.fetch_industry_from_core')
    @pytest.mark.django_db()
    def test_coreReturnIndustries_taskRunTwice_noDuplicateEntered(
        self,
        mocked_fetch,
        industries,
    ):
        initial_count = Industry.objects.all().count()
        mocked_fetch.return_value = [
            {
                'industry_code': '1',
                'name': 'زراعت و خدمات وابسته',
            },
            {'industry_code': '98', 'name': 'گروه اوراق غيرفعال'},
            {
                'industry_code': '207',
                'name': 'صنعت جدید',
            },
        ]
        update_industry_task()
        final_count = Industry.objects.all().count()
        assert final_count == initial_count + 1
        update_industry_task()
        final_count = Industry.objects.all().count()
        assert final_count == initial_count + 1

    @mock.patch('securities.tasks.update_industry.fetch_industry_from_core')
    @pytest.mark.django_db()
    def test_coreReturnIndustryWithSameIndustryCodeAndDifferentName_taskRun_industryModelUpdateName(
        self, mocked_fetch, industries, snapshot
    ):
        mocked_fetch.return_value = [
            {
                'industry_code': '1',
                'name': 'زراعت و خدمات وابسته',
            },
            {'industry_code': '98', 'name': 'فقط اسم جدید'},
            {
                'industry_code': '207',
                'name': 'صنعت جدید',
            },
        ]

        update_industry_task()

        data = list(Industry.objects.all().values())
        cleaned_data = []
        for item in data:
            item.pop('id')
            cleaned_data.append(item)
        snapshot.assert_match(
            json.dumps(cleaned_data, separators=(',', ':')).encode('utf-8')
        )

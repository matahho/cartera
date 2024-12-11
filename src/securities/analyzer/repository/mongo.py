import datetime
import logging

import pymongo
from django.conf import settings
from django.utils import timezone

from core.utils.time import get_timezone_adjusted_max_datetime_of_a_date
from securities.analyzer.repository.base import ISecurityAnalyzerRepository

logger = logging.getLogger('django')


class SecurityAnalyzerMongoRepository(ISecurityAnalyzerRepository):
    projection_fields = [
        'volume',
        'soldVolume',
        'soldValue',
        'cost',
        'soldValueSinceStart',
        'soldVolumeSinceStart',
        'lastOpenedPositionDatetime',
        'targetDate',
        'securityEnigmaId',
        'rehydratedAt',
        'portfolioId',
    ]

    def __init__(self):
        self.mongo_client = pymongo.MongoClient(
            f'mongodb://{settings.SNAPSHOTS_MONGO_USER}:{settings.SNAPSHOTS_MONGO_PASSWORD}@'
            f'{settings.SNAPSHOTS_MONGO_HOST}:{settings.SNAPSHOTS_MONGO_PORT}/{settings.SNAPSHOTS_MONGO_DB_NAME}'
        )
        self.COLLECTION_NAME = 'securityAnalyzerSnapshots'
        self.collection = self.mongo_client.get_default_database()[self.COLLECTION_NAME]

    def get_latest_snapshot(
        self, security, max_datetime, min_rehydration_datetime, filter_kwargs
    ):
        try:
            portfolio = self._extract_portfolio_from_filter_kwargs(filter_kwargs)
        except KeyError:
            logger.warning(
                'Unable to use security performance snapshot in portfolio manager mode'
            )
            return None
        results = self.collection.find(
            {
                '$and': [
                    {'portfolioId': portfolio.id},
                    {'targetDate': {'$lte': max_datetime.date().isoformat()}},
                    {'rehydratedAt': {'$gte': min_rehydration_datetime.isoformat()}},
                    {'securityEnigmaId': security.enigma_id},
                ]
            }
        ).sort('targetDatetime', direction=pymongo.DESCENDING)
        try:
            result = results[0]
        except IndexError:
            return None
        return self._convert_document_analyzer_to_security_analyzer(result)

    def save(self, security_analyzer):
        try:
            portfolio = self._extract_portfolio_from_filter_kwargs(
                security_analyzer.filter_kwargs
            )
        except KeyError:
            logger.warning(
                'Unable to save security performance as snapshot in portfolio manager mode'
            )
            return
        self.collection.find_one_and_replace(
            filter={
                '$and': [
                    {'portfolioId': portfolio.id},
                    {
                        'targetDate': security_analyzer.target_datetime.date().isoformat()
                    },
                    {'securityEnigmaId': security_analyzer.security.enigma_id},
                ]
            },
            replacement=self._convert_security_analyzer_to_json(
                security_analyzer, portfolio
            ),
            upsert=True,
        )

    def _extract_portfolio_from_filter_kwargs(self, filter_kwargs):
        portfolio = filter_kwargs['portfolio']
        return portfolio

    def _convert_security_analyzer_to_json(self, security_analyzer, portfolio):
        last_open_position_datetime = security_analyzer.last_opened_position_datetime
        if last_open_position_datetime:
            last_open_position_datetime = last_open_position_datetime.isoformat()
        return {
            'volume': security_analyzer.volume,
            'soldVolume': security_analyzer.sold_volume,
            'soldValue': security_analyzer.sold_value,
            'cost': security_analyzer.cost,
            'soldValueSinceStart': security_analyzer.sold_value_since_start,
            'soldVolumeSinceStart': security_analyzer.sold_volume_since_start,
            'lastOpenedPositionDatetime': last_open_position_datetime,
            'targetDate': security_analyzer.target_datetime.date().isoformat(),
            'securityEnigmaId': security_analyzer.security.enigma_id,
            'rehydratedAt': timezone.now().isoformat(),
            'portfolioId': portfolio.id,
        }

    def _convert_document_analyzer_to_security_analyzer(self, document_json):
        from securities.analyzer import SecurityAnalyzer

        target_date = datetime.date.fromisoformat(document_json['targetDate'])
        target_datetime = get_timezone_adjusted_max_datetime_of_a_date(target_date)
        security_analyzer = SecurityAnalyzer(
            security=None,
            target_datetime=target_datetime,
            filter_kwargs=None,
            security_changes=None,
            base_actions_qs=None,
        )
        security_analyzer.sold_volume = document_json['soldVolume']
        security_analyzer.sold_value = document_json['soldValue']
        security_analyzer.cost = document_json['cost']
        security_analyzer.sold_value_since_start = document_json['soldValueSinceStart']
        security_analyzer.sold_volume_since_start = document_json[
            'soldVolumeSinceStart'
        ]
        security_analyzer.volume = document_json['volume']
        last_open_position_datetime = document_json['lastOpenedPositionDatetime']
        if last_open_position_datetime:
            last_open_position_datetime = datetime.datetime.fromisoformat(
                last_open_position_datetime
            )
        security_analyzer.last_opened_position_datetime = last_open_position_datetime
        return security_analyzer

    def get_all_latest_snapshots_of_a_portfolio(
        self, max_datetime, min_rehydration_datetime, portfolio
    ):
        results = self.collection.aggregate(
            [
                {
                    '$sort': {'targetDate': pymongo.DESCENDING},
                },
                {
                    '$match': {
                        '$and': [
                            {'portfolioId': portfolio.id},
                            {'targetDate': {'$lte': max_datetime.date().isoformat()}},
                            {
                                'rehydratedAt': {
                                    '$gte': min_rehydration_datetime.isoformat()
                                }
                            },
                        ]
                    },
                },
                {
                    '$group': {
                        '_id': {'securityEnigmaId': '$securityEnigmaId'},
                        **{
                            field_name: {'$first': f'${field_name}'}
                            for field_name in self.projection_fields
                        },
                    }
                },
                {
                    '$project': {
                        '_id': 0,
                        **{field_name: 1 for field_name in self.projection_fields},
                    }
                },
            ]
        )
        results = list(results)
        security_analyzers = dict()
        for item in results:
            security_analyzers[
                item['securityEnigmaId']
            ] = self._convert_document_analyzer_to_security_analyzer(item)

        return security_analyzers

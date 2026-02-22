import datetime
import logging

import pymongo
from django.conf import settings

from core.utils.time import get_timezone_adjusted_max_datetime_of_a_date
from securities.analyzer.repository.base import IPortfolioSecurityAnalyzerRepository


logger = logging.getLogger('django')


class PortfolioSecurityAnalyzerMongoRepository(IPortfolioSecurityAnalyzerRepository):
    VERSION = 1.1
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
        'dps',
        'investment_yield',
    ]

    def __init__(self):
        self.mongo_client = pymongo.MongoClient(
            f'mongodb://{settings.SNAPSHOTS_MONGO_USER}:{settings.SNAPSHOTS_MONGO_PASSWORD}@'
            f'{settings.SNAPSHOTS_MONGO_HOST}:{settings.SNAPSHOTS_MONGO_PORT}/{settings.SNAPSHOTS_MONGO_DB_NAME}'
        )
        self.COLLECTION_NAME = 'securityAnalyzerSnapshots'
        self.collection = self.mongo_client.get_default_database()[self.COLLECTION_NAME]

    def get_latest_snapshot(
        self, security, max_datetime, min_rehydration_datetime, portfolio
    ):
        results = self.collection.find(
            {
                '$and': [
                    {'portfolioId': portfolio.id},
                    {'targetDate': {'$lte': max_datetime.date().isoformat()}},
                    {'rehydratedAt': {'$gte': min_rehydration_datetime.isoformat()}},
                    {'securityEnigmaId': security.enigma_id},
                    {'version': {'$gte': self.VERSION}},
                ]
            }
        ).sort('targetDatetime', direction=pymongo.DESCENDING)
        try:
            result = results[0]
        except IndexError:
            return None
        return self._convert_document_analyzer_to_security_analyzer(result)

    def save(self, security_analyzer):
        self.collection.find_one_and_replace(
            filter={
                '$and': [
                    {'portfolioId': security_analyzer.portfolio.id},
                    {
                        'targetDate': security_analyzer.target_datetime.date().isoformat()
                    },
                    {'securityEnigmaId': security_analyzer.security.enigma_id},
                ]
            },
            replacement=self._convert_security_analyzer_to_json(security_analyzer),
            upsert=True,
        )

    def _convert_security_analyzer_to_json(self, security_analyzer):
        last_open_position_datetime = security_analyzer.last_opened_position_datetime
        rehydrated_at = security_analyzer.get_rehydrated_at().isoformat()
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
            'rehydratedAt': rehydrated_at,
            'portfolioId': security_analyzer.portfolio.id,
            'dps': security_analyzer.dps,
            'investment_yield': security_analyzer.investment_yield,
            'version': self.VERSION,
        }

    def _convert_document_analyzer_to_security_analyzer(self, document_json):
        from securities.analyzer.concrete_analyzers import PortfolioSecurityAnalyzer

        target_date = datetime.date.fromisoformat(document_json['targetDate'])
        target_datetime = get_timezone_adjusted_max_datetime_of_a_date(target_date)
        security_analyzer = PortfolioSecurityAnalyzer(
            security=None,
            target_datetime=target_datetime,
            portfolio=None,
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
        security_analyzer.dps = document_json['dps']
        security_analyzer.investment_yield = document_json['investment_yield']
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
                            {'version': {'$gte': self.VERSION}},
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

    def get_all_snapshots_of_a_portfolio(
        self, max_datetime, min_rehydration_datetime, portfolio
    ):
        results = self.collection.aggregate(
            [
                {
                    '$match': {
                        'portfolioId': portfolio.id,
                        'targetDate': {'$lte': max_datetime.date().isoformat()},
                        'rehydratedAt': {'$gte': min_rehydration_datetime.isoformat()},
                        'version': {'$gte': self.VERSION},
                    }
                },
                {
                    '$sort': {
                        'targetDate': -1,
                        'securityEnigmaId': 1,
                    }
                },
                {'$group': {'_id': '$targetDate', 'snapshots': {'$push': '$$ROOT'}}},
                {'$sort': {'_id': -1}},
                {
                    '$project': {
                        '_id': 0,
                        'date': '$_id',
                        'snapshots': {
                            '$map': {
                                'input': '$snapshots',
                                'as': 's',
                                'in': {
                                    **{
                                        field_name: f'$$s.{field_name}'
                                        for field_name in self.projection_fields
                                    }
                                },
                            }
                        },
                    }
                },
            ]
        )
        results = list(results)
        security_analyzers = dict()
        for item in results:
            security_analyzers[item['date']] = dict()
            for snap in item['snapshots']:
                security_analyzers[item['date']][
                    snap['securityEnigmaId']
                ] = self._convert_document_analyzer_to_security_analyzer(snap)

        return security_analyzers

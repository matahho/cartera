import datetime
import logging

import pymongo
from django.conf import settings

from core.utils.time import get_timezone_adjusted_max_datetime_of_a_date
from securities.analyzer.repository.base import IPortfolioSecurityAnalyzerRepository
from securities.repository import SecurityRepository
from securities.security_performance import SecurityPerformance

logger = logging.getLogger('django')


class PortfolioSecurityAnalyzerMongoRepository(IPortfolioSecurityAnalyzerRepository):
    VERSION = 2
    metadata_fields = [
        'security_enigma_id',
        'portfolio_id',
        'target_date',
        'rehydrated_at',
    ]
    security_performance_fields = [
        'cost',
        'total_volume',
        'total_tradable_volume',
        'total_non_tradable_volume',
        'bought_volume_since_first_action',
        'bought_value_since_first_action',
        'sold_volume',
        'sold_value',
        'sold_cost',
        'sold_volume_since_first_action',
        'sold_value_since_first_action',
        'sold_cost_since_first_action',
        'total_spent_since_first_action',
        'dps',
        'dps_since_first_action',
        'investment_yield',
        'investment_yield_since_first_action',
    ]
    projection_fields = metadata_fields + security_performance_fields

    def __init__(self):
        connection_options = {
            'host': settings.SNAPSHOTS_MONGO_HOST,
            'port': int(settings.SNAPSHOTS_MONGO_PORT),
            'username': settings.SNAPSHOTS_MONGO_USER,
            'password': settings.SNAPSHOTS_MONGO_PASSWORD,
            'authSource': settings.SNAPSHOTS_MONGO_DB_NAME,
        }
        if settings.SNAPSHOTS_MONGO_REPLICA_SET_ENABLED:
            connection_options['replicaSet'] = settings.SNAPSHOTS_MONGO_REPLICA_SET_NAME

        self.mongo_client = pymongo.MongoClient(**connection_options)
        self.COLLECTION_NAME = 'securityAnalyzerSnapshots'
        self.collection = self.mongo_client.get_database(
            settings.SNAPSHOTS_MONGO_DB_NAME
        )[self.COLLECTION_NAME]

    def save(self, security_analyzer, rehydrated_at):
        self.collection.find_one_and_replace(
            filter={
                '$and': [
                    {'portfolio_id': security_analyzer.portfolio.id},
                    {
                        'target_date': security_analyzer.target_datetime.date().isoformat()
                    },
                    {'security_enigma_id': security_analyzer.security.enigma_id},
                ]
            },
            replacement=self._convert_security_analyzer_to_json(
                security_analyzer, rehydrated_at
            ),
            upsert=True,
        )

    @classmethod
    def _convert_security_analyzer_to_json(cls, security_analyzer, rehydrated_at):
        data = {}
        performance = security_analyzer.security_performance
        for item in cls.security_performance_fields:
            data[item] = getattr(performance, item)
        data['rehydrated_at'] = rehydrated_at.isoformat()
        data['security_enigma_id'] = performance.security_with_trade_market.enigma_id
        data['version'] = cls.VERSION
        data['target_date'] = performance.target_datetime.date().isoformat()
        data['portfolio_id'] = performance.portfolio.id
        return data

    @classmethod
    def convert_snapshot_document_to_security_performance(
        cls, document_json, security_with_trade_market, portfolio
    ):
        target_date = datetime.date.fromisoformat(document_json['target_date'])
        target_datetime = get_timezone_adjusted_max_datetime_of_a_date(target_date)
        performance = SecurityPerformance(
            security_with_trade_market=security_with_trade_market,
            target_datetime=target_datetime,
            portfolio=portfolio,
        )
        for field_name in cls.security_performance_fields:
            setattr(performance, field_name, document_json[field_name])
        return performance

    def get_all_latest_snapshots_of_a_portfolio(
        self, target_date, min_rehydration_datetime, portfolio
    ):
        results = self.collection.aggregate(
            [
                {
                    '$sort': {'target_date': pymongo.DESCENDING},
                },
                {
                    '$match': {
                        '$and': [
                            {'portfolio_id': portfolio.id},
                            {'target_date': target_date.isoformat()},
                            {
                                'rehydrated_at': {
                                    '$gte': min_rehydration_datetime.isoformat()
                                }
                            },
                            {'version': {'$gte': self.VERSION}},
                        ]
                    },
                },
                {
                    '$group': {
                        '_id': {'security_enigma_id': '$security_enigma_id'},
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
        security_performances = dict()
        for item in results:
            security_performances[item['security_enigma_id']] = (
                self.convert_snapshot_document_to_security_performance(
                    item,
                    portfolio=portfolio,
                    security_with_trade_market=SecurityRepository().get_by_enigma_id(
                        item['security_enigma_id']
                    ),
                )
            )

        return security_performances

    def get_all_snapshots_of_a_portfolio(
        self, max_datetime, min_rehydration_datetime, portfolio
    ):
        results = self.collection.aggregate(
            [
                {
                    '$match': {
                        'portfolio_id': portfolio.id,
                        'target_date': {'$lte': max_datetime.date().isoformat()},
                        'rehydrated_at': {'$gte': min_rehydration_datetime.isoformat()},
                        'version': {'$gte': self.VERSION},
                    }
                },
                {
                    '$sort': {
                        'target_date': -1,
                        'security_enigma_id': 1,
                    }
                },
                {'$group': {'_id': '$target_date', 'snapshots': {'$push': '$$ROOT'}}},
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
        security_performances = dict()
        security_ids = []
        for item in results:
            for snap in item['snapshots']:
                security_ids.append(snap['security_enigma_id'])

        for item in results:
            security_performances[item['date']] = dict()
            for snap in item['snapshots']:
                security_performances[item['date']][snap['security_enigma_id']] = (
                    self.convert_snapshot_document_to_security_performance(
                        snap,
                        portfolio=portfolio,
                        security_with_trade_market=SecurityRepository().get_by_enigma_id(
                            snap['security_enigma_id']
                        ),
                    )
                )

        return security_performances

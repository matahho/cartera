from unittest.mock import patch

import pytest
from django.test import override_settings

from securities.analyzer.repository.mongo import (
    PortfolioSecurityAnalyzerMongoRepository,
)


class TestSecurityPerformanceMongoRepositoryConnection:
    @override_settings(SNAPSHOTS_MONGO_REPLICA_SET_ENABLED=False)
    @patch('securities.analyzer.repository.mongo.pymongo.MongoClient')
    @pytest.mark.django_db()
    def test_replicaSetDisabled_doesNotConfigureReplicaSet(self, mongo_client):
        PortfolioSecurityAnalyzerMongoRepository()

        assert 'replicaSet' not in mongo_client.call_args.kwargs

    @override_settings(
        SNAPSHOTS_MONGO_HOST=['mongo-0', 'mongo-1', 'mongo-2'],
        SNAPSHOTS_MONGO_REPLICA_SET_ENABLED=True,
        SNAPSHOTS_MONGO_REPLICA_SET_NAME='rs0',
    )
    @patch('securities.analyzer.repository.mongo.pymongo.MongoClient')
    @pytest.mark.django_db()
    def test_replicaSetEnabled_configuresReplicaSet(self, mongo_client):
        PortfolioSecurityAnalyzerMongoRepository()

        assert mongo_client.call_args.kwargs['host'] == [
            'mongo-0',
            'mongo-1',
            'mongo-2',
        ]
        assert mongo_client.call_args.kwargs['replicaSet'] == 'rs0'

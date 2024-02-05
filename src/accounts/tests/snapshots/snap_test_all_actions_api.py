# -*- coding: utf-8 -*-
# snapshottest: v1 - https://goo.gl/zC4yUc
from __future__ import unicode_literals

from snapshottest import Snapshot


snapshots = Snapshot()

snapshots[
    'TestAllPortfolioManagerActionsAPI.test_portfolioManagerWithAllActionsExists_listAPICalledWithActionTypeFilter_correctResponseReturned 1'
] = {
    'count': 1,
    'next': None,
    'previous': None,
    'results': [
        {
            'action_type': 'withdrawal',
            'datetime': '2023-01-02T12:00:00Z',
            'description': 'Redeemed 10.0 units with value of 110.0 Rials per unit.',
            'details': {
                'datetime': '2023-01-02T12:00:00Z',
                'portfolio': {
                    'name': 'porfto0',
                    'uuid': 'f9a81ad9-3a66-4a30-879d-d2aaa58bd400',
                },
                'redeemed_units': 10.0,
                'redemption_nav_per_unit': 110.0,
                'uuid': '892dccda-12a5-4e8e-8b16-a3d64a9bf2db',
            },
            'id': '892dccda-12a5-4e8e-8b16-a3d64a9bf2db',
        }
    ],
    'total_pages': 1,
}

snapshots[
    'TestAllPortfolioManagerActionsAPI.test_portfolioManagerWithAllActionsExists_listAPICalledWithAnotherSecurityFilter_correctResponseReturned 1'
] = b'{"count":3,"next":null,"previous":null,"results":[{"action_type":"capital_raise","datetime":"2023-01-05T12:00:00Z","id":"812dccda-12a5-4e8e-8b16-a3d64a9bf3db","details":{"security_id":"an_id_is_here","stock_right_security_id":"6985","uuid":"812dccda-12a5-4e8e-8b16-a3d64a9bf3db","action_type":"capital_raise","datetime":"2023-01-05T12:00:00Z","capital_before_raise":100000.0,"market_cap_before_raise":100000.0,"owned_share_count_before_raise":10.0,"outsiders_equity_amount":50000.0,"share_premium_amount":50000.0,"accumulated_profit_amount":0.0,"retained_earnings_amount":0.0,"revaluation_amount":0.0,"portfolio":{"uuid":"f9a81ad9-3a66-4a30-879d-d2aaa58bd401","name":"porfto1"}},"description":"Earned 5.0 number of sec1 as stock right security and 5.0 number of foo as bonus shares"},{"action_type":"stock_right_usage","datetime":"2023-01-08T14:00:00Z","id":"292dccda-12a5-4e8e-8b16-a3d64a9bf3db","details":{"stock_right_security_id":"6985","original_security_id":"an_id_is_here","uuid":"292dccda-12a5-4e8e-8b16-a3d64a9bf3db","action_type":"stock_right_usage","datetime":"2023-01-08T14:00:00Z","used_volume":3,"portfolio":{"uuid":"f9a81ad9-3a66-4a30-879d-d2aaa58bd401","name":"porfto1"}},"description":"Change 3 number of sec1 to foo for a total value of -3000 Rials by using the stock securities of security foo"},{"action_type":"stock_right_dismissal","datetime":"2023-01-09T14:00:00Z","id":"892dccda-18a5-4e8e-8b16-a3d64a9bf3db","details":{"stock_right_security_id":"6985","uuid":"892dccda-18a5-4e8e-8b16-a3d64a9bf3db","action_type":"stock_right_dismissal","datetime":"2023-01-09T14:00:00Z","dismissed_volume":2,"receivable_amount_per_share":100.0,"portfolio":{"uuid":"f9a81ad9-3a66-4a30-879d-d2aaa58bd401","name":"porfto1"}},"description":"Earned 200.0 Rials as receivables and lost 2 number of sec1 for dismissal of stock right securities"}],"total_pages":1}'

snapshots[
    'TestAllPortfolioManagerActionsAPI.test_portfolioManagerWithAllActionsExists_listAPICalledWithSecurityFilter_correctResponseReturned 1'
] = b'{"count":7,"next":null,"previous":null,"results":[{"action_type":"buy","datetime":"2023-01-03T12:00:00Z","id":"892dccda-12a5-4e8e-8b16-a1d64a9bf3db","details":{"uuid":"892dccda-12a5-4e8e-8b16-a1d64a9bf3db","price":100,"volume":20,"security_id":"an_id_is_here","datetime":"2023-01-03T12:00:00Z","portfolio":{"uuid":"f9a81ad9-3a66-4a30-879d-d2aaa58bd401","name":"porfto1"}},"description":"Buy 20 number of foo security for a price of 100 Rials per share."},{"action_type":"capital_raise","datetime":"2023-01-05T12:00:00Z","id":"812dccda-12a5-4e8e-8b16-a3d64a9bf3db","details":{"security_id":"an_id_is_here","stock_right_security_id":"6985","uuid":"812dccda-12a5-4e8e-8b16-a3d64a9bf3db","action_type":"capital_raise","datetime":"2023-01-05T12:00:00Z","capital_before_raise":100000.0,"market_cap_before_raise":100000.0,"owned_share_count_before_raise":10.0,"outsiders_equity_amount":50000.0,"share_premium_amount":50000.0,"accumulated_profit_amount":0.0,"retained_earnings_amount":0.0,"revaluation_amount":0.0,"portfolio":{"uuid":"f9a81ad9-3a66-4a30-879d-d2aaa58bd401","name":"porfto1"}},"description":"Earned 5.0 number of sec1 as stock right security and 5.0 number of foo as bonus shares"},{"action_type":"stock_right_usage","datetime":"2023-01-08T14:00:00Z","id":"292dccda-12a5-4e8e-8b16-a3d64a9bf3db","details":{"stock_right_security_id":"6985","original_security_id":"an_id_is_here","uuid":"292dccda-12a5-4e8e-8b16-a3d64a9bf3db","action_type":"stock_right_usage","datetime":"2023-01-08T14:00:00Z","used_volume":3,"portfolio":{"uuid":"f9a81ad9-3a66-4a30-879d-d2aaa58bd401","name":"porfto1"}},"description":"Change 3 number of sec1 to foo for a total value of -3000 Rials by using the stock securities of security foo"},{"action_type":"sale","datetime":"2023-01-04T12:00:00Z","id":"892dccda-12a5-2e8e-8b16-a3d64a9bf3db","details":{"uuid":"892dccda-12a5-2e8e-8b16-a3d64a9bf3db","price":90,"volume":10,"security_id":"an_id_is_here","datetime":"2023-01-04T12:00:00Z","portfolio":{"uuid":"f9a81ad9-3a66-4a30-879d-d2aaa58bd402","name":"porfto2"}},"description":"Sold 10 number of foo security for a price of 90 Rials per share."},{"action_type":"checkout_and_deposit","datetime":"2023-01-07T13:00:00Z","id":"892dccda-12a5-2e8e-8b16-a3d64a9bf3db","details":{"security_id":"an_id_is_here","uuid":"892dccda-12a5-2e8e-8b16-a3d64a9bf3db","action_type":"checkout_and_deposit","datetime":"2023-01-07T13:00:00Z","amount":100.0,"portfolio":{"uuid":"f9a81ad9-3a66-4a30-879d-d2aaa58bd402","name":"porfto2"}},"description":"Add 100.0 Rials to balance for receiving the receivable of foo security"},{"action_type":"dps","datetime":"2023-01-06T13:00:00Z","id":"892dccda-12a5-4e8e-8b16-a7d64a9bf3db","details":{"security_id":"an_id_is_here","uuid":"892dccda-12a5-4e8e-8b16-a7d64a9bf3db","action_type":"dps","datetime":"2023-01-06T13:00:00Z","dividend_per_share":20.0,"share_count":15.0,"portfolio":{"uuid":"f9a81ad9-3a66-4a30-879d-d2aaa58bd403","name":"porfto3"}},"description":"Earned 300.0 Rials from dividend profit of foo security for holding 15.0 of shares for a profit of 20.0 Rials per share."},{"action_type":"checkout_and_withdrawal","datetime":"2023-01-07T14:00:00Z","id":"492dccda-12a5-4e8e-8b16-a3d64a9bf3db","details":{"security_id":"an_id_is_here","uuid":"492dccda-12a5-4e8e-8b16-a3d64a9bf3db","action_type":"checkout_and_withdrawal","datetime":"2023-01-07T14:00:00Z","amount":200.0,"redemption_nav_per_unit":100.0,"portfolio":{"uuid":"f9a81ad9-3a66-4a30-879d-d2aaa58bd404","name":"porfto4"}},"description":"Redeemed 2.0 units for withdrawal of receivables of foo for a total value of 200.0 Rials"}],"total_pages":1}'

snapshots[
    'TestAllPortfolioManagerActionsAPI.test_portfolioManagerWithAllActionsExists_listAPICalledWithWrongActionTypeFilter_correctResponseReturned 1'
] = b'{"action_type":["Select a valid choice. bullshit is not one of the available choices."]}'

snapshots[
    'TestAllPortfolioManagerActionsAPI.test_portfolioManagerWithAllActionsExists_listAPICalled_correctResponseReturned 1'
] = {
    'count': 12,
    'next': None,
    'previous': None,
    'results': [
        {
            'action_type': 'deposit',
            'datetime': '2023-01-01T12:00:00Z',
            'description': 'Issued 100.0 units with price of 100.0 Rials per unit.',
            'details': {
                'datetime': '2023-01-01T12:00:00Z',
                'issuance_nav_per_unit': 100.0,
                'issued_units': 100.0,
                'portfolio': {
                    'name': 'porfto0',
                    'uuid': 'f9a81ad9-3a66-4a30-879d-d2aaa58bd400',
                },
                'uuid': '892dccda-12a5-4e8e-8b16-a3d64a9bf3db',
            },
            'id': '892dccda-12a5-4e8e-8b16-a3d64a9bf3db',
        },
        {
            'action_type': 'withdrawal',
            'datetime': '2023-01-02T12:00:00Z',
            'description': 'Redeemed 10.0 units with value of 110.0 Rials per unit.',
            'details': {
                'datetime': '2023-01-02T12:00:00Z',
                'portfolio': {
                    'name': 'porfto0',
                    'uuid': 'f9a81ad9-3a66-4a30-879d-d2aaa58bd400',
                },
                'redeemed_units': 10.0,
                'redemption_nav_per_unit': 110.0,
                'uuid': '892dccda-12a5-4e8e-8b16-a3d64a9bf2db',
            },
            'id': '892dccda-12a5-4e8e-8b16-a3d64a9bf2db',
        },
        {
            'action_type': 'buy',
            'datetime': '2023-01-03T12:00:00Z',
            'description': 'Buy 20 number of foo security for a price of 100 Rials per share.',
            'details': {
                'datetime': '2023-01-03T12:00:00Z',
                'portfolio': {
                    'name': 'porfto1',
                    'uuid': 'f9a81ad9-3a66-4a30-879d-d2aaa58bd401',
                },
                'price': 100,
                'security_id': 'an_id_is_here',
                'uuid': '892dccda-12a5-4e8e-8b16-a1d64a9bf3db',
                'volume': 20,
            },
            'id': '892dccda-12a5-4e8e-8b16-a1d64a9bf3db',
        },
        {
            'action_type': 'capital_raise',
            'datetime': '2023-01-05T12:00:00Z',
            'description': 'Earned 5.0 number of sec1 as stock right security and 5.0 number of foo as bonus shares',
            'details': {
                'accumulated_profit_amount': 0.0,
                'action_type': 'capital_raise',
                'capital_before_raise': 100000.0,
                'datetime': '2023-01-05T12:00:00Z',
                'market_cap_before_raise': 100000.0,
                'outsiders_equity_amount': 50000.0,
                'owned_share_count_before_raise': 10.0,
                'portfolio': {
                    'name': 'porfto1',
                    'uuid': 'f9a81ad9-3a66-4a30-879d-d2aaa58bd401',
                },
                'retained_earnings_amount': 0.0,
                'revaluation_amount': 0.0,
                'security_id': 'an_id_is_here',
                'share_premium_amount': 50000.0,
                'stock_right_security_id': '6985',
                'uuid': '812dccda-12a5-4e8e-8b16-a3d64a9bf3db',
            },
            'id': '812dccda-12a5-4e8e-8b16-a3d64a9bf3db',
        },
        {
            'action_type': 'stock_right_usage',
            'datetime': '2023-01-08T14:00:00Z',
            'description': 'Change 3 number of sec1 to foo for a total value of -3000 Rials by using the stock securities of security foo',
            'details': {
                'action_type': 'stock_right_usage',
                'datetime': '2023-01-08T14:00:00Z',
                'original_security_id': 'an_id_is_here',
                'portfolio': {
                    'name': 'porfto1',
                    'uuid': 'f9a81ad9-3a66-4a30-879d-d2aaa58bd401',
                },
                'stock_right_security_id': '6985',
                'used_volume': 3,
                'uuid': '292dccda-12a5-4e8e-8b16-a3d64a9bf3db',
            },
            'id': '292dccda-12a5-4e8e-8b16-a3d64a9bf3db',
        },
        {
            'action_type': 'stock_right_dismissal',
            'datetime': '2023-01-09T14:00:00Z',
            'description': 'Earned 200.0 Rials as receivables and lost 2 number of sec1 for dismissal of stock right securities',
            'details': {
                'action_type': 'stock_right_dismissal',
                'datetime': '2023-01-09T14:00:00Z',
                'dismissed_volume': 2,
                'portfolio': {
                    'name': 'porfto1',
                    'uuid': 'f9a81ad9-3a66-4a30-879d-d2aaa58bd401',
                },
                'receivable_amount_per_share': 100.0,
                'stock_right_security_id': '6985',
                'uuid': '892dccda-18a5-4e8e-8b16-a3d64a9bf3db',
            },
            'id': '892dccda-18a5-4e8e-8b16-a3d64a9bf3db',
        },
        {
            'action_type': 'sale',
            'datetime': '2023-01-04T12:00:00Z',
            'description': 'Sold 10 number of foo security for a price of 90 Rials per share.',
            'details': {
                'datetime': '2023-01-04T12:00:00Z',
                'portfolio': {
                    'name': 'porfto2',
                    'uuid': 'f9a81ad9-3a66-4a30-879d-d2aaa58bd402',
                },
                'price': 90,
                'security_id': 'an_id_is_here',
                'uuid': '892dccda-12a5-2e8e-8b16-a3d64a9bf3db',
                'volume': 10,
            },
            'id': '892dccda-12a5-2e8e-8b16-a3d64a9bf3db',
        },
        {
            'action_type': 'pm_commission',
            'datetime': '2023-01-05T12:00:00Z',
            'description': 'Withdraw 150.0 Rials from portfolio as portfolio manager commission.',
            'details': {
                'amount': 150.0,
                'datetime': '2023-01-05T12:00:00Z',
                'portfolio': {
                    'name': 'porfto2',
                    'uuid': 'f9a81ad9-3a66-4a30-879d-d2aaa58bd402',
                },
                'uuid': '852dccda-12a5-4e8e-8b16-a3d64a9bf3db',
            },
            'id': '852dccda-12a5-4e8e-8b16-a3d64a9bf3db',
        },
        {
            'action_type': 'checkout_and_deposit',
            'datetime': '2023-01-07T13:00:00Z',
            'description': 'Add 100.0 Rials to balance for receiving the receivable of foo security',
            'details': {
                'action_type': 'checkout_and_deposit',
                'amount': 100.0,
                'datetime': '2023-01-07T13:00:00Z',
                'portfolio': {
                    'name': 'porfto2',
                    'uuid': 'f9a81ad9-3a66-4a30-879d-d2aaa58bd402',
                },
                'security_id': 'an_id_is_here',
                'uuid': '892dccda-12a5-2e8e-8b16-a3d64a9bf3db',
            },
            'id': '892dccda-12a5-2e8e-8b16-a3d64a9bf3db',
        },
        {
            'action_type': 'financial_cost',
            'datetime': '2023-01-05T13:00:00Z',
            'description': 'Withdraw 50.0 Rials from portfolio as financial cost.',
            'details': {
                'amount': 50.0,
                'datetime': '2023-01-05T13:00:00Z',
                'portfolio': {
                    'name': 'porfto3',
                    'uuid': 'f9a81ad9-3a66-4a30-879d-d2aaa58bd403',
                },
                'uuid': '892dccda-12a5-4e8e-8b76-a3d64a9bf3db',
            },
            'id': '892dccda-12a5-4e8e-8b76-a3d64a9bf3db',
        },
        {
            'action_type': 'dps',
            'datetime': '2023-01-06T13:00:00Z',
            'description': 'Earned 300.0 Rials from dividend profit of foo security for holding 15.0 of shares for a profit of 20.0 Rials per share.',
            'details': {
                'action_type': 'dps',
                'datetime': '2023-01-06T13:00:00Z',
                'dividend_per_share': 20.0,
                'portfolio': {
                    'name': 'porfto3',
                    'uuid': 'f9a81ad9-3a66-4a30-879d-d2aaa58bd403',
                },
                'security_id': 'an_id_is_here',
                'share_count': 15.0,
                'uuid': '892dccda-12a5-4e8e-8b16-a7d64a9bf3db',
            },
            'id': '892dccda-12a5-4e8e-8b16-a7d64a9bf3db',
        },
        {
            'action_type': 'checkout_and_withdrawal',
            'datetime': '2023-01-07T14:00:00Z',
            'description': 'Redeemed 2.0 units for withdrawal of receivables of foo for a total value of 200.0 Rials',
            'details': {
                'action_type': 'checkout_and_withdrawal',
                'amount': 200.0,
                'datetime': '2023-01-07T14:00:00Z',
                'portfolio': {
                    'name': 'porfto4',
                    'uuid': 'f9a81ad9-3a66-4a30-879d-d2aaa58bd404',
                },
                'redemption_nav_per_unit': 100.0,
                'security_id': 'an_id_is_here',
                'uuid': '492dccda-12a5-4e8e-8b16-a3d64a9bf3db',
            },
            'id': '492dccda-12a5-4e8e-8b16-a3d64a9bf3db',
        },
    ],
    'total_pages': 1,
}

snapshots[
    'TestAllPortfolioManagerActionsAPI.test_portfolioManagerWithAllActionsExists_listAPIWithFilterCalled_allActionsAreFilteredCorrectly 1'
] = {
    'count': 12,
    'next': None,
    'previous': None,
    'results': [
        {
            'action_type': 'deposit',
            'datetime': '2023-01-01T12:00:00Z',
            'description': 'Issued 100.0 units with price of 100.0 Rials per unit.',
            'details': {
                'datetime': '2023-01-01T12:00:00Z',
                'issuance_nav_per_unit': 100.0,
                'issued_units': 100.0,
                'portfolio': {
                    'name': 'porfto0',
                    'uuid': 'f9a81ad9-3a66-4a30-879d-d2aaa58bd400',
                },
                'uuid': '892dccda-12a5-4e8e-8b16-a3d64a9bf3db',
            },
            'id': '892dccda-12a5-4e8e-8b16-a3d64a9bf3db',
        },
        {
            'action_type': 'withdrawal',
            'datetime': '2023-01-02T12:00:00Z',
            'description': 'Redeemed 10.0 units with value of 110.0 Rials per unit.',
            'details': {
                'datetime': '2023-01-02T12:00:00Z',
                'portfolio': {
                    'name': 'porfto0',
                    'uuid': 'f9a81ad9-3a66-4a30-879d-d2aaa58bd400',
                },
                'redeemed_units': 10.0,
                'redemption_nav_per_unit': 110.0,
                'uuid': '892dccda-12a5-4e8e-8b16-a3d64a9bf2db',
            },
            'id': '892dccda-12a5-4e8e-8b16-a3d64a9bf2db',
        },
        {
            'action_type': 'buy',
            'datetime': '2023-01-03T12:00:00Z',
            'description': 'Buy 20 number of foo security for a price of 100 Rials per share.',
            'details': {
                'datetime': '2023-01-03T12:00:00Z',
                'portfolio': {
                    'name': 'porfto1',
                    'uuid': 'f9a81ad9-3a66-4a30-879d-d2aaa58bd401',
                },
                'price': 100,
                'security_id': 'an_id_is_here',
                'uuid': '892dccda-12a5-4e8e-8b16-a1d64a9bf3db',
                'volume': 20,
            },
            'id': '892dccda-12a5-4e8e-8b16-a1d64a9bf3db',
        },
        {
            'action_type': 'capital_raise',
            'datetime': '2023-01-05T12:00:00Z',
            'description': 'Earned 5.0 number of sec1 as stock right security and 5.0 number of foo as bonus shares',
            'details': {
                'accumulated_profit_amount': 0.0,
                'action_type': 'capital_raise',
                'capital_before_raise': 100000.0,
                'datetime': '2023-01-05T12:00:00Z',
                'market_cap_before_raise': 100000.0,
                'outsiders_equity_amount': 50000.0,
                'owned_share_count_before_raise': 10.0,
                'portfolio': {
                    'name': 'porfto1',
                    'uuid': 'f9a81ad9-3a66-4a30-879d-d2aaa58bd401',
                },
                'retained_earnings_amount': 0.0,
                'revaluation_amount': 0.0,
                'security_id': 'an_id_is_here',
                'share_premium_amount': 50000.0,
                'stock_right_security_id': '6985',
                'uuid': '812dccda-12a5-4e8e-8b16-a3d64a9bf3db',
            },
            'id': '812dccda-12a5-4e8e-8b16-a3d64a9bf3db',
        },
        {
            'action_type': 'stock_right_usage',
            'datetime': '2023-01-08T14:00:00Z',
            'description': 'Change 3 number of sec1 to foo for a total value of -3000 Rials by using the stock securities of security foo',
            'details': {
                'action_type': 'stock_right_usage',
                'datetime': '2023-01-08T14:00:00Z',
                'original_security_id': 'an_id_is_here',
                'portfolio': {
                    'name': 'porfto1',
                    'uuid': 'f9a81ad9-3a66-4a30-879d-d2aaa58bd401',
                },
                'stock_right_security_id': '6985',
                'used_volume': 3,
                'uuid': '292dccda-12a5-4e8e-8b16-a3d64a9bf3db',
            },
            'id': '292dccda-12a5-4e8e-8b16-a3d64a9bf3db',
        },
        {
            'action_type': 'stock_right_dismissal',
            'datetime': '2023-01-09T14:00:00Z',
            'description': 'Earned 200.0 Rials as receivables and lost 2 number of sec1 for dismissal of stock right securities',
            'details': {
                'action_type': 'stock_right_dismissal',
                'datetime': '2023-01-09T14:00:00Z',
                'dismissed_volume': 2,
                'portfolio': {
                    'name': 'porfto1',
                    'uuid': 'f9a81ad9-3a66-4a30-879d-d2aaa58bd401',
                },
                'receivable_amount_per_share': 100.0,
                'stock_right_security_id': '6985',
                'uuid': '892dccda-18a5-4e8e-8b16-a3d64a9bf3db',
            },
            'id': '892dccda-18a5-4e8e-8b16-a3d64a9bf3db',
        },
        {
            'action_type': 'sale',
            'datetime': '2023-01-04T12:00:00Z',
            'description': 'Sold 10 number of foo security for a price of 90 Rials per share.',
            'details': {
                'datetime': '2023-01-04T12:00:00Z',
                'portfolio': {
                    'name': 'porfto2',
                    'uuid': 'f9a81ad9-3a66-4a30-879d-d2aaa58bd402',
                },
                'price': 90,
                'security_id': 'an_id_is_here',
                'uuid': '892dccda-12a5-2e8e-8b16-a3d64a9bf3db',
                'volume': 10,
            },
            'id': '892dccda-12a5-2e8e-8b16-a3d64a9bf3db',
        },
        {
            'action_type': 'pm_commission',
            'datetime': '2023-01-05T12:00:00Z',
            'description': 'Withdraw 150.0 Rials from portfolio as portfolio manager commission.',
            'details': {
                'amount': 150.0,
                'datetime': '2023-01-05T12:00:00Z',
                'portfolio': {
                    'name': 'porfto2',
                    'uuid': 'f9a81ad9-3a66-4a30-879d-d2aaa58bd402',
                },
                'uuid': '852dccda-12a5-4e8e-8b16-a3d64a9bf3db',
            },
            'id': '852dccda-12a5-4e8e-8b16-a3d64a9bf3db',
        },
        {
            'action_type': 'checkout_and_deposit',
            'datetime': '2023-01-07T13:00:00Z',
            'description': 'Add 100.0 Rials to balance for receiving the receivable of foo security',
            'details': {
                'action_type': 'checkout_and_deposit',
                'amount': 100.0,
                'datetime': '2023-01-07T13:00:00Z',
                'portfolio': {
                    'name': 'porfto2',
                    'uuid': 'f9a81ad9-3a66-4a30-879d-d2aaa58bd402',
                },
                'security_id': 'an_id_is_here',
                'uuid': '892dccda-12a5-2e8e-8b16-a3d64a9bf3db',
            },
            'id': '892dccda-12a5-2e8e-8b16-a3d64a9bf3db',
        },
        {
            'action_type': 'financial_cost',
            'datetime': '2023-01-05T13:00:00Z',
            'description': 'Withdraw 50.0 Rials from portfolio as financial cost.',
            'details': {
                'amount': 50.0,
                'datetime': '2023-01-05T13:00:00Z',
                'portfolio': {
                    'name': 'porfto3',
                    'uuid': 'f9a81ad9-3a66-4a30-879d-d2aaa58bd403',
                },
                'uuid': '892dccda-12a5-4e8e-8b76-a3d64a9bf3db',
            },
            'id': '892dccda-12a5-4e8e-8b76-a3d64a9bf3db',
        },
        {
            'action_type': 'dps',
            'datetime': '2023-01-06T13:00:00Z',
            'description': 'Earned 300.0 Rials from dividend profit of foo security for holding 15.0 of shares for a profit of 20.0 Rials per share.',
            'details': {
                'action_type': 'dps',
                'datetime': '2023-01-06T13:00:00Z',
                'dividend_per_share': 20.0,
                'portfolio': {
                    'name': 'porfto3',
                    'uuid': 'f9a81ad9-3a66-4a30-879d-d2aaa58bd403',
                },
                'security_id': 'an_id_is_here',
                'share_count': 15.0,
                'uuid': '892dccda-12a5-4e8e-8b16-a7d64a9bf3db',
            },
            'id': '892dccda-12a5-4e8e-8b16-a7d64a9bf3db',
        },
        {
            'action_type': 'checkout_and_withdrawal',
            'datetime': '2023-01-07T14:00:00Z',
            'description': 'Redeemed 2.0 units for withdrawal of receivables of foo for a total value of 200.0 Rials',
            'details': {
                'action_type': 'checkout_and_withdrawal',
                'amount': 200.0,
                'datetime': '2023-01-07T14:00:00Z',
                'portfolio': {
                    'name': 'porfto4',
                    'uuid': 'f9a81ad9-3a66-4a30-879d-d2aaa58bd404',
                },
                'redemption_nav_per_unit': 100.0,
                'security_id': 'an_id_is_here',
                'uuid': '492dccda-12a5-4e8e-8b16-a3d64a9bf3db',
            },
            'id': '492dccda-12a5-4e8e-8b16-a3d64a9bf3db',
        },
    ],
    'total_pages': 1,
}

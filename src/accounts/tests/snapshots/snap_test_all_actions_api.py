# -*- coding: utf-8 -*-
# snapshottest: v1 - https://goo.gl/zC4yUc
from __future__ import unicode_literals

from snapshottest import Snapshot


snapshots = Snapshot()

snapshots[
    'TestAllPortfolioManagerActionsAPI.test_allActionsExistForPM_listAPICalledWithDescendingOrderBasedOnDatetime_orderedBasedOnDatetimeAndCreated 1'
] = b'{"count":21,"next":null,"previous":null,"results":[{"action_type":"underwrite_conversion","datetime":"2023-11-10T12:35:00Z","id":"b470e517-717f-4bea-92a5-0176778df815","details":{"volume":100,"underwrite_security":{"id":"underwrite_enigma_id","name":"underwrites-foo","symbol":"underwrites-bar","security_type":"stock"},"underlying_asset":{"id":"an_id_is_here","name":"foo","symbol":"bar","security_type":"stock"}},"description":"Earned 100 number of foo (bar) security for underwrite of underwrites-foo (underwrites-bar).","portfolio":{"uuid":"f9a81ad9-3a66-4a30-879d-d2aaa58bd401","name":"porfto1"}},{"action_type":"receivable_transfer","datetime":"2023-11-06T13:00:00Z","id":"892dccda-12a5-4e8e-8b16-a7d64a9bf3de","details":{"security":{"id":"an_id_is_here","name":"foo","symbol":"bar","security_type":"stock"},"action_type":"receivable_transfer","payday":null,"total_receivable_volume":10,"total_receivable_amount":2000},"description":"Added receivable with total value of 2,000 Rials and total volume of 10 for the foo (bar) security","portfolio":{"uuid":"f9a81ad9-3a66-4a30-879d-d2aaa58bd401","name":"porfto1"}},{"action_type":"income","datetime":"2023-10-11T12:40:00Z","id":"9da86c92-0571-42ea-98a5-9d1d337519c2","details":{"amount":1000,"portfolio_manager_description":null},"description":"Earned 1,000 Rials as income.","portfolio":{"uuid":"f9a81ad9-3a66-4a30-879d-d2aaa58bd401","name":"porfto1"}},{"action_type":"option_settlement","datetime":"2023-10-10T13:00:00Z","id":"5b2ce62c-8431-4f28-be44-a8174fbf9d18","details":{"option_type":"call","security":{"id":"9029","name":"pullout-stock","symbol":"\xd8\xb6unluck","security_type":"option"},"underlying_asset":{"id":"an_id_is_here","name":"foo","symbol":"bar","security_type":"stock"},"strike_price":1100,"contract_size":1000,"underlying_asset_price":1300,"dismissed_volume":30,"cash_settlement_volume":100,"physical_settlement_volume":200,"position":"long"},"description":"Balance change of  -200,000,000 Rials, -330 change in number of pullout-stock (\xd8\xb6unluck) option contracts and 200,000 change in number of foo (bar)","portfolio":{"uuid":"f9a81ad9-3a66-4a30-879d-d2aaa58bd402","name":"porfto2"}},{"action_type":"investment_yield","datetime":"2023-01-19T12:00:00Z","id":"5b2ce62c-8431-4f28-be44-a8174fbf6d18","details":{"total_value":81000000,"security":{"id":"394","name":"fund_sec","symbol":"fund1","security_type":"fund"}},"description":"Earned 81,000,000 Rials as yield of fund_sec (fund1) security .","portfolio":{"uuid":"f9a81ad9-3a66-4a30-879d-d2aaa58bd401","name":"porfto1"}},{"action_type":"security_withdrawal","datetime":"2023-01-11T14:00:00Z","id":"192dccda-18d5-4e8e-8616-a3d64a9bf3db","details":{"security":{"id":"an_id_is_here","name":"foo","symbol":"bar","security_type":"stock"},"withdrawal_volume":50,"withdrawal_price":100,"redemption_nav_per_unit":100.0},"description":"Transferred 50 numbers of foo (bar) for a total value of 5,000 out of portfolio","portfolio":{"uuid":"f9a81ad9-3a66-4a30-879d-d2aaa58bd401","name":"porfto1"}},{"action_type":"security_deposit","datetime":"2023-01-10T14:00:00Z","id":"872dccda-18a5-4e8e-8416-a3d64a9bf3db","details":{"total_paid_amount":5000,"deposit_volume":100,"security":{"id":"an_id_is_here","name":"foo","symbol":"bar","security_type":"stock"},"deposit_price":100,"issuance_nav_per_unit":100},"description":"Transferred 100 numbers of foo (bar) for a total value of 10,000 into portfolio","portfolio":{"uuid":"f9a81ad9-3a66-4a30-879d-d2aaa58bd401","name":"porfto1"}},{"action_type":"stock_right_dismissal","datetime":"2023-01-09T14:00:00Z","id":"892dccda-18a5-4e8e-8b16-a3d64a9bf3db","details":{"stock_right_security":{"id":"6985","name":"sec1","symbol":"das","security_type":"stock"},"action_type":"stock_right_dismissal","dismissed_volume":2,"total_receivable_amount":200},"description":"Earned 200 Rials as receivables and lost 2 number of sec1 (das) for dismissal of stock right securities","portfolio":{"uuid":"f9a81ad9-3a66-4a30-879d-d2aaa58bd401","name":"porfto1"}},{"action_type":"denied_stock_right_usage","datetime":"2023-01-08T14:00:00Z","id":"bbab364a-cec1-48b3-93bb-af7fc276a9f1","details":{"original_security":{"id":"an_id_is_here","name":"foo","symbol":"bar","security_type":"stock"},"stock_right_security":{"id":"6985","name":"sec1","symbol":"das","security_type":"stock"},"action_type":"denied_stock_right_usage","used_volume":3},"description":"Change 3 number of stock right of foo (bar) to foo (bar)","portfolio":{"uuid":"f9a81ad9-3a66-4a30-879d-d2aaa58bd401","name":"porfto1"}},{"action_type":"stock_right_usage","datetime":"2023-01-08T14:00:00Z","id":"292dccda-12a5-4e8e-8b16-a3d64a9bf3db","details":{"original_security":{"id":"an_id_is_here","name":"foo","symbol":"bar","security_type":"stock"},"stock_right_security":{"id":"6985","name":"sec1","symbol":"das","security_type":"stock"},"action_type":"stock_right_usage","used_volume":3},"description":"Change 3 number of stock right of foo (bar) to foo (bar) for a total value of 3,000 Rials by using the stock securities of security foo (bar)","portfolio":{"uuid":"f9a81ad9-3a66-4a30-879d-d2aaa58bd401","name":"porfto1"}},{"action_type":"checkout_and_withdrawal","datetime":"2023-01-07T14:00:00Z","id":"492dccda-12a5-4e8e-8b16-a3d64a9bf3db","details":{"security":{"id":"6985","name":"sec1","symbol":"das","security_type":"stock"},"action_type":"checkout_and_withdrawal","amount":200,"redemption_nav_per_unit":100.0},"description":"Withdraw 200 Rials for withdrawal of receivables of sec1 (das) security","portfolio":{"uuid":"f9a81ad9-3a66-4a30-879d-d2aaa58bd404","name":"porfto4"}},{"action_type":"checkout_and_deposit","datetime":"2023-01-07T13:00:00Z","id":"4e1cea33-975a-4335-a1f4-8e50711d4269","details":{"security":{"id":"an_id_is_here","name":"foo","symbol":"bar","security_type":"stock"},"action_type":"checkout_and_deposit","amount":600},"description":"Add 600 Rials to balance for receiving the receivable of foo (bar) security","portfolio":{"uuid":"f9a81ad9-3a66-4a30-879d-d2aaa58bd402","name":"porfto2"}},{"action_type":"dps","datetime":"2023-01-06T13:00:00Z","id":"892dccda-12a5-4e8e-8b16-a7d64a9bf3db","details":{"security":{"id":"an_id_is_here","name":"foo","symbol":"bar","security_type":"stock"},"action_type":"dps","dividend_per_share":20.0,"payday":null,"share_count":30},"description":"Earned 600 Rials from dividend profit of foo (bar) security for holding 30 of shares for a profit of 20 Rials per share.","portfolio":{"uuid":"f9a81ad9-3a66-4a30-879d-d2aaa58bd401","name":"porfto1"}},{"action_type":"capital_raise_registration","datetime":"2023-01-06T12:00:00Z","id":"812dccda-12a5-4e8e-8b16-a3d64a9bf6fb","details":{"security":{"id":"an_id_is_here","name":"foo","symbol":"bar","security_type":"stock"},"registered_bonus_shares_count":5,"action_type":"capital_raise_registration"},"description":"Total volume of 5 made tradable by registration of capital raise of security foo (bar)","portfolio":{"uuid":"f9a81ad9-3a66-4a30-879d-d2aaa58bd401","name":"porfto1"}},{"action_type":"financial_cost","datetime":"2023-01-05T13:00:00Z","id":"892dccda-12a5-4e8e-8b76-a3d64a9bf3db","details":{"amount":50.0},"description":"Withdraw 50 Rials from portfolio as financial cost.","portfolio":{"uuid":"f9a81ad9-3a66-4a30-879d-d2aaa58bd403","name":"porfto3"}},{"action_type":"pm_commission","datetime":"2023-01-05T12:00:00Z","id":"852dccda-12a5-4e8e-8b16-a3d64a9bf3db","details":{"amount":150.0,"portfolio_manager_description":null},"description":"Withdraw 150 Rials from portfolio as portfolio manager commission.","portfolio":{"uuid":"f9a81ad9-3a66-4a30-879d-d2aaa58bd402","name":"porfto2"}},{"action_type":"capital_raise","datetime":"2023-01-05T12:00:00Z","id":"812dccda-12a5-4e8e-8b16-a3d64a9bf3db","details":{"security":{"id":"an_id_is_here","name":"foo","symbol":"bar","security_type":"stock"},"stock_right_security":{"id":"6985","name":"sec1","symbol":"das","security_type":"stock"},"owned_shares_count_before_raise":20,"action_type":"capital_raise","capital_before_raise":100000.0,"market_cap_before_raise":100000.0,"outsiders_equity_amount":50000.0,"share_premium_amount":50000.0,"accumulated_profit_amount":0.0,"retained_earnings_amount":0.0,"revaluation_amount":0.0},"description":"Earned 5 number of sec1 (das) as stock right security and 5 number of foo (bar) as bonus shares","portfolio":{"uuid":"f9a81ad9-3a66-4a30-879d-d2aaa58bd401","name":"porfto1"}},{"action_type":"sale","datetime":"2023-01-04T12:00:00Z","id":"892dccda-12a5-2e8e-8b16-a3d64a9bf3db","details":{"inoperative_price":90,"volume":10,"total_value":900,"security":{"id":"an_id_is_here","name":"foo","symbol":"bar","security_type":"stock"}},"description":"Sold 10 number of foo (bar) security for a price of 90 Rials per share for a total of 900 Rials.","portfolio":{"uuid":"f9a81ad9-3a66-4a30-879d-d2aaa58bd402","name":"porfto2"}},{"action_type":"buy","datetime":"2023-01-03T12:00:00Z","id":"892dccda-12a5-4e8e-8b16-a1d64a9bf3db","details":{"inoperative_price":100,"total_value":2000,"volume":20,"security":{"id":"an_id_is_here","name":"foo","symbol":"bar","security_type":"stock"}},"description":"Buy 20 number of foo (bar) security for a price of 100 Rials per share for a total of 2,000 Rials.","portfolio":{"uuid":"f9a81ad9-3a66-4a30-879d-d2aaa58bd401","name":"porfto1"}},{"action_type":"withdrawal","datetime":"2023-01-02T12:00:00Z","id":"892dccda-12a5-4e8e-8b16-a3d64a9bf2db","details":{"redemption_nav_per_unit":110.0,"redeemed_units":10.0},"description":"Withdraw 1,100 Rials.","portfolio":{"uuid":"f9a81ad9-3a66-4a30-879d-d2aaa58bd400","name":"porfto0"}},{"action_type":"deposit","datetime":"2023-01-01T12:00:00Z","id":"892dccda-12a5-4e8e-8b16-a3d64a9bf3db","details":{"issuance_nav_per_unit":100.0,"issued_units":100.0},"description":"Deposited 10,000 Rials.","portfolio":{"uuid":"f9a81ad9-3a66-4a30-879d-d2aaa58bd400","name":"porfto0"}}],"total_pages":1}'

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
            'description': 'Withdraw 1,100 Rials.',
            'details': {'redeemed_units': 10.0, 'redemption_nav_per_unit': 110.0},
            'id': '892dccda-12a5-4e8e-8b16-a3d64a9bf2db',
            'portfolio': {
                'name': 'porfto0',
                'uuid': 'f9a81ad9-3a66-4a30-879d-d2aaa58bd400',
            },
        }
    ],
    'total_pages': 1,
}

snapshots[
    'TestAllPortfolioManagerActionsAPI.test_portfolioManagerWithAllActionsExists_listAPICalledWithAnotherSecurityFilter_correctResponseReturned 1'
] = b'{"count":5,"next":null,"previous":null,"results":[{"action_type":"capital_raise","datetime":"2023-01-05T12:00:00Z","id":"812dccda-12a5-4e8e-8b16-a3d64a9bf3db","details":{"security":{"id":"an_id_is_here","name":"foo","symbol":"bar","security_type":"stock"},"stock_right_security":{"id":"6985","name":"sec1","symbol":"das","security_type":"stock"},"owned_shares_count_before_raise":20,"action_type":"capital_raise","capital_before_raise":100000.0,"market_cap_before_raise":100000.0,"outsiders_equity_amount":50000.0,"share_premium_amount":50000.0,"accumulated_profit_amount":0.0,"retained_earnings_amount":0.0,"revaluation_amount":0.0},"description":"Earned 5 number of sec1 (das) as stock right security and 5 number of foo (bar) as bonus shares","portfolio":{"uuid":"f9a81ad9-3a66-4a30-879d-d2aaa58bd401","name":"porfto1"}},{"action_type":"checkout_and_withdrawal","datetime":"2023-01-07T14:00:00Z","id":"492dccda-12a5-4e8e-8b16-a3d64a9bf3db","details":{"security":{"id":"6985","name":"sec1","symbol":"das","security_type":"stock"},"action_type":"checkout_and_withdrawal","amount":200,"redemption_nav_per_unit":100.0},"description":"Withdraw 200 Rials for withdrawal of receivables of sec1 (das) security","portfolio":{"uuid":"f9a81ad9-3a66-4a30-879d-d2aaa58bd404","name":"porfto4"}},{"action_type":"stock_right_usage","datetime":"2023-01-08T14:00:00Z","id":"292dccda-12a5-4e8e-8b16-a3d64a9bf3db","details":{"original_security":{"id":"an_id_is_here","name":"foo","symbol":"bar","security_type":"stock"},"stock_right_security":{"id":"6985","name":"sec1","symbol":"das","security_type":"stock"},"action_type":"stock_right_usage","used_volume":3},"description":"Change 3 number of stock right of foo (bar) to foo (bar) for a total value of 3,000 Rials by using the stock securities of security foo (bar)","portfolio":{"uuid":"f9a81ad9-3a66-4a30-879d-d2aaa58bd401","name":"porfto1"}},{"action_type":"denied_stock_right_usage","datetime":"2023-01-08T14:00:00Z","id":"bbab364a-cec1-48b3-93bb-af7fc276a9f1","details":{"original_security":{"id":"an_id_is_here","name":"foo","symbol":"bar","security_type":"stock"},"stock_right_security":{"id":"6985","name":"sec1","symbol":"das","security_type":"stock"},"action_type":"denied_stock_right_usage","used_volume":3},"description":"Change 3 number of stock right of foo (bar) to foo (bar)","portfolio":{"uuid":"f9a81ad9-3a66-4a30-879d-d2aaa58bd401","name":"porfto1"}},{"action_type":"stock_right_dismissal","datetime":"2023-01-09T14:00:00Z","id":"892dccda-18a5-4e8e-8b16-a3d64a9bf3db","details":{"stock_right_security":{"id":"6985","name":"sec1","symbol":"das","security_type":"stock"},"action_type":"stock_right_dismissal","dismissed_volume":2,"total_receivable_amount":200},"description":"Earned 200 Rials as receivables and lost 2 number of sec1 (das) for dismissal of stock right securities","portfolio":{"uuid":"f9a81ad9-3a66-4a30-879d-d2aaa58bd401","name":"porfto1"}}],"total_pages":1}'

snapshots[
    'TestAllPortfolioManagerActionsAPI.test_portfolioManagerWithAllActionsExists_listAPICalledWithSecurityFilter_correctResponseReturned 1'
] = b'{"count":13,"next":null,"previous":null,"results":[{"action_type":"buy","datetime":"2023-01-03T12:00:00Z","id":"892dccda-12a5-4e8e-8b16-a1d64a9bf3db","details":{"inoperative_price":100,"total_value":2000,"volume":20,"security":{"id":"an_id_is_here","name":"foo","symbol":"bar","security_type":"stock"}},"description":"Buy 20 number of foo (bar) security for a price of 100 Rials per share for a total of 2,000 Rials.","portfolio":{"uuid":"f9a81ad9-3a66-4a30-879d-d2aaa58bd401","name":"porfto1"}},{"action_type":"sale","datetime":"2023-01-04T12:00:00Z","id":"892dccda-12a5-2e8e-8b16-a3d64a9bf3db","details":{"inoperative_price":90,"volume":10,"total_value":900,"security":{"id":"an_id_is_here","name":"foo","symbol":"bar","security_type":"stock"}},"description":"Sold 10 number of foo (bar) security for a price of 90 Rials per share for a total of 900 Rials.","portfolio":{"uuid":"f9a81ad9-3a66-4a30-879d-d2aaa58bd402","name":"porfto2"}},{"action_type":"capital_raise","datetime":"2023-01-05T12:00:00Z","id":"812dccda-12a5-4e8e-8b16-a3d64a9bf3db","details":{"security":{"id":"an_id_is_here","name":"foo","symbol":"bar","security_type":"stock"},"stock_right_security":{"id":"6985","name":"sec1","symbol":"das","security_type":"stock"},"owned_shares_count_before_raise":20,"action_type":"capital_raise","capital_before_raise":100000.0,"market_cap_before_raise":100000.0,"outsiders_equity_amount":50000.0,"share_premium_amount":50000.0,"accumulated_profit_amount":0.0,"retained_earnings_amount":0.0,"revaluation_amount":0.0},"description":"Earned 5 number of sec1 (das) as stock right security and 5 number of foo (bar) as bonus shares","portfolio":{"uuid":"f9a81ad9-3a66-4a30-879d-d2aaa58bd401","name":"porfto1"}},{"action_type":"capital_raise_registration","datetime":"2023-01-06T12:00:00Z","id":"812dccda-12a5-4e8e-8b16-a3d64a9bf6fb","details":{"security":{"id":"an_id_is_here","name":"foo","symbol":"bar","security_type":"stock"},"registered_bonus_shares_count":5,"action_type":"capital_raise_registration"},"description":"Total volume of 5 made tradable by registration of capital raise of security foo (bar)","portfolio":{"uuid":"f9a81ad9-3a66-4a30-879d-d2aaa58bd401","name":"porfto1"}},{"action_type":"dps","datetime":"2023-01-06T13:00:00Z","id":"892dccda-12a5-4e8e-8b16-a7d64a9bf3db","details":{"security":{"id":"an_id_is_here","name":"foo","symbol":"bar","security_type":"stock"},"action_type":"dps","dividend_per_share":20.0,"payday":null,"share_count":30},"description":"Earned 600 Rials from dividend profit of foo (bar) security for holding 30 of shares for a profit of 20 Rials per share.","portfolio":{"uuid":"f9a81ad9-3a66-4a30-879d-d2aaa58bd401","name":"porfto1"}},{"action_type":"checkout_and_deposit","datetime":"2023-01-07T13:00:00Z","id":"4e1cea33-975a-4335-a1f4-8e50711d4269","details":{"security":{"id":"an_id_is_here","name":"foo","symbol":"bar","security_type":"stock"},"action_type":"checkout_and_deposit","amount":600},"description":"Add 600 Rials to balance for receiving the receivable of foo (bar) security","portfolio":{"uuid":"f9a81ad9-3a66-4a30-879d-d2aaa58bd402","name":"porfto2"}},{"action_type":"stock_right_usage","datetime":"2023-01-08T14:00:00Z","id":"292dccda-12a5-4e8e-8b16-a3d64a9bf3db","details":{"original_security":{"id":"an_id_is_here","name":"foo","symbol":"bar","security_type":"stock"},"stock_right_security":{"id":"6985","name":"sec1","symbol":"das","security_type":"stock"},"action_type":"stock_right_usage","used_volume":3},"description":"Change 3 number of stock right of foo (bar) to foo (bar) for a total value of 3,000 Rials by using the stock securities of security foo (bar)","portfolio":{"uuid":"f9a81ad9-3a66-4a30-879d-d2aaa58bd401","name":"porfto1"}},{"action_type":"denied_stock_right_usage","datetime":"2023-01-08T14:00:00Z","id":"bbab364a-cec1-48b3-93bb-af7fc276a9f1","details":{"original_security":{"id":"an_id_is_here","name":"foo","symbol":"bar","security_type":"stock"},"stock_right_security":{"id":"6985","name":"sec1","symbol":"das","security_type":"stock"},"action_type":"denied_stock_right_usage","used_volume":3},"description":"Change 3 number of stock right of foo (bar) to foo (bar)","portfolio":{"uuid":"f9a81ad9-3a66-4a30-879d-d2aaa58bd401","name":"porfto1"}},{"action_type":"security_deposit","datetime":"2023-01-10T14:00:00Z","id":"872dccda-18a5-4e8e-8416-a3d64a9bf3db","details":{"total_paid_amount":5000,"deposit_volume":100,"security":{"id":"an_id_is_here","name":"foo","symbol":"bar","security_type":"stock"},"deposit_price":100,"issuance_nav_per_unit":100},"description":"Transferred 100 numbers of foo (bar) for a total value of 10,000 into portfolio","portfolio":{"uuid":"f9a81ad9-3a66-4a30-879d-d2aaa58bd401","name":"porfto1"}},{"action_type":"security_withdrawal","datetime":"2023-01-11T14:00:00Z","id":"192dccda-18d5-4e8e-8616-a3d64a9bf3db","details":{"security":{"id":"an_id_is_here","name":"foo","symbol":"bar","security_type":"stock"},"withdrawal_volume":50,"withdrawal_price":100,"redemption_nav_per_unit":100.0},"description":"Transferred 50 numbers of foo (bar) for a total value of 5,000 out of portfolio","portfolio":{"uuid":"f9a81ad9-3a66-4a30-879d-d2aaa58bd401","name":"porfto1"}},{"action_type":"option_settlement","datetime":"2023-10-10T13:00:00Z","id":"5b2ce62c-8431-4f28-be44-a8174fbf9d18","details":{"option_type":"call","security":{"id":"9029","name":"pullout-stock","symbol":"\xd8\xb6unluck","security_type":"option"},"underlying_asset":{"id":"an_id_is_here","name":"foo","symbol":"bar","security_type":"stock"},"strike_price":1100,"contract_size":1000,"underlying_asset_price":1300,"dismissed_volume":30,"cash_settlement_volume":100,"physical_settlement_volume":200,"position":"long"},"description":"Balance change of  -200,000,000 Rials, -330 change in number of pullout-stock (\xd8\xb6unluck) option contracts and 200,000 change in number of foo (bar)","portfolio":{"uuid":"f9a81ad9-3a66-4a30-879d-d2aaa58bd402","name":"porfto2"}},{"action_type":"receivable_transfer","datetime":"2023-11-06T13:00:00Z","id":"892dccda-12a5-4e8e-8b16-a7d64a9bf3de","details":{"security":{"id":"an_id_is_here","name":"foo","symbol":"bar","security_type":"stock"},"action_type":"receivable_transfer","payday":null,"total_receivable_volume":10,"total_receivable_amount":2000},"description":"Added receivable with total value of 2,000 Rials and total volume of 10 for the foo (bar) security","portfolio":{"uuid":"f9a81ad9-3a66-4a30-879d-d2aaa58bd401","name":"porfto1"}},{"action_type":"underwrite_conversion","datetime":"2023-11-10T12:35:00Z","id":"b470e517-717f-4bea-92a5-0176778df815","details":{"volume":100,"underwrite_security":{"id":"underwrite_enigma_id","name":"underwrites-foo","symbol":"underwrites-bar","security_type":"stock"},"underlying_asset":{"id":"an_id_is_here","name":"foo","symbol":"bar","security_type":"stock"}},"description":"Earned 100 number of foo (bar) security for underwrite of underwrites-foo (underwrites-bar).","portfolio":{"uuid":"f9a81ad9-3a66-4a30-879d-d2aaa58bd401","name":"porfto1"}}],"total_pages":1}'

snapshots[
    'TestAllPortfolioManagerActionsAPI.test_portfolioManagerWithAllActionsExists_listAPICalledWithSecurityFilter_correctResponseReturned 2'
] = b'{"count":1,"next":null,"previous":null,"results":[{"action_type":"investment_yield","datetime":"2023-01-19T12:00:00Z","id":"5b2ce62c-8431-4f28-be44-a8174fbf6d18","details":{"total_value":81000000,"security":{"id":"394","name":"fund_sec","symbol":"fund1","security_type":"fund"}},"description":"Earned 81,000,000 Rials as yield of fund_sec (fund1) security .","portfolio":{"uuid":"f9a81ad9-3a66-4a30-879d-d2aaa58bd401","name":"porfto1"}}],"total_pages":1}'

snapshots[
    'TestAllPortfolioManagerActionsAPI.test_portfolioManagerWithAllActionsExists_listAPICalledWithSecurityFilter_correctResponseReturned 3'
] = b'{"count":1,"next":null,"previous":null,"results":[{"action_type":"underwrite_conversion","datetime":"2023-11-10T12:35:00Z","id":"b470e517-717f-4bea-92a5-0176778df815","details":{"volume":100,"underwrite_security":{"id":"underwrite_enigma_id","name":"underwrites-foo","symbol":"underwrites-bar","security_type":"stock"},"underlying_asset":{"id":"an_id_is_here","name":"foo","symbol":"bar","security_type":"stock"}},"description":"Earned 100 number of foo (bar) security for underwrite of underwrites-foo (underwrites-bar).","portfolio":{"uuid":"f9a81ad9-3a66-4a30-879d-d2aaa58bd401","name":"porfto1"}}],"total_pages":1}'

snapshots[
    'TestAllPortfolioManagerActionsAPI.test_portfolioManagerWithAllActionsExists_listAPICalledWithSecurityTypeFilter_correctResponseReturned 1'
] = b'{"count":1,"next":null,"previous":null,"results":[{"action_type":"investment_yield","datetime":"2023-01-19T12:00:00Z","id":"5b2ce62c-8431-4f28-be44-a8174fbf6d18","details":{"total_value":81000000,"security":{"id":"394","name":"fund_sec","symbol":"fund1","security_type":"fund"}},"description":"Earned 81,000,000 Rials as yield of fund_sec (fund1) security .","portfolio":{"uuid":"f9a81ad9-3a66-4a30-879d-d2aaa58bd401","name":"porfto1"}}],"total_pages":1}'

snapshots[
    'TestAllPortfolioManagerActionsAPI.test_portfolioManagerWithAllActionsExists_listAPICalledWithWrongActionTypeFilter_correctResponseReturned 1'
] = b'{"action_type":["Select a valid choice. bullshit is not one of the available choices."]}'

snapshots[
    'TestAllPortfolioManagerActionsAPI.test_portfolioManagerWithAllActionsExists_listAPICalled_correctResponseReturned 1'
] = {
    'count': 21,
    'next': None,
    'previous': None,
    'results': [
        {
            'action_type': 'deposit',
            'datetime': '2023-01-01T12:00:00Z',
            'description': 'Deposited 10,000 Rials.',
            'details': {'issuance_nav_per_unit': 100.0, 'issued_units': 100.0},
            'id': '892dccda-12a5-4e8e-8b16-a3d64a9bf3db',
            'portfolio': {
                'name': 'porfto0',
                'uuid': 'f9a81ad9-3a66-4a30-879d-d2aaa58bd400',
            },
        },
        {
            'action_type': 'withdrawal',
            'datetime': '2023-01-02T12:00:00Z',
            'description': 'Withdraw 1,100 Rials.',
            'details': {'redeemed_units': 10.0, 'redemption_nav_per_unit': 110.0},
            'id': '892dccda-12a5-4e8e-8b16-a3d64a9bf2db',
            'portfolio': {
                'name': 'porfto0',
                'uuid': 'f9a81ad9-3a66-4a30-879d-d2aaa58bd400',
            },
        },
        {
            'action_type': 'buy',
            'datetime': '2023-01-03T12:00:00Z',
            'description': 'Buy 20 number of foo (bar) security for a price of 100 Rials per share for a total of 2,000 Rials.',
            'details': {
                'inoperative_price': 100,
                'security': {
                    'id': 'an_id_is_here',
                    'name': 'foo',
                    'security_type': 'stock',
                    'symbol': 'bar',
                },
                'total_value': 2000,
                'volume': 20,
            },
            'id': '892dccda-12a5-4e8e-8b16-a1d64a9bf3db',
            'portfolio': {
                'name': 'porfto1',
                'uuid': 'f9a81ad9-3a66-4a30-879d-d2aaa58bd401',
            },
        },
        {
            'action_type': 'sale',
            'datetime': '2023-01-04T12:00:00Z',
            'description': 'Sold 10 number of foo (bar) security for a price of 90 Rials per share for a total of 900 Rials.',
            'details': {
                'inoperative_price': 90,
                'security': {
                    'id': 'an_id_is_here',
                    'name': 'foo',
                    'security_type': 'stock',
                    'symbol': 'bar',
                },
                'total_value': 900,
                'volume': 10,
            },
            'id': '892dccda-12a5-2e8e-8b16-a3d64a9bf3db',
            'portfolio': {
                'name': 'porfto2',
                'uuid': 'f9a81ad9-3a66-4a30-879d-d2aaa58bd402',
            },
        },
        {
            'action_type': 'capital_raise',
            'datetime': '2023-01-05T12:00:00Z',
            'description': 'Earned 5 number of sec1 (das) as stock right security and 5 number of foo (bar) as bonus shares',
            'details': {
                'accumulated_profit_amount': 0.0,
                'action_type': 'capital_raise',
                'capital_before_raise': 100000.0,
                'market_cap_before_raise': 100000.0,
                'outsiders_equity_amount': 50000.0,
                'owned_shares_count_before_raise': 20,
                'retained_earnings_amount': 0.0,
                'revaluation_amount': 0.0,
                'security': {
                    'id': 'an_id_is_here',
                    'name': 'foo',
                    'security_type': 'stock',
                    'symbol': 'bar',
                },
                'share_premium_amount': 50000.0,
                'stock_right_security': {
                    'id': '6985',
                    'name': 'sec1',
                    'security_type': 'stock',
                    'symbol': 'das',
                },
            },
            'id': '812dccda-12a5-4e8e-8b16-a3d64a9bf3db',
            'portfolio': {
                'name': 'porfto1',
                'uuid': 'f9a81ad9-3a66-4a30-879d-d2aaa58bd401',
            },
        },
        {
            'action_type': 'pm_commission',
            'datetime': '2023-01-05T12:00:00Z',
            'description': 'Withdraw 150 Rials from portfolio as portfolio manager commission.',
            'details': {'amount': 150.0, 'portfolio_manager_description': None},
            'id': '852dccda-12a5-4e8e-8b16-a3d64a9bf3db',
            'portfolio': {
                'name': 'porfto2',
                'uuid': 'f9a81ad9-3a66-4a30-879d-d2aaa58bd402',
            },
        },
        {
            'action_type': 'financial_cost',
            'datetime': '2023-01-05T13:00:00Z',
            'description': 'Withdraw 50 Rials from portfolio as financial cost.',
            'details': {'amount': 50.0},
            'id': '892dccda-12a5-4e8e-8b76-a3d64a9bf3db',
            'portfolio': {
                'name': 'porfto3',
                'uuid': 'f9a81ad9-3a66-4a30-879d-d2aaa58bd403',
            },
        },
        {
            'action_type': 'capital_raise_registration',
            'datetime': '2023-01-06T12:00:00Z',
            'description': 'Total volume of 5 made tradable by registration of capital raise of security foo (bar)',
            'details': {
                'action_type': 'capital_raise_registration',
                'registered_bonus_shares_count': 5,
                'security': {
                    'id': 'an_id_is_here',
                    'name': 'foo',
                    'security_type': 'stock',
                    'symbol': 'bar',
                },
            },
            'id': '812dccda-12a5-4e8e-8b16-a3d64a9bf6fb',
            'portfolio': {
                'name': 'porfto1',
                'uuid': 'f9a81ad9-3a66-4a30-879d-d2aaa58bd401',
            },
        },
        {
            'action_type': 'dps',
            'datetime': '2023-01-06T13:00:00Z',
            'description': 'Earned 600 Rials from dividend profit of foo (bar) security for holding 30 of shares for a profit of 20 Rials per share.',
            'details': {
                'action_type': 'dps',
                'dividend_per_share': 20.0,
                'payday': None,
                'security': {
                    'id': 'an_id_is_here',
                    'name': 'foo',
                    'security_type': 'stock',
                    'symbol': 'bar',
                },
                'share_count': 30,
            },
            'id': '892dccda-12a5-4e8e-8b16-a7d64a9bf3db',
            'portfolio': {
                'name': 'porfto1',
                'uuid': 'f9a81ad9-3a66-4a30-879d-d2aaa58bd401',
            },
        },
        {
            'action_type': 'checkout_and_deposit',
            'datetime': '2023-01-07T13:00:00Z',
            'description': 'Add 600 Rials to balance for receiving the receivable of foo (bar) security',
            'details': {
                'action_type': 'checkout_and_deposit',
                'amount': 600,
                'security': {
                    'id': 'an_id_is_here',
                    'name': 'foo',
                    'security_type': 'stock',
                    'symbol': 'bar',
                },
            },
            'id': '4e1cea33-975a-4335-a1f4-8e50711d4269',
            'portfolio': {
                'name': 'porfto2',
                'uuid': 'f9a81ad9-3a66-4a30-879d-d2aaa58bd402',
            },
        },
        {
            'action_type': 'checkout_and_withdrawal',
            'datetime': '2023-01-07T14:00:00Z',
            'description': 'Withdraw 200 Rials for withdrawal of receivables of sec1 (das) security',
            'details': {
                'action_type': 'checkout_and_withdrawal',
                'amount': 200,
                'redemption_nav_per_unit': 100.0,
                'security': {
                    'id': '6985',
                    'name': 'sec1',
                    'security_type': 'stock',
                    'symbol': 'das',
                },
            },
            'id': '492dccda-12a5-4e8e-8b16-a3d64a9bf3db',
            'portfolio': {
                'name': 'porfto4',
                'uuid': 'f9a81ad9-3a66-4a30-879d-d2aaa58bd404',
            },
        },
        {
            'action_type': 'stock_right_usage',
            'datetime': '2023-01-08T14:00:00Z',
            'description': 'Change 3 number of stock right of foo (bar) to foo (bar) for a total value of 3,000 Rials by using the stock securities of security foo (bar)',
            'details': {
                'action_type': 'stock_right_usage',
                'original_security': {
                    'id': 'an_id_is_here',
                    'name': 'foo',
                    'security_type': 'stock',
                    'symbol': 'bar',
                },
                'stock_right_security': {
                    'id': '6985',
                    'name': 'sec1',
                    'security_type': 'stock',
                    'symbol': 'das',
                },
                'used_volume': 3,
            },
            'id': '292dccda-12a5-4e8e-8b16-a3d64a9bf3db',
            'portfolio': {
                'name': 'porfto1',
                'uuid': 'f9a81ad9-3a66-4a30-879d-d2aaa58bd401',
            },
        },
        {
            'action_type': 'denied_stock_right_usage',
            'datetime': '2023-01-08T14:00:00Z',
            'description': 'Change 3 number of stock right of foo (bar) to foo (bar)',
            'details': {
                'action_type': 'denied_stock_right_usage',
                'original_security': {
                    'id': 'an_id_is_here',
                    'name': 'foo',
                    'security_type': 'stock',
                    'symbol': 'bar',
                },
                'stock_right_security': {
                    'id': '6985',
                    'name': 'sec1',
                    'security_type': 'stock',
                    'symbol': 'das',
                },
                'used_volume': 3,
            },
            'id': 'bbab364a-cec1-48b3-93bb-af7fc276a9f1',
            'portfolio': {
                'name': 'porfto1',
                'uuid': 'f9a81ad9-3a66-4a30-879d-d2aaa58bd401',
            },
        },
        {
            'action_type': 'stock_right_dismissal',
            'datetime': '2023-01-09T14:00:00Z',
            'description': 'Earned 200 Rials as receivables and lost 2 number of sec1 (das) for dismissal of stock right securities',
            'details': {
                'action_type': 'stock_right_dismissal',
                'dismissed_volume': 2,
                'stock_right_security': {
                    'id': '6985',
                    'name': 'sec1',
                    'security_type': 'stock',
                    'symbol': 'das',
                },
                'total_receivable_amount': 200,
            },
            'id': '892dccda-18a5-4e8e-8b16-a3d64a9bf3db',
            'portfolio': {
                'name': 'porfto1',
                'uuid': 'f9a81ad9-3a66-4a30-879d-d2aaa58bd401',
            },
        },
        {
            'action_type': 'security_deposit',
            'datetime': '2023-01-10T14:00:00Z',
            'description': 'Transferred 100 numbers of foo (bar) for a total value of 10,000 into portfolio',
            'details': {
                'deposit_price': 100,
                'deposit_volume': 100,
                'issuance_nav_per_unit': 100,
                'security': {
                    'id': 'an_id_is_here',
                    'name': 'foo',
                    'security_type': 'stock',
                    'symbol': 'bar',
                },
                'total_paid_amount': 5000,
            },
            'id': '872dccda-18a5-4e8e-8416-a3d64a9bf3db',
            'portfolio': {
                'name': 'porfto1',
                'uuid': 'f9a81ad9-3a66-4a30-879d-d2aaa58bd401',
            },
        },
        {
            'action_type': 'security_withdrawal',
            'datetime': '2023-01-11T14:00:00Z',
            'description': 'Transferred 50 numbers of foo (bar) for a total value of 5,000 out of portfolio',
            'details': {
                'redemption_nav_per_unit': 100.0,
                'security': {
                    'id': 'an_id_is_here',
                    'name': 'foo',
                    'security_type': 'stock',
                    'symbol': 'bar',
                },
                'withdrawal_price': 100,
                'withdrawal_volume': 50,
            },
            'id': '192dccda-18d5-4e8e-8616-a3d64a9bf3db',
            'portfolio': {
                'name': 'porfto1',
                'uuid': 'f9a81ad9-3a66-4a30-879d-d2aaa58bd401',
            },
        },
        {
            'action_type': 'investment_yield',
            'datetime': '2023-01-19T12:00:00Z',
            'description': 'Earned 81,000,000 Rials as yield of fund_sec (fund1) security .',
            'details': {
                'security': {
                    'id': '394',
                    'name': 'fund_sec',
                    'security_type': 'fund',
                    'symbol': 'fund1',
                },
                'total_value': 81000000,
            },
            'id': '5b2ce62c-8431-4f28-be44-a8174fbf6d18',
            'portfolio': {
                'name': 'porfto1',
                'uuid': 'f9a81ad9-3a66-4a30-879d-d2aaa58bd401',
            },
        },
        {
            'action_type': 'option_settlement',
            'datetime': '2023-10-10T13:00:00Z',
            'description': 'Balance change of  -200,000,000 Rials, -330 change in number of pullout-stock (ضunluck) option contracts and 200,000 change in number of foo (bar)',
            'details': {
                'cash_settlement_volume': 100,
                'contract_size': 1000,
                'dismissed_volume': 30,
                'option_type': 'call',
                'physical_settlement_volume': 200,
                'position': 'long',
                'security': {
                    'id': '9029',
                    'name': 'pullout-stock',
                    'security_type': 'option',
                    'symbol': 'ضunluck',
                },
                'strike_price': 1100,
                'underlying_asset': {
                    'id': 'an_id_is_here',
                    'name': 'foo',
                    'security_type': 'stock',
                    'symbol': 'bar',
                },
                'underlying_asset_price': 1300,
            },
            'id': '5b2ce62c-8431-4f28-be44-a8174fbf9d18',
            'portfolio': {
                'name': 'porfto2',
                'uuid': 'f9a81ad9-3a66-4a30-879d-d2aaa58bd402',
            },
        },
        {
            'action_type': 'income',
            'datetime': '2023-10-11T12:40:00Z',
            'description': 'Earned 1,000 Rials as income.',
            'details': {'amount': 1000, 'portfolio_manager_description': None},
            'id': '9da86c92-0571-42ea-98a5-9d1d337519c2',
            'portfolio': {
                'name': 'porfto1',
                'uuid': 'f9a81ad9-3a66-4a30-879d-d2aaa58bd401',
            },
        },
        {
            'action_type': 'receivable_transfer',
            'datetime': '2023-11-06T13:00:00Z',
            'description': 'Added receivable with total value of 2,000 Rials and total volume of 10 for the foo (bar) security',
            'details': {
                'action_type': 'receivable_transfer',
                'payday': None,
                'security': {
                    'id': 'an_id_is_here',
                    'name': 'foo',
                    'security_type': 'stock',
                    'symbol': 'bar',
                },
                'total_receivable_amount': 2000,
                'total_receivable_volume': 10,
            },
            'id': '892dccda-12a5-4e8e-8b16-a7d64a9bf3de',
            'portfolio': {
                'name': 'porfto1',
                'uuid': 'f9a81ad9-3a66-4a30-879d-d2aaa58bd401',
            },
        },
        {
            'action_type': 'underwrite_conversion',
            'datetime': '2023-11-10T12:35:00Z',
            'description': 'Earned 100 number of foo (bar) security for underwrite of underwrites-foo (underwrites-bar).',
            'details': {
                'underlying_asset': {
                    'id': 'an_id_is_here',
                    'name': 'foo',
                    'security_type': 'stock',
                    'symbol': 'bar',
                },
                'underwrite_security': {
                    'id': 'underwrite_enigma_id',
                    'name': 'underwrites-foo',
                    'security_type': 'stock',
                    'symbol': 'underwrites-bar',
                },
                'volume': 100,
            },
            'id': 'b470e517-717f-4bea-92a5-0176778df815',
            'portfolio': {
                'name': 'porfto1',
                'uuid': 'f9a81ad9-3a66-4a30-879d-d2aaa58bd401',
            },
        },
    ],
    'total_pages': 1,
}

snapshots[
    'TestAllPortfolioManagerActionsAPI.test_portfolioManagerWithAllActionsExists_listAPIWithFilterCalled_allActionsAreFilteredCorrectly 1'
] = {
    'count': 21,
    'next': None,
    'previous': None,
    'results': [
        {
            'action_type': 'deposit',
            'datetime': '2023-01-01T12:00:00Z',
            'description': 'Deposited 10,000 Rials.',
            'details': {'issuance_nav_per_unit': 100.0, 'issued_units': 100.0},
            'id': '892dccda-12a5-4e8e-8b16-a3d64a9bf3db',
            'portfolio': {
                'name': 'porfto0',
                'uuid': 'f9a81ad9-3a66-4a30-879d-d2aaa58bd400',
            },
        },
        {
            'action_type': 'withdrawal',
            'datetime': '2023-01-02T12:00:00Z',
            'description': 'Withdraw 1,100 Rials.',
            'details': {'redeemed_units': 10.0, 'redemption_nav_per_unit': 110.0},
            'id': '892dccda-12a5-4e8e-8b16-a3d64a9bf2db',
            'portfolio': {
                'name': 'porfto0',
                'uuid': 'f9a81ad9-3a66-4a30-879d-d2aaa58bd400',
            },
        },
        {
            'action_type': 'buy',
            'datetime': '2023-01-03T12:00:00Z',
            'description': 'Buy 20 number of foo (bar) security for a price of 100 Rials per share for a total of 2,000 Rials.',
            'details': {
                'inoperative_price': 100,
                'security': {
                    'id': 'an_id_is_here',
                    'name': 'foo',
                    'security_type': 'stock',
                    'symbol': 'bar',
                },
                'total_value': 2000,
                'volume': 20,
            },
            'id': '892dccda-12a5-4e8e-8b16-a1d64a9bf3db',
            'portfolio': {
                'name': 'porfto1',
                'uuid': 'f9a81ad9-3a66-4a30-879d-d2aaa58bd401',
            },
        },
        {
            'action_type': 'sale',
            'datetime': '2023-01-04T12:00:00Z',
            'description': 'Sold 10 number of foo (bar) security for a price of 90 Rials per share for a total of 900 Rials.',
            'details': {
                'inoperative_price': 90,
                'security': {
                    'id': 'an_id_is_here',
                    'name': 'foo',
                    'security_type': 'stock',
                    'symbol': 'bar',
                },
                'total_value': 900,
                'volume': 10,
            },
            'id': '892dccda-12a5-2e8e-8b16-a3d64a9bf3db',
            'portfolio': {
                'name': 'porfto2',
                'uuid': 'f9a81ad9-3a66-4a30-879d-d2aaa58bd402',
            },
        },
        {
            'action_type': 'capital_raise',
            'datetime': '2023-01-05T12:00:00Z',
            'description': 'Earned 5 number of sec1 (das) as stock right security and 5 number of foo (bar) as bonus shares',
            'details': {
                'accumulated_profit_amount': 0.0,
                'action_type': 'capital_raise',
                'capital_before_raise': 100000.0,
                'market_cap_before_raise': 100000.0,
                'outsiders_equity_amount': 50000.0,
                'owned_shares_count_before_raise': 20,
                'retained_earnings_amount': 0.0,
                'revaluation_amount': 0.0,
                'security': {
                    'id': 'an_id_is_here',
                    'name': 'foo',
                    'security_type': 'stock',
                    'symbol': 'bar',
                },
                'share_premium_amount': 50000.0,
                'stock_right_security': {
                    'id': '6985',
                    'name': 'sec1',
                    'security_type': 'stock',
                    'symbol': 'das',
                },
            },
            'id': '812dccda-12a5-4e8e-8b16-a3d64a9bf3db',
            'portfolio': {
                'name': 'porfto1',
                'uuid': 'f9a81ad9-3a66-4a30-879d-d2aaa58bd401',
            },
        },
        {
            'action_type': 'pm_commission',
            'datetime': '2023-01-05T12:00:00Z',
            'description': 'Withdraw 150 Rials from portfolio as portfolio manager commission.',
            'details': {'amount': 150.0, 'portfolio_manager_description': None},
            'id': '852dccda-12a5-4e8e-8b16-a3d64a9bf3db',
            'portfolio': {
                'name': 'porfto2',
                'uuid': 'f9a81ad9-3a66-4a30-879d-d2aaa58bd402',
            },
        },
        {
            'action_type': 'financial_cost',
            'datetime': '2023-01-05T13:00:00Z',
            'description': 'Withdraw 50 Rials from portfolio as financial cost.',
            'details': {'amount': 50.0},
            'id': '892dccda-12a5-4e8e-8b76-a3d64a9bf3db',
            'portfolio': {
                'name': 'porfto3',
                'uuid': 'f9a81ad9-3a66-4a30-879d-d2aaa58bd403',
            },
        },
        {
            'action_type': 'capital_raise_registration',
            'datetime': '2023-01-06T12:00:00Z',
            'description': 'Total volume of 5 made tradable by registration of capital raise of security foo (bar)',
            'details': {
                'action_type': 'capital_raise_registration',
                'registered_bonus_shares_count': 5,
                'security': {
                    'id': 'an_id_is_here',
                    'name': 'foo',
                    'security_type': 'stock',
                    'symbol': 'bar',
                },
            },
            'id': '812dccda-12a5-4e8e-8b16-a3d64a9bf6fb',
            'portfolio': {
                'name': 'porfto1',
                'uuid': 'f9a81ad9-3a66-4a30-879d-d2aaa58bd401',
            },
        },
        {
            'action_type': 'dps',
            'datetime': '2023-01-06T13:00:00Z',
            'description': 'Earned 600 Rials from dividend profit of foo (bar) security for holding 30 of shares for a profit of 20 Rials per share.',
            'details': {
                'action_type': 'dps',
                'dividend_per_share': 20.0,
                'payday': None,
                'security': {
                    'id': 'an_id_is_here',
                    'name': 'foo',
                    'security_type': 'stock',
                    'symbol': 'bar',
                },
                'share_count': 30,
            },
            'id': '892dccda-12a5-4e8e-8b16-a7d64a9bf3db',
            'portfolio': {
                'name': 'porfto1',
                'uuid': 'f9a81ad9-3a66-4a30-879d-d2aaa58bd401',
            },
        },
        {
            'action_type': 'checkout_and_deposit',
            'datetime': '2023-01-07T13:00:00Z',
            'description': 'Add 600 Rials to balance for receiving the receivable of foo (bar) security',
            'details': {
                'action_type': 'checkout_and_deposit',
                'amount': 600,
                'security': {
                    'id': 'an_id_is_here',
                    'name': 'foo',
                    'security_type': 'stock',
                    'symbol': 'bar',
                },
            },
            'id': '4e1cea33-975a-4335-a1f4-8e50711d4269',
            'portfolio': {
                'name': 'porfto2',
                'uuid': 'f9a81ad9-3a66-4a30-879d-d2aaa58bd402',
            },
        },
        {
            'action_type': 'checkout_and_withdrawal',
            'datetime': '2023-01-07T14:00:00Z',
            'description': 'Withdraw 200 Rials for withdrawal of receivables of sec1 (das) security',
            'details': {
                'action_type': 'checkout_and_withdrawal',
                'amount': 200,
                'redemption_nav_per_unit': 100.0,
                'security': {
                    'id': '6985',
                    'name': 'sec1',
                    'security_type': 'stock',
                    'symbol': 'das',
                },
            },
            'id': '492dccda-12a5-4e8e-8b16-a3d64a9bf3db',
            'portfolio': {
                'name': 'porfto4',
                'uuid': 'f9a81ad9-3a66-4a30-879d-d2aaa58bd404',
            },
        },
        {
            'action_type': 'stock_right_usage',
            'datetime': '2023-01-08T14:00:00Z',
            'description': 'Change 3 number of stock right of foo (bar) to foo (bar) for a total value of 3,000 Rials by using the stock securities of security foo (bar)',
            'details': {
                'action_type': 'stock_right_usage',
                'original_security': {
                    'id': 'an_id_is_here',
                    'name': 'foo',
                    'security_type': 'stock',
                    'symbol': 'bar',
                },
                'stock_right_security': {
                    'id': '6985',
                    'name': 'sec1',
                    'security_type': 'stock',
                    'symbol': 'das',
                },
                'used_volume': 3,
            },
            'id': '292dccda-12a5-4e8e-8b16-a3d64a9bf3db',
            'portfolio': {
                'name': 'porfto1',
                'uuid': 'f9a81ad9-3a66-4a30-879d-d2aaa58bd401',
            },
        },
        {
            'action_type': 'denied_stock_right_usage',
            'datetime': '2023-01-08T14:00:00Z',
            'description': 'Change 3 number of stock right of foo (bar) to foo (bar)',
            'details': {
                'action_type': 'denied_stock_right_usage',
                'original_security': {
                    'id': 'an_id_is_here',
                    'name': 'foo',
                    'security_type': 'stock',
                    'symbol': 'bar',
                },
                'stock_right_security': {
                    'id': '6985',
                    'name': 'sec1',
                    'security_type': 'stock',
                    'symbol': 'das',
                },
                'used_volume': 3,
            },
            'id': 'bbab364a-cec1-48b3-93bb-af7fc276a9f1',
            'portfolio': {
                'name': 'porfto1',
                'uuid': 'f9a81ad9-3a66-4a30-879d-d2aaa58bd401',
            },
        },
        {
            'action_type': 'stock_right_dismissal',
            'datetime': '2023-01-09T14:00:00Z',
            'description': 'Earned 200 Rials as receivables and lost 2 number of sec1 (das) for dismissal of stock right securities',
            'details': {
                'action_type': 'stock_right_dismissal',
                'dismissed_volume': 2,
                'stock_right_security': {
                    'id': '6985',
                    'name': 'sec1',
                    'security_type': 'stock',
                    'symbol': 'das',
                },
                'total_receivable_amount': 200,
            },
            'id': '892dccda-18a5-4e8e-8b16-a3d64a9bf3db',
            'portfolio': {
                'name': 'porfto1',
                'uuid': 'f9a81ad9-3a66-4a30-879d-d2aaa58bd401',
            },
        },
        {
            'action_type': 'security_deposit',
            'datetime': '2023-01-10T14:00:00Z',
            'description': 'Transferred 100 numbers of foo (bar) for a total value of 10,000 into portfolio',
            'details': {
                'deposit_price': 100,
                'deposit_volume': 100,
                'issuance_nav_per_unit': 100,
                'security': {
                    'id': 'an_id_is_here',
                    'name': 'foo',
                    'security_type': 'stock',
                    'symbol': 'bar',
                },
                'total_paid_amount': 5000,
            },
            'id': '872dccda-18a5-4e8e-8416-a3d64a9bf3db',
            'portfolio': {
                'name': 'porfto1',
                'uuid': 'f9a81ad9-3a66-4a30-879d-d2aaa58bd401',
            },
        },
        {
            'action_type': 'security_withdrawal',
            'datetime': '2023-01-11T14:00:00Z',
            'description': 'Transferred 50 numbers of foo (bar) for a total value of 5,000 out of portfolio',
            'details': {
                'redemption_nav_per_unit': 100.0,
                'security': {
                    'id': 'an_id_is_here',
                    'name': 'foo',
                    'security_type': 'stock',
                    'symbol': 'bar',
                },
                'withdrawal_price': 100,
                'withdrawal_volume': 50,
            },
            'id': '192dccda-18d5-4e8e-8616-a3d64a9bf3db',
            'portfolio': {
                'name': 'porfto1',
                'uuid': 'f9a81ad9-3a66-4a30-879d-d2aaa58bd401',
            },
        },
        {
            'action_type': 'investment_yield',
            'datetime': '2023-01-19T12:00:00Z',
            'description': 'Earned 81,000,000 Rials as yield of fund_sec (fund1) security .',
            'details': {
                'security': {
                    'id': '394',
                    'name': 'fund_sec',
                    'security_type': 'fund',
                    'symbol': 'fund1',
                },
                'total_value': 81000000,
            },
            'id': '5b2ce62c-8431-4f28-be44-a8174fbf6d18',
            'portfolio': {
                'name': 'porfto1',
                'uuid': 'f9a81ad9-3a66-4a30-879d-d2aaa58bd401',
            },
        },
        {
            'action_type': 'option_settlement',
            'datetime': '2023-10-10T13:00:00Z',
            'description': 'Balance change of  -200,000,000 Rials, -330 change in number of pullout-stock (ضunluck) option contracts and 200,000 change in number of foo (bar)',
            'details': {
                'cash_settlement_volume': 100,
                'contract_size': 1000,
                'dismissed_volume': 30,
                'option_type': 'call',
                'physical_settlement_volume': 200,
                'position': 'long',
                'security': {
                    'id': '9029',
                    'name': 'pullout-stock',
                    'security_type': 'option',
                    'symbol': 'ضunluck',
                },
                'strike_price': 1100,
                'underlying_asset': {
                    'id': 'an_id_is_here',
                    'name': 'foo',
                    'security_type': 'stock',
                    'symbol': 'bar',
                },
                'underlying_asset_price': 1300,
            },
            'id': '5b2ce62c-8431-4f28-be44-a8174fbf9d18',
            'portfolio': {
                'name': 'porfto2',
                'uuid': 'f9a81ad9-3a66-4a30-879d-d2aaa58bd402',
            },
        },
        {
            'action_type': 'income',
            'datetime': '2023-10-11T12:40:00Z',
            'description': 'Earned 1,000 Rials as income.',
            'details': {'amount': 1000, 'portfolio_manager_description': None},
            'id': '9da86c92-0571-42ea-98a5-9d1d337519c2',
            'portfolio': {
                'name': 'porfto1',
                'uuid': 'f9a81ad9-3a66-4a30-879d-d2aaa58bd401',
            },
        },
        {
            'action_type': 'receivable_transfer',
            'datetime': '2023-11-06T13:00:00Z',
            'description': 'Added receivable with total value of 2,000 Rials and total volume of 10 for the foo (bar) security',
            'details': {
                'action_type': 'receivable_transfer',
                'payday': None,
                'security': {
                    'id': 'an_id_is_here',
                    'name': 'foo',
                    'security_type': 'stock',
                    'symbol': 'bar',
                },
                'total_receivable_amount': 2000,
                'total_receivable_volume': 10,
            },
            'id': '892dccda-12a5-4e8e-8b16-a7d64a9bf3de',
            'portfolio': {
                'name': 'porfto1',
                'uuid': 'f9a81ad9-3a66-4a30-879d-d2aaa58bd401',
            },
        },
        {
            'action_type': 'underwrite_conversion',
            'datetime': '2023-11-10T12:35:00Z',
            'description': 'Earned 100 number of foo (bar) security for underwrite of underwrites-foo (underwrites-bar).',
            'details': {
                'underlying_asset': {
                    'id': 'an_id_is_here',
                    'name': 'foo',
                    'security_type': 'stock',
                    'symbol': 'bar',
                },
                'underwrite_security': {
                    'id': 'underwrite_enigma_id',
                    'name': 'underwrites-foo',
                    'security_type': 'stock',
                    'symbol': 'underwrites-bar',
                },
                'volume': 100,
            },
            'id': 'b470e517-717f-4bea-92a5-0176778df815',
            'portfolio': {
                'name': 'porfto1',
                'uuid': 'f9a81ad9-3a66-4a30-879d-d2aaa58bd401',
            },
        },
    ],
    'total_pages': 1,
}

snapshots[
    'TestAllPortfolioManagerActionsAPI.test_portfolioManagerWithAllActionsExists_listAPIWithMultipleFilterCalled_allActionsAreFilteredCorrectly 1'
] = {
    'count': 21,
    'next': None,
    'previous': None,
    'results': [
        {
            'action_type': 'deposit',
            'datetime': '2023-01-01T12:00:00Z',
            'description': 'Deposited 10,000 Rials.',
            'details': {'issuance_nav_per_unit': 100.0, 'issued_units': 100.0},
            'id': '892dccda-12a5-4e8e-8b16-a3d64a9bf3db',
            'portfolio': {
                'name': 'porfto0',
                'uuid': 'f9a81ad9-3a66-4a30-879d-d2aaa58bd400',
            },
        },
        {
            'action_type': 'withdrawal',
            'datetime': '2023-01-02T12:00:00Z',
            'description': 'Withdraw 1,100 Rials.',
            'details': {'redeemed_units': 10.0, 'redemption_nav_per_unit': 110.0},
            'id': '892dccda-12a5-4e8e-8b16-a3d64a9bf2db',
            'portfolio': {
                'name': 'porfto0',
                'uuid': 'f9a81ad9-3a66-4a30-879d-d2aaa58bd400',
            },
        },
        {
            'action_type': 'buy',
            'datetime': '2023-01-03T12:00:00Z',
            'description': 'Buy 20 number of foo (bar) security for a price of 100 Rials per share for a total of 2,000 Rials.',
            'details': {
                'inoperative_price': 100,
                'security': {
                    'id': 'an_id_is_here',
                    'name': 'foo',
                    'security_type': 'stock',
                    'symbol': 'bar',
                },
                'total_value': 2000,
                'volume': 20,
            },
            'id': '892dccda-12a5-4e8e-8b16-a1d64a9bf3db',
            'portfolio': {
                'name': 'porfto1',
                'uuid': 'f9a81ad9-3a66-4a30-879d-d2aaa58bd401',
            },
        },
        {
            'action_type': 'sale',
            'datetime': '2023-01-04T12:00:00Z',
            'description': 'Sold 10 number of foo (bar) security for a price of 90 Rials per share for a total of 900 Rials.',
            'details': {
                'inoperative_price': 90,
                'security': {
                    'id': 'an_id_is_here',
                    'name': 'foo',
                    'security_type': 'stock',
                    'symbol': 'bar',
                },
                'total_value': 900,
                'volume': 10,
            },
            'id': '892dccda-12a5-2e8e-8b16-a3d64a9bf3db',
            'portfolio': {
                'name': 'porfto2',
                'uuid': 'f9a81ad9-3a66-4a30-879d-d2aaa58bd402',
            },
        },
        {
            'action_type': 'capital_raise',
            'datetime': '2023-01-05T12:00:00Z',
            'description': 'Earned 5 number of sec1 (das) as stock right security and 5 number of foo (bar) as bonus shares',
            'details': {
                'accumulated_profit_amount': 0.0,
                'action_type': 'capital_raise',
                'capital_before_raise': 100000.0,
                'market_cap_before_raise': 100000.0,
                'outsiders_equity_amount': 50000.0,
                'owned_shares_count_before_raise': 20,
                'retained_earnings_amount': 0.0,
                'revaluation_amount': 0.0,
                'security': {
                    'id': 'an_id_is_here',
                    'name': 'foo',
                    'security_type': 'stock',
                    'symbol': 'bar',
                },
                'share_premium_amount': 50000.0,
                'stock_right_security': {
                    'id': '6985',
                    'name': 'sec1',
                    'security_type': 'stock',
                    'symbol': 'das',
                },
            },
            'id': '812dccda-12a5-4e8e-8b16-a3d64a9bf3db',
            'portfolio': {
                'name': 'porfto1',
                'uuid': 'f9a81ad9-3a66-4a30-879d-d2aaa58bd401',
            },
        },
        {
            'action_type': 'pm_commission',
            'datetime': '2023-01-05T12:00:00Z',
            'description': 'Withdraw 150 Rials from portfolio as portfolio manager commission.',
            'details': {'amount': 150.0, 'portfolio_manager_description': None},
            'id': '852dccda-12a5-4e8e-8b16-a3d64a9bf3db',
            'portfolio': {
                'name': 'porfto2',
                'uuid': 'f9a81ad9-3a66-4a30-879d-d2aaa58bd402',
            },
        },
        {
            'action_type': 'financial_cost',
            'datetime': '2023-01-05T13:00:00Z',
            'description': 'Withdraw 50 Rials from portfolio as financial cost.',
            'details': {'amount': 50.0},
            'id': '892dccda-12a5-4e8e-8b76-a3d64a9bf3db',
            'portfolio': {
                'name': 'porfto3',
                'uuid': 'f9a81ad9-3a66-4a30-879d-d2aaa58bd403',
            },
        },
        {
            'action_type': 'capital_raise_registration',
            'datetime': '2023-01-06T12:00:00Z',
            'description': 'Total volume of 5 made tradable by registration of capital raise of security foo (bar)',
            'details': {
                'action_type': 'capital_raise_registration',
                'registered_bonus_shares_count': 5,
                'security': {
                    'id': 'an_id_is_here',
                    'name': 'foo',
                    'security_type': 'stock',
                    'symbol': 'bar',
                },
            },
            'id': '812dccda-12a5-4e8e-8b16-a3d64a9bf6fb',
            'portfolio': {
                'name': 'porfto1',
                'uuid': 'f9a81ad9-3a66-4a30-879d-d2aaa58bd401',
            },
        },
        {
            'action_type': 'dps',
            'datetime': '2023-01-06T13:00:00Z',
            'description': 'Earned 600 Rials from dividend profit of foo (bar) security for holding 30 of shares for a profit of 20 Rials per share.',
            'details': {
                'action_type': 'dps',
                'dividend_per_share': 20.0,
                'payday': None,
                'security': {
                    'id': 'an_id_is_here',
                    'name': 'foo',
                    'security_type': 'stock',
                    'symbol': 'bar',
                },
                'share_count': 30,
            },
            'id': '892dccda-12a5-4e8e-8b16-a7d64a9bf3db',
            'portfolio': {
                'name': 'porfto1',
                'uuid': 'f9a81ad9-3a66-4a30-879d-d2aaa58bd401',
            },
        },
        {
            'action_type': 'checkout_and_deposit',
            'datetime': '2023-01-07T13:00:00Z',
            'description': 'Add 600 Rials to balance for receiving the receivable of foo (bar) security',
            'details': {
                'action_type': 'checkout_and_deposit',
                'amount': 600,
                'security': {
                    'id': 'an_id_is_here',
                    'name': 'foo',
                    'security_type': 'stock',
                    'symbol': 'bar',
                },
            },
            'id': '4e1cea33-975a-4335-a1f4-8e50711d4269',
            'portfolio': {
                'name': 'porfto2',
                'uuid': 'f9a81ad9-3a66-4a30-879d-d2aaa58bd402',
            },
        },
        {
            'action_type': 'checkout_and_withdrawal',
            'datetime': '2023-01-07T14:00:00Z',
            'description': 'Withdraw 200 Rials for withdrawal of receivables of sec1 (das) security',
            'details': {
                'action_type': 'checkout_and_withdrawal',
                'amount': 200,
                'redemption_nav_per_unit': 100.0,
                'security': {
                    'id': '6985',
                    'name': 'sec1',
                    'security_type': 'stock',
                    'symbol': 'das',
                },
            },
            'id': '492dccda-12a5-4e8e-8b16-a3d64a9bf3db',
            'portfolio': {
                'name': 'porfto4',
                'uuid': 'f9a81ad9-3a66-4a30-879d-d2aaa58bd404',
            },
        },
        {
            'action_type': 'stock_right_usage',
            'datetime': '2023-01-08T14:00:00Z',
            'description': 'Change 3 number of stock right of foo (bar) to foo (bar) for a total value of 3,000 Rials by using the stock securities of security foo (bar)',
            'details': {
                'action_type': 'stock_right_usage',
                'original_security': {
                    'id': 'an_id_is_here',
                    'name': 'foo',
                    'security_type': 'stock',
                    'symbol': 'bar',
                },
                'stock_right_security': {
                    'id': '6985',
                    'name': 'sec1',
                    'security_type': 'stock',
                    'symbol': 'das',
                },
                'used_volume': 3,
            },
            'id': '292dccda-12a5-4e8e-8b16-a3d64a9bf3db',
            'portfolio': {
                'name': 'porfto1',
                'uuid': 'f9a81ad9-3a66-4a30-879d-d2aaa58bd401',
            },
        },
        {
            'action_type': 'denied_stock_right_usage',
            'datetime': '2023-01-08T14:00:00Z',
            'description': 'Change 3 number of stock right of foo (bar) to foo (bar)',
            'details': {
                'action_type': 'denied_stock_right_usage',
                'original_security': {
                    'id': 'an_id_is_here',
                    'name': 'foo',
                    'security_type': 'stock',
                    'symbol': 'bar',
                },
                'stock_right_security': {
                    'id': '6985',
                    'name': 'sec1',
                    'security_type': 'stock',
                    'symbol': 'das',
                },
                'used_volume': 3,
            },
            'id': 'bbab364a-cec1-48b3-93bb-af7fc276a9f1',
            'portfolio': {
                'name': 'porfto1',
                'uuid': 'f9a81ad9-3a66-4a30-879d-d2aaa58bd401',
            },
        },
        {
            'action_type': 'stock_right_dismissal',
            'datetime': '2023-01-09T14:00:00Z',
            'description': 'Earned 200 Rials as receivables and lost 2 number of sec1 (das) for dismissal of stock right securities',
            'details': {
                'action_type': 'stock_right_dismissal',
                'dismissed_volume': 2,
                'stock_right_security': {
                    'id': '6985',
                    'name': 'sec1',
                    'security_type': 'stock',
                    'symbol': 'das',
                },
                'total_receivable_amount': 200,
            },
            'id': '892dccda-18a5-4e8e-8b16-a3d64a9bf3db',
            'portfolio': {
                'name': 'porfto1',
                'uuid': 'f9a81ad9-3a66-4a30-879d-d2aaa58bd401',
            },
        },
        {
            'action_type': 'security_deposit',
            'datetime': '2023-01-10T14:00:00Z',
            'description': 'Transferred 100 numbers of foo (bar) for a total value of 10,000 into portfolio',
            'details': {
                'deposit_price': 100,
                'deposit_volume': 100,
                'issuance_nav_per_unit': 100,
                'security': {
                    'id': 'an_id_is_here',
                    'name': 'foo',
                    'security_type': 'stock',
                    'symbol': 'bar',
                },
                'total_paid_amount': 5000,
            },
            'id': '872dccda-18a5-4e8e-8416-a3d64a9bf3db',
            'portfolio': {
                'name': 'porfto1',
                'uuid': 'f9a81ad9-3a66-4a30-879d-d2aaa58bd401',
            },
        },
        {
            'action_type': 'security_withdrawal',
            'datetime': '2023-01-11T14:00:00Z',
            'description': 'Transferred 50 numbers of foo (bar) for a total value of 5,000 out of portfolio',
            'details': {
                'redemption_nav_per_unit': 100.0,
                'security': {
                    'id': 'an_id_is_here',
                    'name': 'foo',
                    'security_type': 'stock',
                    'symbol': 'bar',
                },
                'withdrawal_price': 100,
                'withdrawal_volume': 50,
            },
            'id': '192dccda-18d5-4e8e-8616-a3d64a9bf3db',
            'portfolio': {
                'name': 'porfto1',
                'uuid': 'f9a81ad9-3a66-4a30-879d-d2aaa58bd401',
            },
        },
        {
            'action_type': 'investment_yield',
            'datetime': '2023-01-19T12:00:00Z',
            'description': 'Earned 81,000,000 Rials as yield of fund_sec (fund1) security .',
            'details': {
                'security': {
                    'id': '394',
                    'name': 'fund_sec',
                    'security_type': 'fund',
                    'symbol': 'fund1',
                },
                'total_value': 81000000,
            },
            'id': '5b2ce62c-8431-4f28-be44-a8174fbf6d18',
            'portfolio': {
                'name': 'porfto1',
                'uuid': 'f9a81ad9-3a66-4a30-879d-d2aaa58bd401',
            },
        },
        {
            'action_type': 'option_settlement',
            'datetime': '2023-10-10T13:00:00Z',
            'description': 'Balance change of  -200,000,000 Rials, -330 change in number of pullout-stock (ضunluck) option contracts and 200,000 change in number of foo (bar)',
            'details': {
                'cash_settlement_volume': 100,
                'contract_size': 1000,
                'dismissed_volume': 30,
                'option_type': 'call',
                'physical_settlement_volume': 200,
                'position': 'long',
                'security': {
                    'id': '9029',
                    'name': 'pullout-stock',
                    'security_type': 'option',
                    'symbol': 'ضunluck',
                },
                'strike_price': 1100,
                'underlying_asset': {
                    'id': 'an_id_is_here',
                    'name': 'foo',
                    'security_type': 'stock',
                    'symbol': 'bar',
                },
                'underlying_asset_price': 1300,
            },
            'id': '5b2ce62c-8431-4f28-be44-a8174fbf9d18',
            'portfolio': {
                'name': 'porfto2',
                'uuid': 'f9a81ad9-3a66-4a30-879d-d2aaa58bd402',
            },
        },
        {
            'action_type': 'income',
            'datetime': '2023-10-11T12:40:00Z',
            'description': 'Earned 1,000 Rials as income.',
            'details': {'amount': 1000, 'portfolio_manager_description': None},
            'id': '9da86c92-0571-42ea-98a5-9d1d337519c2',
            'portfolio': {
                'name': 'porfto1',
                'uuid': 'f9a81ad9-3a66-4a30-879d-d2aaa58bd401',
            },
        },
        {
            'action_type': 'receivable_transfer',
            'datetime': '2023-11-06T13:00:00Z',
            'description': 'Added receivable with total value of 2,000 Rials and total volume of 10 for the foo (bar) security',
            'details': {
                'action_type': 'receivable_transfer',
                'payday': None,
                'security': {
                    'id': 'an_id_is_here',
                    'name': 'foo',
                    'security_type': 'stock',
                    'symbol': 'bar',
                },
                'total_receivable_amount': 2000,
                'total_receivable_volume': 10,
            },
            'id': '892dccda-12a5-4e8e-8b16-a7d64a9bf3de',
            'portfolio': {
                'name': 'porfto1',
                'uuid': 'f9a81ad9-3a66-4a30-879d-d2aaa58bd401',
            },
        },
        {
            'action_type': 'underwrite_conversion',
            'datetime': '2023-11-10T12:35:00Z',
            'description': 'Earned 100 number of foo (bar) security for underwrite of underwrites-foo (underwrites-bar).',
            'details': {
                'underlying_asset': {
                    'id': 'an_id_is_here',
                    'name': 'foo',
                    'security_type': 'stock',
                    'symbol': 'bar',
                },
                'underwrite_security': {
                    'id': 'underwrite_enigma_id',
                    'name': 'underwrites-foo',
                    'security_type': 'stock',
                    'symbol': 'underwrites-bar',
                },
                'volume': 100,
            },
            'id': 'b470e517-717f-4bea-92a5-0176778df815',
            'portfolio': {
                'name': 'porfto1',
                'uuid': 'f9a81ad9-3a66-4a30-879d-d2aaa58bd401',
            },
        },
    ],
    'total_pages': 1,
}

snapshots[
    'TestAllPortfolioManagerActionsAPI.test_someTradeExistsWithOtherActions_tryToAggregateThemForPortfolioManager_allReturnedCorrectly 1'
] = {
    'count': 23,
    'next': None,
    'previous': None,
    'results': [
        {
            'action_type': 'buy',
            'datetime': '2025-01-10T12:00:00Z',
            'description': 'Buy 300 number of security No.0 (sec-0) security for a price of 100 Rials per share for a total of 30,000 Rials.',
            'details': {
                'inoperative_price': 100,
                'security': {
                    'id': 'I_have_0_dogs',
                    'name': 'security No.0',
                    'security_type': 'stock',
                    'symbol': 'sec-0',
                },
                'total_value': 30000,
                'volume': 300,
            },
            'portfolio': {
                'name': 'porfto1',
                'uuid': 'f9a81ad9-3a66-4a30-879d-d2aaa58bd401',
            },
        },
        {
            'action_type': 'buy',
            'datetime': '2025-01-10T12:00:00Z',
            'description': 'Buy 300 number of security No.0 (sec-0) security for a price of 100 Rials per share for a total of 30,000 Rials.',
            'details': {
                'inoperative_price': 100,
                'security': {
                    'id': 'I_have_0_dogs',
                    'name': 'security No.0',
                    'security_type': 'stock',
                    'symbol': 'sec-0',
                },
                'total_value': 30000,
                'volume': 300,
            },
            'portfolio': {
                'name': 'porfto0',
                'uuid': 'f9a81ad9-3a66-4a30-879d-d2aaa58bd400',
            },
        },
        {
            'action_type': 'underwrite_conversion',
            'datetime': '2023-11-10T12:35:00Z',
            'description': 'Earned 100 number of foo (bar) security for underwrite of underwrites-foo (underwrites-bar).',
            'details': {
                'underlying_asset': {
                    'id': 'an_id_is_here',
                    'name': 'foo',
                    'security_type': 'stock',
                    'symbol': 'bar',
                },
                'underwrite_security': {
                    'id': 'underwrite_enigma_id',
                    'name': 'underwrites-foo',
                    'security_type': 'stock',
                    'symbol': 'underwrites-bar',
                },
                'volume': 100,
            },
            'portfolio': {
                'name': 'porfto1',
                'uuid': 'f9a81ad9-3a66-4a30-879d-d2aaa58bd401',
            },
        },
        {
            'action_type': 'receivable_transfer',
            'datetime': '2023-11-06T13:00:00Z',
            'description': 'Added receivable with total value of 2,000 Rials and total volume of 10 for the foo (bar) security',
            'details': {
                'action_type': 'receivable_transfer',
                'payday': None,
                'security': {
                    'id': 'an_id_is_here',
                    'name': 'foo',
                    'security_type': 'stock',
                    'symbol': 'bar',
                },
                'total_receivable_amount': 2000,
                'total_receivable_volume': 10,
            },
            'portfolio': {
                'name': 'porfto1',
                'uuid': 'f9a81ad9-3a66-4a30-879d-d2aaa58bd401',
            },
        },
        {
            'action_type': 'income',
            'datetime': '2023-10-11T12:40:00Z',
            'description': 'Earned 1,000 Rials as income.',
            'details': {'amount': 1000, 'portfolio_manager_description': None},
            'portfolio': {
                'name': 'porfto1',
                'uuid': 'f9a81ad9-3a66-4a30-879d-d2aaa58bd401',
            },
        },
        {
            'action_type': 'option_settlement',
            'datetime': '2023-10-10T13:00:00Z',
            'description': 'Balance change of  -200,000,000 Rials, -330 change in number of pullout-stock (ضunluck) option contracts and 200,000 change in number of foo (bar)',
            'details': {
                'cash_settlement_volume': 100,
                'contract_size': 1000,
                'dismissed_volume': 30,
                'option_type': 'call',
                'physical_settlement_volume': 200,
                'position': 'long',
                'security': {
                    'id': '9029',
                    'name': 'pullout-stock',
                    'security_type': 'option',
                    'symbol': 'ضunluck',
                },
                'strike_price': 1100,
                'underlying_asset': {
                    'id': 'an_id_is_here',
                    'name': 'foo',
                    'security_type': 'stock',
                    'symbol': 'bar',
                },
                'underlying_asset_price': 1300,
            },
            'portfolio': {
                'name': 'porfto2',
                'uuid': 'f9a81ad9-3a66-4a30-879d-d2aaa58bd402',
            },
        },
        {
            'action_type': 'investment_yield',
            'datetime': '2023-01-19T12:00:00Z',
            'description': 'Earned 81,000,000 Rials as yield of fund_sec (fund1) security .',
            'details': {
                'security': {
                    'id': '394',
                    'name': 'fund_sec',
                    'security_type': 'fund',
                    'symbol': 'fund1',
                },
                'total_value': 81000000,
            },
            'portfolio': {
                'name': 'porfto1',
                'uuid': 'f9a81ad9-3a66-4a30-879d-d2aaa58bd401',
            },
        },
        {
            'action_type': 'security_withdrawal',
            'datetime': '2023-01-11T14:00:00Z',
            'description': 'Transferred 50 numbers of foo (bar) for a total value of 5,000 out of portfolio',
            'details': {
                'redemption_nav_per_unit': 100.0,
                'security': {
                    'id': 'an_id_is_here',
                    'name': 'foo',
                    'security_type': 'stock',
                    'symbol': 'bar',
                },
                'withdrawal_price': 100,
                'withdrawal_volume': 50,
            },
            'portfolio': {
                'name': 'porfto1',
                'uuid': 'f9a81ad9-3a66-4a30-879d-d2aaa58bd401',
            },
        },
        {
            'action_type': 'security_deposit',
            'datetime': '2023-01-10T14:00:00Z',
            'description': 'Transferred 100 numbers of foo (bar) for a total value of 10,000 into portfolio',
            'details': {
                'deposit_price': 100,
                'deposit_volume': 100,
                'issuance_nav_per_unit': 100,
                'security': {
                    'id': 'an_id_is_here',
                    'name': 'foo',
                    'security_type': 'stock',
                    'symbol': 'bar',
                },
                'total_paid_amount': 5000,
            },
            'portfolio': {
                'name': 'porfto1',
                'uuid': 'f9a81ad9-3a66-4a30-879d-d2aaa58bd401',
            },
        },
        {
            'action_type': 'stock_right_dismissal',
            'datetime': '2023-01-09T14:00:00Z',
            'description': 'Earned 200 Rials as receivables and lost 2 number of sec1 (das) for dismissal of stock right securities',
            'details': {
                'action_type': 'stock_right_dismissal',
                'dismissed_volume': 2,
                'stock_right_security': {
                    'id': '6985',
                    'name': 'sec1',
                    'security_type': 'stock',
                    'symbol': 'das',
                },
                'total_receivable_amount': 200,
            },
            'portfolio': {
                'name': 'porfto1',
                'uuid': 'f9a81ad9-3a66-4a30-879d-d2aaa58bd401',
            },
        },
        {
            'action_type': 'denied_stock_right_usage',
            'datetime': '2023-01-08T14:00:00Z',
            'description': 'Change 3 number of stock right of foo (bar) to foo (bar)',
            'details': {
                'action_type': 'denied_stock_right_usage',
                'original_security': {
                    'id': 'an_id_is_here',
                    'name': 'foo',
                    'security_type': 'stock',
                    'symbol': 'bar',
                },
                'stock_right_security': {
                    'id': '6985',
                    'name': 'sec1',
                    'security_type': 'stock',
                    'symbol': 'das',
                },
                'used_volume': 3,
            },
            'portfolio': {
                'name': 'porfto1',
                'uuid': 'f9a81ad9-3a66-4a30-879d-d2aaa58bd401',
            },
        },
        {
            'action_type': 'stock_right_usage',
            'datetime': '2023-01-08T14:00:00Z',
            'description': 'Change 3 number of stock right of foo (bar) to foo (bar) for a total value of 3,000 Rials by using the stock securities of security foo (bar)',
            'details': {
                'action_type': 'stock_right_usage',
                'original_security': {
                    'id': 'an_id_is_here',
                    'name': 'foo',
                    'security_type': 'stock',
                    'symbol': 'bar',
                },
                'stock_right_security': {
                    'id': '6985',
                    'name': 'sec1',
                    'security_type': 'stock',
                    'symbol': 'das',
                },
                'used_volume': 3,
            },
            'portfolio': {
                'name': 'porfto1',
                'uuid': 'f9a81ad9-3a66-4a30-879d-d2aaa58bd401',
            },
        },
        {
            'action_type': 'checkout_and_withdrawal',
            'datetime': '2023-01-07T14:00:00Z',
            'description': 'Withdraw 200 Rials for withdrawal of receivables of sec1 (das) security',
            'details': {
                'action_type': 'checkout_and_withdrawal',
                'amount': 200,
                'redemption_nav_per_unit': 100.0,
                'security': {
                    'id': '6985',
                    'name': 'sec1',
                    'security_type': 'stock',
                    'symbol': 'das',
                },
            },
            'portfolio': {
                'name': 'porfto4',
                'uuid': 'f9a81ad9-3a66-4a30-879d-d2aaa58bd404',
            },
        },
        {
            'action_type': 'checkout_and_deposit',
            'datetime': '2023-01-07T13:00:00Z',
            'description': 'Add 600 Rials to balance for receiving the receivable of foo (bar) security',
            'details': {
                'action_type': 'checkout_and_deposit',
                'amount': 600,
                'security': {
                    'id': 'an_id_is_here',
                    'name': 'foo',
                    'security_type': 'stock',
                    'symbol': 'bar',
                },
            },
            'portfolio': {
                'name': 'porfto2',
                'uuid': 'f9a81ad9-3a66-4a30-879d-d2aaa58bd402',
            },
        },
        {
            'action_type': 'dps',
            'datetime': '2023-01-06T13:00:00Z',
            'description': 'Earned 600 Rials from dividend profit of foo (bar) security for holding 30 of shares for a profit of 20 Rials per share.',
            'details': {
                'action_type': 'dps',
                'dividend_per_share': 20.0,
                'payday': None,
                'security': {
                    'id': 'an_id_is_here',
                    'name': 'foo',
                    'security_type': 'stock',
                    'symbol': 'bar',
                },
                'share_count': 30,
            },
            'portfolio': {
                'name': 'porfto1',
                'uuid': 'f9a81ad9-3a66-4a30-879d-d2aaa58bd401',
            },
        },
        {
            'action_type': 'capital_raise_registration',
            'datetime': '2023-01-06T12:00:00Z',
            'description': 'Total volume of 5 made tradable by registration of capital raise of security foo (bar)',
            'details': {
                'action_type': 'capital_raise_registration',
                'registered_bonus_shares_count': 5,
                'security': {
                    'id': 'an_id_is_here',
                    'name': 'foo',
                    'security_type': 'stock',
                    'symbol': 'bar',
                },
            },
            'portfolio': {
                'name': 'porfto1',
                'uuid': 'f9a81ad9-3a66-4a30-879d-d2aaa58bd401',
            },
        },
        {
            'action_type': 'financial_cost',
            'datetime': '2023-01-05T13:00:00Z',
            'description': 'Withdraw 50 Rials from portfolio as financial cost.',
            'details': {'amount': 50.0},
            'portfolio': {
                'name': 'porfto3',
                'uuid': 'f9a81ad9-3a66-4a30-879d-d2aaa58bd403',
            },
        },
        {
            'action_type': 'pm_commission',
            'datetime': '2023-01-05T12:00:00Z',
            'description': 'Withdraw 150 Rials from portfolio as portfolio manager commission.',
            'details': {'amount': 150.0, 'portfolio_manager_description': None},
            'portfolio': {
                'name': 'porfto2',
                'uuid': 'f9a81ad9-3a66-4a30-879d-d2aaa58bd402',
            },
        },
        {
            'action_type': 'capital_raise',
            'datetime': '2023-01-05T12:00:00Z',
            'description': 'Earned 5 number of sec1 (das) as stock right security and 5 number of foo (bar) as bonus shares',
            'details': {
                'accumulated_profit_amount': 0.0,
                'action_type': 'capital_raise',
                'capital_before_raise': 100000.0,
                'market_cap_before_raise': 100000.0,
                'outsiders_equity_amount': 50000.0,
                'owned_shares_count_before_raise': 20,
                'retained_earnings_amount': 0.0,
                'revaluation_amount': 0.0,
                'security': {
                    'id': 'an_id_is_here',
                    'name': 'foo',
                    'security_type': 'stock',
                    'symbol': 'bar',
                },
                'share_premium_amount': 50000.0,
                'stock_right_security': {
                    'id': '6985',
                    'name': 'sec1',
                    'security_type': 'stock',
                    'symbol': 'das',
                },
            },
            'portfolio': {
                'name': 'porfto1',
                'uuid': 'f9a81ad9-3a66-4a30-879d-d2aaa58bd401',
            },
        },
        {
            'action_type': 'sale',
            'datetime': '2023-01-04T12:00:00Z',
            'description': 'Sold 10 number of foo (bar) security for a price of 90 Rials per share for a total of 900 Rials.',
            'details': {
                'inoperative_price': 90,
                'security': {
                    'id': 'an_id_is_here',
                    'name': 'foo',
                    'security_type': 'stock',
                    'symbol': 'bar',
                },
                'total_value': 900,
                'volume': 10,
            },
            'portfolio': {
                'name': 'porfto2',
                'uuid': 'f9a81ad9-3a66-4a30-879d-d2aaa58bd402',
            },
        },
        {
            'action_type': 'buy',
            'datetime': '2023-01-03T12:00:00Z',
            'description': 'Buy 20 number of foo (bar) security for a price of 100 Rials per share for a total of 2,000 Rials.',
            'details': {
                'inoperative_price': 100,
                'security': {
                    'id': 'an_id_is_here',
                    'name': 'foo',
                    'security_type': 'stock',
                    'symbol': 'bar',
                },
                'total_value': 2000,
                'volume': 20,
            },
            'portfolio': {
                'name': 'porfto1',
                'uuid': 'f9a81ad9-3a66-4a30-879d-d2aaa58bd401',
            },
        },
        {
            'action_type': 'withdrawal',
            'datetime': '2023-01-02T12:00:00Z',
            'description': 'Withdraw 1,100 Rials.',
            'details': {'redeemed_units': 10.0, 'redemption_nav_per_unit': 110.0},
            'portfolio': {
                'name': 'porfto0',
                'uuid': 'f9a81ad9-3a66-4a30-879d-d2aaa58bd400',
            },
        },
        {
            'action_type': 'deposit',
            'datetime': '2023-01-01T12:00:00Z',
            'description': 'Deposited 10,000 Rials.',
            'details': {'issuance_nav_per_unit': 100.0, 'issued_units': 100.0},
            'portfolio': {
                'name': 'porfto0',
                'uuid': 'f9a81ad9-3a66-4a30-879d-d2aaa58bd400',
            },
        },
    ],
    'total_pages': 1,
}

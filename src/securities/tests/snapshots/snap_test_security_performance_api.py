# -*- coding: utf-8 -*-
# snapshottest: v1 - https://goo.gl/zC4yUc
from __future__ import unicode_literals

from snapshottest import Snapshot


snapshots = Snapshot()

snapshots[
    'TestSecurityPerformanceAPI.test_portfolioWithBuySaleCapitalRaiseActionsOfMultipleSecurities_RetrievePortfolioPerformance_allOK 1'
] = b'{"id":"I_have_0_dogs","name":"security No.0","symbol":"sec-0","last_price":null,"close_price":null,"total_volume":4000,"performance":{"cost":6000000.0,"sold_volume":2000,"value":8000000,"value_minus_commission":7929600.0,"cost_per_share":1500.0,"today_profit":3964.7999999999997,"break_even_price":1513.317191283293,"held_security_profit":1929600.0,"profit_from_held_securities_percentage":32.16,"sold_value_minus_commission":1784160.0,"profit_from_sold_securities":-1215840.0},"total_tradable_volume":2000,"total_non_tradable_volume":2000,"industry_code":null}'

snapshots[
    'TestSecurityPerformanceAPI.test_portfolioWithBuySaleCapitalRaiseActionsOfMultipleSecurities_listPortfolioPerformance_allOK 1'
] = b'[{"id":"I_have_0_dogs","name":"security No.0","symbol":"sec-0","last_price":null,"close_price":null,"total_volume":4000,"performance":{"cost":6000000.0,"sold_volume":2000,"value":8000000,"value_minus_commission":7929600.0,"cost_per_share":1500.0,"today_profit":3964.7999999999997,"break_even_price":1513.317191283293,"held_security_profit":1929600.0,"profit_from_held_securities_percentage":32.16,"sold_value_minus_commission":1784160.0,"profit_from_sold_securities":-1215840.0},"total_tradable_volume":2000,"total_non_tradable_volume":2000,"industry_code":null},{"id":"I_have_1_dogs","name":"security No.1","symbol":"sec-1","last_price":null,"close_price":null,"total_volume":4000,"performance":{"cost":4000000.0,"sold_volume":0,"value":8000000,"value_minus_commission":7929600.0,"cost_per_share":1000.0,"today_profit":3964.7999999999997,"break_even_price":1008.8781275221953,"held_security_profit":3929600.0,"profit_from_held_securities_percentage":98.24000000000001,"sold_value_minus_commission":0.0,"profit_from_sold_securities":0.0},"total_tradable_volume":2000,"total_non_tradable_volume":2000,"industry_code":null},{"id":"I_have_2_dogs","name":"security No.2","symbol":"sec-2","last_price":null,"close_price":null,"total_volume":2000,"performance":{"cost":4000000.0,"sold_volume":0,"value":4000000,"value_minus_commission":3964800.0,"cost_per_share":2000.0,"today_profit":1982.3999999999999,"break_even_price":2017.7562550443906,"held_security_profit":-35200.0,"profit_from_held_securities_percentage":-0.88,"sold_value_minus_commission":0.0,"profit_from_sold_securities":0.0},"total_tradable_volume":2000,"total_non_tradable_volume":0,"industry_code":null}]'

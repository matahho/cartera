# -*- coding: utf-8 -*-
# snapshottest: v1 - https://goo.gl/zC4yUc
from __future__ import unicode_literals

from snapshottest import Snapshot


snapshots = Snapshot()

snapshots[
    'TestPortfolioStatisticsAPI.test_portfolioHasASecurityWithNullIndustry_getStatisticsCalled_noErrorReturned 1'
] = b'{"units":0.0,"nav_per_unit":1000.0,"aum":300000.0,"aum_minus_commission":297360.0,"industry_distribution":[{"industry_code":"1","value":1000000,"industry_name":"\xd8\xb2\xd8\xb1\xd8\xa7\xd8\xb9\xd8\xaa \xd9\x88 \xd8\xae\xd8\xaf\xd9\x85\xd8\xa7\xd8\xaa \xd9\x88\xd8\xa7\xd8\xa8\xd8\xb3\xd8\xaa\xd9\x87"},{"industry_code":"14","value":1000000,"industry_name":"\xd8\xa7\xd8\xb3\xd8\xaa\xd8\xae\xd8\xb1\xd8\xa7\xd8\xac \xd8\xb3\xd8\xa7\xdb\x8c\xd8\xb1 \xd9\x85\xd8\xb9\xd8\xa7\xd8\xaf\xd9\x86"},{"industry_code":null,"value":1000000,"industry_name":"\xd8\xb3\xd8\xa7\xdb\x8c\xd8\xb1"}],"security_distribution":[{"total_value":1000000,"name":"sec1","symbol":"das","id":"6985"},{"total_value":1000000,"name":"sec2","symbol":"dast","id":"6986"},{"total_value":1000000,"name":"sec22","symbol":"dast","id":"61986"}],"balance":-100000.0,"daily_twrr":-0.004439063761097706,"monthly_twrr":-0.004439063761097706,"annual_twrr":-0.004439063761097706,"monthly_mwrr":-0.00443906376109766,"annual_mwrr":-0.00443906376109766,"daily_mwrr":-0.00443906376109766,"mwrr":-0.00443906376109766,"twrr":-0.004439063761097706,"total_nav":200000.0,"total_nav_minus_commission":197360.0,"value_of_securities":300000.0,"value_of_securities_minus_commission":297360.0,"gain":-880.0,"daily_gain":-880.0,"monthly_gain":-880.0,"annual_gain":-880.0,"value_of_receivables":0.0}'

snapshots[
    'TestPortfolioStatisticsAPI.test_portfolioWithDataExists_statisticsAPICalledWithTargetDate_correctDataReturned 1'
] = b'{"units":2.0,"nav_per_unit":1000.0,"aum":2000.0,"aum_minus_commission":2000.0,"industry_distribution":[],"security_distribution":[],"balance":2000.0,"daily_twrr":null,"monthly_twrr":null,"annual_twrr":null,"monthly_mwrr":null,"annual_mwrr":null,"daily_mwrr":null,"mwrr":null,"twrr":null,"total_nav":2000.0,"total_nav_minus_commission":2000.0,"value_of_securities":0,"value_of_securities_minus_commission":0,"gain":0.0,"daily_gain":null,"monthly_gain":null,"annual_gain":null,"value_of_receivables":0.0}'

snapshots[
    'TestPortfolioStatisticsAPI.test_portfolioWithPrefrenseces_statisticsAPICalled_commissionAppliedOnlyOnStocksNotDerivatives 1'
] = b'{"units":0.0,"nav_per_unit":1000.0,"aum":300000.0,"aum_minus_commission":299000.0,"industry_distribution":[{"industry_code":"1","value":1200000,"industry_name":"\xd8\xb2\xd8\xb1\xd8\xa7\xd8\xb9\xd8\xaa \xd9\x88 \xd8\xae\xd8\xaf\xd9\x85\xd8\xa7\xd8\xaa \xd9\x88\xd8\xa7\xd8\xa8\xd8\xb3\xd8\xaa\xd9\x87"}],"security_distribution":[{"total_value":1000000,"name":"foo","symbol":"bar","id":"an_id_is_here"},{"total_value":200000,"name":"pullout-stock","symbol":"\xd8\xb6unluck","id":"9029"}],"balance":-300000.0,"daily_twrr":0.0,"monthly_twrr":0.0,"annual_twrr":0.0,"monthly_mwrr":-0.0,"annual_mwrr":-0.0,"daily_mwrr":-0.0,"mwrr":-0.0,"twrr":0.0,"total_nav":0.0,"total_nav_minus_commission":-1000.0,"value_of_securities":300000,"value_of_securities_minus_commission":299000,"gain":0.0,"daily_gain":0.0,"monthly_gain":0.0,"annual_gain":0.0,"value_of_receivables":0.0}'

snapshots[
    'TestPortfolioStatisticsAPI.test_portfolioWithSomeStatisticRecords_listAPICalled_listOfStatisticsReturned 1'
] = b'{"units":0.0,"nav_per_unit":1000.0,"aum":200000.0,"aum_minus_commission":198240,"industry_distribution":[{"industry_code":"1","value":1000000,"industry_name":"\xd8\xb2\xd8\xb1\xd8\xa7\xd8\xb9\xd8\xaa \xd9\x88 \xd8\xae\xd8\xaf\xd9\x85\xd8\xa7\xd8\xaa \xd9\x88\xd8\xa7\xd8\xa8\xd8\xb3\xd8\xaa\xd9\x87"},{"industry_code":"14","value":1000000,"industry_name":"\xd8\xa7\xd8\xb3\xd8\xaa\xd8\xae\xd8\xb1\xd8\xa7\xd8\xac \xd8\xb3\xd8\xa7\xdb\x8c\xd8\xb1 \xd9\x85\xd8\xb9\xd8\xa7\xd8\xaf\xd9\x86"}],"security_distribution":[{"total_value":1000000,"name":"sec1","symbol":"das","id":"6985"},{"total_value":1000000,"name":"sec2","symbol":"dast","id":"6986"}],"balance":0,"daily_twrr":0.0,"monthly_twrr":0.0,"annual_twrr":0.0,"monthly_mwrr":0.0,"annual_mwrr":0.0,"daily_mwrr":0.0,"mwrr":0.0,"twrr":0.0,"total_nav":200000.0,"total_nav_minus_commission":198240,"value_of_securities":200000,"value_of_securities_minus_commission":198240,"gain":0.0,"daily_gain":0.0,"monthly_gain":0.0,"annual_gain":0.0,"value_of_receivables":0.0}'

snapshots[
    'TestPortfolioStatisticsAPI.test_portfolioWithStocksAndDerivatives_statisticsAPICalled_commissionApplyOnlyOnStocksNotDerivatives 1'
] = b'{"units":10000.0,"nav_per_unit":10000.0,"aum":100000000.0,"aum_minus_commission":99999120.0,"industry_distribution":[{"industry_code":"1","value":1200000,"industry_name":"\xd8\xb2\xd8\xb1\xd8\xa7\xd8\xb9\xd8\xaa \xd9\x88 \xd8\xae\xd8\xaf\xd9\x85\xd8\xa7\xd8\xaa \xd9\x88\xd8\xa7\xd8\xa8\xd8\xb3\xd8\xaa\xd9\x87"}],"security_distribution":[{"total_value":1000000,"name":"foo","symbol":"bar","id":"an_id_is_here"},{"total_value":200000,"name":"pullout-stock","symbol":"\xd8\xb6unluck","id":"9029"}],"balance":99700000.0,"daily_twrr":0.0,"monthly_twrr":0.0,"annual_twrr":0.0,"monthly_mwrr":0.0,"annual_mwrr":0.0,"daily_mwrr":0.0,"mwrr":0.0,"twrr":0.0,"total_nav":100000000.0,"total_nav_minus_commission":99999120.0,"value_of_securities":300000,"value_of_securities_minus_commission":299120,"gain":0.0,"daily_gain":0.0,"monthly_gain":0.0,"annual_gain":0.0,"value_of_receivables":0.0}'

snapshots[
    'TestPortfolioStatisticsAPI.test_portfolioWithZeroShareCountOfASecurityExists_statisticsAPICalled_securityWithoutRemainderIsNotIncluded 1'
] = b'{"units":0.0,"nav_per_unit":1000.0,"aum":200000.0,"aum_minus_commission":198240,"industry_distribution":[{"industry_code":"1","value":1000000,"industry_name":"\xd8\xb2\xd8\xb1\xd8\xa7\xd8\xb9\xd8\xaa \xd9\x88 \xd8\xae\xd8\xaf\xd9\x85\xd8\xa7\xd8\xaa \xd9\x88\xd8\xa7\xd8\xa8\xd8\xb3\xd8\xaa\xd9\x87"},{"industry_code":"14","value":1000000,"industry_name":"\xd8\xa7\xd8\xb3\xd8\xaa\xd8\xae\xd8\xb1\xd8\xa7\xd8\xac \xd8\xb3\xd8\xa7\xdb\x8c\xd8\xb1 \xd9\x85\xd8\xb9\xd8\xa7\xd8\xaf\xd9\x86"}],"security_distribution":[{"total_value":1000000,"name":"sec1","symbol":"das","id":"6985"},{"total_value":1000000,"name":"sec2","symbol":"dast","id":"6986"}],"balance":0,"daily_twrr":0.0,"monthly_twrr":0.0,"annual_twrr":0.0,"monthly_mwrr":0.0,"annual_mwrr":0.0,"daily_mwrr":0.0,"mwrr":-2253.7272727272725,"twrr":-2253.7272727272725,"total_nav":200000.0,"total_nav_minus_commission":198240,"value_of_securities":200000,"value_of_securities_minus_commission":198240,"gain":198328.0,"daily_gain":0.0,"monthly_gain":0.0,"annual_gain":0.0,"value_of_receivables":0.0}'

snapshots[
    'TestPortfolioStatisticsAPI.test_securityDepositExists_statisticsAPICalled_correctDataReturned 1'
] = b'{"units":100.0,"nav_per_unit":100.0,"aum":10000.0,"aum_minus_commission":9912,"industry_distribution":[{"industry_code":"1","value":100000,"industry_name":"\xd8\xb2\xd8\xb1\xd8\xa7\xd8\xb9\xd8\xaa \xd9\x88 \xd8\xae\xd8\xaf\xd9\x85\xd8\xa7\xd8\xaa \xd9\x88\xd8\xa7\xd8\xa8\xd8\xb3\xd8\xaa\xd9\x87"}],"security_distribution":[{"total_value":100000,"name":"foo","symbol":"bar","id":"an_id_is_here"}],"balance":0,"daily_twrr":0.0,"monthly_twrr":0.0,"annual_twrr":0.0,"monthly_mwrr":0.0,"annual_mwrr":0.0,"daily_mwrr":0.0,"mwrr":0.0,"twrr":0.0,"total_nav":10000.0,"total_nav_minus_commission":9912,"value_of_securities":10000,"value_of_securities_minus_commission":9912,"gain":0.0,"daily_gain":0.0,"monthly_gain":0.0,"annual_gain":0.0,"value_of_receivables":0.0}'

snapshots[
    'TestPortfolioStatisticsAPI.test_securityHasNoPrice_statisticsAPICalled_nominalPriceUsedForCalculations 1'
] = b'{"units":0.0,"nav_per_unit":1000.0,"aum":100000.0,"aum_minus_commission":99120.0,"industry_distribution":[{"industry_code":"1","value":100000,"industry_name":"\xd8\xb2\xd8\xb1\xd8\xa7\xd8\xb9\xd8\xaa \xd9\x88 \xd8\xae\xd8\xaf\xd9\x85\xd8\xa7\xd8\xaa \xd9\x88\xd8\xa7\xd8\xa8\xd8\xb3\xd8\xaa\xd9\x87"}],"security_distribution":[{"total_value":100000,"name":"foo","symbol":"bar","id":"an_id_is_here"}],"balance":-10000.0,"daily_twrr":0.0,"monthly_twrr":0.0,"annual_twrr":0.0,"monthly_mwrr":0.0,"annual_mwrr":0.0,"daily_mwrr":0.0,"mwrr":0.0,"twrr":0.0,"total_nav":90000.0,"total_nav_minus_commission":89120.0,"value_of_securities":100000,"value_of_securities_minus_commission":99120,"gain":0.0,"daily_gain":0.0,"monthly_gain":0.0,"annual_gain":0.0,"value_of_receivables":0.0}'

snapshots[
    'TestPortfolioStatisticsAPI.test_userIsNotManagerOfPortfolio_listAPICalled_permissionErrorReturned 1'
] = b'{"detail":"You do not have permission to perform this action."}'

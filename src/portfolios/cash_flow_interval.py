from core.utils.time import get_timezone_adjusted_max_datetime_of_a_date


class DateTimeAccurateCashFlowInterval:
    def __init__(
        self,
        start_datetime,
        end_datetime,
        nav_calculator,
        net_cash_flow=0,
    ):
        self.start_datetime = start_datetime
        self.end_datetime = end_datetime
        self.net_cash_flow = net_cash_flow
        self.nav_calculator = nav_calculator

    def get_twrr_return_rate(self):
        start_of_interval_total_nav = (
            self.get_start_of_interval_total_nav_minus_commission()
        )
        end_of_interval_total_nav = (
            self.get_end_of_interval_total_nav_minus_commission()
        )
        return (
            (
                float(
                    (end_of_interval_total_nav - self.net_cash_flow)
                    / start_of_interval_total_nav
                )
                - 1
            )
            if start_of_interval_total_nav is not None
            and end_of_interval_total_nav is not None
            and start_of_interval_total_nav
            else None
        )

    def get_end_of_interval_total_nav_minus_commission(self):
        return self.nav_calculator.get_total_nav_minus_commission_for_a_datetime(
            self.end_datetime
        )

    def get_start_of_interval_total_nav_minus_commission(self):
        return self.nav_calculator.get_total_nav_minus_commission_for_a_datetime(
            self.start_datetime
        )


class DateAccurateCashFlowInterval:
    def __init__(
        self,
        start_date,
        end_date,
        nav_calculator,
        net_cash_flow=0,
    ):
        self.start_date = start_date
        self.end_date = end_date
        self.net_cash_flow = net_cash_flow
        self.nav_calculator = nav_calculator

    def get_twrr_return_rate(self):
        start_of_interval_total_nav = (
            self.get_start_of_interval_total_nav_minus_commission()
        )
        end_of_interval_total_nav = (
            self.get_end_of_interval_total_nav_minus_commission()
        )
        return (
            (
                float(
                    (end_of_interval_total_nav - self.net_cash_flow)
                    / start_of_interval_total_nav
                )
                - 1
            )
            if start_of_interval_total_nav is not None
            and end_of_interval_total_nav is not None
            and start_of_interval_total_nav
            else None
        )

    def get_end_of_interval_total_nav_minus_commission(self):
        return self.nav_calculator.get_total_nav_minus_commission_for_a_datetime(
            get_timezone_adjusted_max_datetime_of_a_date(self.end_date)
        )

    def get_start_of_interval_total_nav_minus_commission(self):
        return self.nav_calculator.get_total_nav_minus_commission_for_a_datetime(
            get_timezone_adjusted_max_datetime_of_a_date(self.start_date)
        )

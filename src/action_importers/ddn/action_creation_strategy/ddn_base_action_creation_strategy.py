class DDNBaseActionCreationStrategy:
    action_class = None

    def __init__(self, row):
        self.row = row

    def get_action_fields_kwargs(self) -> dict:
        raise NotImplementedError

from .conway import ConwayRule


class HighLifeRule(ConwayRule):
    """HighLife B36/S23, with an additional six-neighbour birth."""

    def __init__(self):
        super().__init__()
        self.birth_rules = {3, 6}

    @property
    def name(self):
        return "HighLife_B36_S23"

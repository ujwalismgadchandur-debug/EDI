from . import corporate, hospital, bank, college, smart_city

ALL = {m.SPEC["name"]: m.SPEC for m in (corporate, hospital, bank, college, smart_city)}

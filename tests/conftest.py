from hypothesis import settings

settings.register_profile("strict", derandomize=True, database=None, deadline=None, max_examples=300)
settings.load_profile("strict")

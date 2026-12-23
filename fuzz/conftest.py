"""Campaign settings are loaded before property modules."""
import os
from hypothesis import settings
from hypothesis.database import DirectoryBasedExampleDatabase

for name, examples, steps in (
    ("smoke", 40, 10), ("standard", 1000, 20),
    ("deep", 10000, 30), ("overnight", 100000, 75),
):
    settings.register_profile(
        name, max_examples=examples, stateful_step_count=steps, deadline=None,
        database=DirectoryBasedExampleDatabase(os.environ.get("SAFRS_FUZZ_DATABASE", "/coverage/hypothesis")),
        print_blob=True,
    )
settings.load_profile(os.environ.get("SAFRS_FUZZ_PROFILE", "smoke"))

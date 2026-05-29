from __future__ import annotations

import os

# Force offline + disable auth BEFORE any market_ai import — pydantic-settings
# reads env at module load.
os.environ["MARKET_OFFLINE"] = "true"
os.environ["DISABLE_AUTH"] = "true"

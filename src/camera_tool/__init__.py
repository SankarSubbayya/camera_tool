#  -------------------------------------------------------------------------------------------------
#   Copyright (c) 2016-2025.  SupportVectors AI Lab
#   This code is part of the training material and, therefore, part of the intellectual property.
#   It may not be reused or shared without the explicit, written permission of SupportVectors.
#
#   Use is limited to the duration and purpose of the training at SupportVectors.
#
#   Author: SupportVectors AI Training Team
#  -------------------------------------------------------------------------------------------------
from pathlib import Path

# Load environment variables
from dotenv import load_dotenv
load_dotenv()

# Lazy-load config to avoid failures in MCP server context
config = None

def get_config():
    """Lazily load configuration on first access."""
    global config
    if config is None:
        try:
            from svlearn.config.configuration import ConfigurationMixin
            config = ConfigurationMixin().load_config()
        except Exception:
            # Config not available (e.g., in MCP server), create minimal config
            config = type('Config', (), {})()
    return config

"""Tool implementation for get_volume_transfers."""

import json

from ..mcp_main import mcp
from ..services.storage import get_volume_transfers as _query


@mcp.tool()
async def get_volume_transfers() -> str:
    """List current-project Cinder volume transfer requests without authorization keys.
    """
    return json.dumps(_query(), indent=2)

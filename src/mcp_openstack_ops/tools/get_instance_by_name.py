"""Tool implementation for get_instance_by_name."""

import json
from datetime import datetime

from ..functions import get_instance_by_name as _get_instance_by_name
from ..mcp_main import (
    READ_ONLY_TOOL,
    logger,
    mcp,
)


@mcp.tool(annotations=READ_ONLY_TOOL)
async def get_instance_by_name(instance_name: str) -> str:
    """
    Get one instance of the current project by exact name or ID, as a
    single record (instance_details) without paging.

    If several instances share the name, only the first is returned.

    Use when exactly one known instance is needed. get_instance(names=...)
    does the same for several names with summary or detailed output; for
    other projects use get_instance_details with all_projects=true.
    An unknown name returns "Instance '<name>' not found".
    
    Args:
        instance_name: Name of the instance to retrieve
        
    Returns:
        Instance detailed information or error message if not found
    """
    try:
        logger.info(f"Getting instance by name: {instance_name}")
        
        instance = _get_instance_by_name(instance_name)
        
        if not instance:
            return f"Instance '{instance_name}' not found"
        
        result = {
            "timestamp": datetime.now().isoformat(),
            "instance_name": instance_name,
            "instance_details": instance
        }
        
        return json.dumps(result, indent=2, ensure_ascii=False)
        
    except Exception as e:
        error_msg = f"Error: Failed to get instance '{instance_name}' - {e!s}"
        logger.error(error_msg)
        return error_msg

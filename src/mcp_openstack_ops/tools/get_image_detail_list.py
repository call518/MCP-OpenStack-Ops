"""Tool implementation for get_image_detail_list."""

import json
from datetime import datetime

from ..connection import shared_items_scope
from ..functions import get_image_detail_list as _get_image_detail_list
from ..mcp_main import (
    READ_ONLY_TOOL,
    logger,
    mcp,
)
from ..paging import DEFAULT_PAGE_LIMIT, Page, paginate_key


@mcp.tool(annotations=READ_ONLY_TOOL)
async def get_image_detail_list(image_name: str = "", all_projects: bool = False, limit: int = DEFAULT_PAGE_LIMIT, marker: str = "",
                                include_total_count: bool = False) -> str:
    """
    Get detailed list of all images with comprehensive metadata.

    Functions:
    - List all images available in the project
    - Show image status, size, and format information
    - Display image properties and metadata
    - Provide ownership and visibility details

    Use when user requests image listing, image information, or image metadata details.

    Args:
        image_name: Optional image name or ID. When provided, return only the
            matching images (like 'openstack image show'); none is an error.
        all_projects: If True, include every image Glance shows the credential,
            including other projects' private images (like 'openstack image
            list' as an administrator); rows carry project_id and project_name.
            Requires ALLOW_CROSS_PROJECT_READ=true on the server. Public images
            are visible to everyone, so check scope.warning.
        limit: Most items to return (default 50, at most the server's LIST_MAX_LIMIT)
        marker: Pass next_marker from the previous page to read the next page
        include_total_count: Also return total_count, the number of all
            items; this lists the whole collection

    Returns:
        Comprehensive image list in JSON format with detailed metadata,
        properties, tags, visibility, protected, owner and status information.
    """
    page = Page(limit, marker, include_total_count)
    try:
        logger.info("Fetching detailed image list")
        # The default call keeps its original arguments.
        # A lookup by name searches every image; a listing reads one page.
        listing_page = None if image_name.strip() else page
        images = (_get_image_detail_list(all_projects=True, page=listing_page)
                  if all_projects else _get_image_detail_list(page=listing_page))
        image_name = image_name.strip()
        if image_name:
            images = [row for row in images
                      if image_name in (row['id'], row['name'])]
            if not images:
                return f"Error: Image '{image_name}' not found"

        response = {
            "timestamp": datetime.now().isoformat(),
            "images": images,
            "count": len(images),
            "operation": "list_images_detailed"
        }
        if all_projects:
            response["scope"] = shared_items_scope(images)

        paginate_key(response, 'images', page, drop=('count',))
        return json.dumps(response, indent=2, ensure_ascii=False)
        
    except Exception as e:
        error_msg = f"Error: Failed to fetch detailed image list - {e!s}"
        logger.error(error_msg)
        return error_msg

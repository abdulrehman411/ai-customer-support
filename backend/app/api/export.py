"""API endpoints for exporting replies."""
from fastapi import APIRouter, Query
from fastapi.responses import Response
from typing import Optional
import json

router = APIRouter(prefix="/export", tags=["export"])


@router.get("/")
async def export_reply(
    draft: str = Query(..., description="The reply draft to export"),
    format: str = Query(default="markdown", regex="^(markdown|html|json)$"),
    intent: Optional[str] = Query(None),
    priority: Optional[str] = Query(None),
    sentiment: Optional[str] = Query(None),
    confidence: Optional[float] = Query(None)
):
    """
    Export a reply in various formats.
    
    Args:
        draft: The reply draft text
        format: Export format (markdown, html, json)
        intent: Optional intent information
        priority: Optional priority information
        sentiment: Optional sentiment information
        confidence: Optional confidence score
    
    Returns:
        Exported content in requested format
    """
    if format == "markdown":
        content = draft
        media_type = "text/markdown"
        filename = "reply.md"
    
    elif format == "html":
        # Convert markdown-like text to HTML
        html_content = draft.replace("\n", "<br/>")
        html_content = f"""<!DOCTYPE html>
<html>
<head>
    <meta charset="UTF-8">
    <title>Customer Support Reply</title>
</head>
<body>
    <div style="font-family: Arial, sans-serif; line-height: 1.6; max-width: 800px; margin: 0 auto; padding: 20px;">
        {html_content}
    </div>
</body>
</html>"""
        content = html_content
        media_type = "text/html"
        filename = "reply.html"
    
    else:  # json
        json_data = {
            "draft": draft,
            "intent": intent,
            "priority": priority,
            "sentiment": sentiment,
            "confidence": confidence
        }
        content = json.dumps(json_data, indent=2)
        media_type = "application/json"
        filename = "reply.json"
    
    return Response(
        content=content,
        media_type=media_type,
        headers={
            "Content-Disposition": f'attachment; filename="{filename}"'
        }
    )


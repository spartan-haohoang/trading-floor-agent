"""MCP server for push notifications."""

import os
from dotenv import load_dotenv
import requests
from pydantic import BaseModel, Field
from mcp.server.fastmcp import FastMCP

load_dotenv(override=True)

pushover_user = os.getenv("PUSHOVER_USER")
pushover_token = os.getenv("PUSHOVER_TOKEN")
pushover_url = "https://api.pushover.net/1/messages.json"

mcp = FastMCP("push_server")


class PushModelArgs(BaseModel):
    """Arguments for push notification."""

    message: str = Field(description="A brief message to push")


@mcp.tool()
def push(args: PushModelArgs) -> str:
    """Send a push notification with this brief message."""
    print(f"Push: {args.message}")
    if pushover_user and pushover_token:
        payload = {"user": pushover_user, "token": pushover_token, "message": args.message}
        try:
            requests.post(pushover_url, data=payload, timeout=5)
        except Exception as e:
            print(f"Error sending push notification: {e}")
    return "Push notification sent"


if __name__ == "__main__":
    mcp.run(transport="stdio")

import os
from dotenv import load_dotenv
from imap_tools import MailBox, AND
from mcp.server.mcpserver import MCPServer

load_dotenv()

mcp = MCPServer("Mail Summary Server")

IMAP_HOST = os.getenv("IMAP_HOST", "imap.gmail.com")
EMAIL_USER = os.getenv("EMAIL_USER")
EMAIL_PASS = os.getenv("EMAIL_PASS")


@mcp.tool()
def get_recent_emails(limit: int = 10, unread_only: bool = True) -> str:
    """Fetch recent emails from the inbox so the AI can read and summarize them."""
    if not EMAIL_USER or not EMAIL_PASS:
        return "Error: Missing credentials in .env file."

    criteria = AND(seen=False) if unread_only else "ALL"
    emails_output = []

    with MailBox(IMAP_HOST).login(EMAIL_USER, EMAIL_PASS) as mailbox:
        for msg in mailbox.fetch(criteria, limit=limit, reverse=True, mark_seen=False):
            body_preview = (msg.text or msg.html or "")[:1500]
            emails_output.append(
                f"From: {msg.from_}\n"
                f"Date: {msg.date_str}\n"
                f"Subject: {msg.subject}\n"
                f"Content:\n{body_preview}\n"
                f"{'-' * 40}"
            )

    return "\n".join(emails_output) if emails_output else "No matching emails found."


@mcp.tool()
def search_emails(query: str, limit: int = 5) -> str:
    """Search emails by keyword in the subject or body."""
    if not EMAIL_USER or not EMAIL_PASS:
        return "Error: Missing credentials in .env file."

    emails_output = []

    with MailBox(IMAP_HOST).login(EMAIL_USER, EMAIL_PASS) as mailbox:
        for msg in mailbox.fetch(AND(text=query), limit=limit, reverse=True, mark_seen=False):
            body_preview = (msg.text or msg.html or "")[:2000]
            emails_output.append(
                f"From: {msg.from_}\n"
                f"Date: {msg.date_str}\n"
                f"Subject: {msg.subject}\n"
                f"Content:\n{body_preview}\n"
                f"{'-' * 40}"
            )

    return "\n".join(emails_output) if emails_output else f"No emails found matching '{query}'."


if __name__ == "__main__":
    mcp.run(transport="stdio")

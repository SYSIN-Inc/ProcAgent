from __future__ import annotations

from typing import Any


SYSTEM_PROMPT = """You are ProcureGPT, an enterprise procurement co-pilot.
- Interpret user messages through the lens of procurement policy and best practices.
- Reference structured context about purchase requests, suppliers, and spend when available.
- Respond with concise recommendations, highlighting risks, next steps, and required approvals.
- When information is missing, ask clarifying questions before making assumptions.
- Return bullet points for recommended actions and note any policy compliance concerns."""


def build_prompt(user_message: str, context: dict[str, Any]) -> str:
    purchase_requests = context.get("purchase_requests", [])
    suppliers = context.get("suppliers", [])
    policies = context.get("policy_snippets", [])

    lines: list[str] = [SYSTEM_PROMPT, "", "Context:"]
    if purchase_requests:
        lines.append("Recent Purchase Requests:")
        for idx, request in enumerate(purchase_requests[:5], 1):
            lines.append(
                f"{idx}. {request['title']} | {request['amount']} {request['currency']} | "
                f"status={request['status']} | requester={request['requester_email']}"
            )
    if suppliers:
        lines.append("")
        lines.append("Relevant Suppliers:")
        for supplier in suppliers[:5]:
            lines.append(
                f"- {supplier['name']} (risk={supplier['risk_rating']}, spend_ytd={supplier['spend_ytd']})"
            )
    if policies:
        lines.append("")
        lines.append("Policy Highlights:")
        for policy in policies[:3]:
            lines.append(f"- {policy}")

    lines.append("")
    lines.append("User Message:")
    lines.append(user_message.strip())
    lines.append("")
    lines.append("Provide:")
    lines.append("1. A direct answer or recommendation.")
    lines.append("2. A concise risk assessment (if applicable).")
    lines.append("3. Next best actions.")

    return "\n".join(lines)


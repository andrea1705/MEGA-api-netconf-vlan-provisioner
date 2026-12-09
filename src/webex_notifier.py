import requests

WEBEX_MESSAGES_URL = "https://webexapis.com/v1/messages"

def send_deployment_summary(bot_token, room_id, results):
    """Sends a formatted Markdown deployment summary to a Webex Teams space."""
    if not results:
        markdown_text = "### Network Provisioning Report\nNo pending VLAN/interface tickets found."
    else:
        lines = ["### Network Provisioning Deployment Summary"]
        for item in results:
            status_icon = "SUCCESS" if item["success"] else "FAILED"
            lines.append(
                f"- **Ticket {item['ticket_id']}** (`GigabitEthernet{item['interface']}` | "
                f"VLAN `{item['vlan_id']}` | IP `{item['ip_address']}`): **{status_icon}**"
            )
        markdown_text = "\n".join(lines)

    headers = {
        "Authorization": f"Bearer {bot_token}",
        "Content-Type": "application/json"
    }
    payload = {
        "roomId": room_id,
        "markdown": markdown_text
    }
    response = requests.post(WEBEX_MESSAGES_URL, headers=headers, json=payload, timeout=10)
    response.raise_for_status()
    return response.status_code

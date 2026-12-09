import os
from src.api_client import get_pending_requests, update_ticket_status
from src.netconf_manager import apply_vlan_config
from src.webex_notifier import send_deployment_summary

API_URL = os.getenv("TICKET_API_URL", "https://YOUR_ID.mockapi.io/api/v1/requests")
ROUTER_HOST = os.getenv("ROUTER_HOST", "sandbox-iosxe-latest-1.cisco.com")
ROUTER_PORT = int(os.getenv("ROUTER_PORT", "830"))
ROUTER_USER = os.getenv("ROUTER_USER", "admin")
ROUTER_PASS = os.getenv("ROUTER_PASS", "admin123")
WEBEX_TOKEN = os.getenv("WEBEX_BOT_TOKEN", "YOUR_WEBEX_BOT_TOKEN")
WEBEX_ROOM = os.getenv("WEBEX_ROOM_ID", "YOUR_WEBEX_ROOM_ID")

def run_provisioner():
    print("[1/4] Querying REST API for pending requests...")
    pending = get_pending_requests(API_URL)
    print(f"Found {len(pending)} pending request(s).")

    results = []
    for ticket in pending:
        print(f"[2/4] Provisioning {ticket['ticket_id']} via NETCONF...")
        try:
            ok = apply_vlan_config(ROUTER_HOST, ROUTER_PORT, ROUTER_USER, ROUTER_PASS, ticket)
            if ok:
                print(f"[3/4] Updating {ticket['ticket_id']} status to 'provisioned'...")
                update_ticket_status(API_URL, ticket["id"], "provisioned")
            results.append({**ticket, "success": ok})
        except Exception as err:
            print(f"Error provisioning {ticket['ticket_id']}: {err}")
            results.append({**ticket, "success": False})

    print("[4/4] Sending deployment summary to Webex Teams...")
    send_deployment_summary(WEBEX_TOKEN, WEBEX_ROOM, results)
    print("Workflow complete.")

if __name__ == "__main__":
    run_provisioner()

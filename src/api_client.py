import requests

def get_pending_requests(api_url):
    """Queries the HTTPS REST API and returns only tickets with status 'pending'."""
    response = requests.get(api_url, timeout=10)
    response.raise_for_status()
    all_tickets = response.json()
    return [ticket for ticket in all_tickets if ticket.get("status") == "pending"]

def update_ticket_status(api_url, ticket_id, new_status="provisioned"):
    """Updates the ticket status on the REST API via HTTPS PUT."""
    url = f"{api_url}/{ticket_id}"
    response = requests.put(url, json={"status": new_status}, timeout=10)
    response.raise_for_status()
    return response.json()

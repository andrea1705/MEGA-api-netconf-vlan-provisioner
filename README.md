# ZeroTouch VLAN

**An API-driven interface and VLAN provisioner using NETCONF, Jenkins CI and Webex Teams**

ZeroTouch VLAN reads pending network tickets from a REST API, configures 802.1Q sub-interfaces on a Cisco IOS XE router through NETCONF, updates the ticket status, and posts a summary to a Webex space.

## Contents

- [Features](#features)
- [How it works](#how-it-works)
- [Project structure](#project-structure)
- [Requirements](#requirements)
- [Installation](#installation)
- [Configuration](#configuration)
- [Ticket format](#ticket-format)
- [Usage](#usage)
- [Module reference](#module-reference)
- [Testing](#testing)
- [CI pipeline](#ci-pipeline)
- [Troubleshooting](#troubleshooting)
- [Limitations](#limitations)
- [Future improvements](#future-improvements)
- [Team](#team)

## Features

- Retrieves tickets over HTTPS and processes only those marked `pending`
- Builds XML payloads based on the `Cisco-IOS-XE-native` YANG model
- Pushes configuration to the running config over NETCONF (TCP 830)
- Marks a ticket `provisioned` only after the router accepts the change
- Posts a Markdown success/failure report to Webex
- Unit tests that need no router or external service
- Declarative Jenkins pipeline for Linux and Windows agents

## How it works

```mermaid
flowchart TD
    A[Run src.main] --> B[GET tickets from REST API]
    B --> C[Keep pending tickets]
    C --> D[Build XML payload]
    D --> E[NETCONF edit-config on router]
    E -->|accepted| F[PUT status: provisioned]
    E -->|error| G[Record as failed]
    F --> H[Post summary to Webex]
    G --> H
```

Tickets are processed one at a time. An error on one ticket is recorded and the script moves on to the next.

## Project structure

```
.
├── src/
│   ├── __init__.py
│   ├── main.py              # Runs the whole workflow
│   ├── api_client.py        # Ticket retrieval and status updates
│   ├── netconf_manager.py   # XML payload and NETCONF connection
│   └── webex_notifier.py    # Webex summary message
├── tests/
│   ├── __init__.py
│   ├── test_api_client.py
│   ├── test_netconf.py
│   └── test_webex.py
├── Jenkinsfile
├── requirements.txt
├── .gitignore
└── README.md
```

## Requirements

- Python 3 (tests verified on 3.12)
- `ncclient` 0.6.15 and `requests` 2.31.0
- A Cisco IOS XE device with NETCONF enabled, such as a Cisco DevNet sandbox
- A ticket endpoint, such as a [MockAPI.io](https://mockapi.io) resource
- A Webex bot token and the ID of a space the bot belongs to

To enable NETCONF on your own device (needs a privilege 15 user and SSH configured):

```
configure terminal
 netconf-yang
end
```

## Installation

```bash
git clone https://github.com/andrea1705/MEGA-api-netconf-vlan-provisioner.git
cd MEGA-api-netconf-vlan-provisioner
python3 -m venv venv
source venv/bin/activate          # Windows: venv\Scripts\activate
pip install -r requirements.txt
```

## Configuration

Settings are read from environment variables. The script does not load `.env` files by itself.

| Variable | Description | Default in code |
|---|---|---|
| `TICKET_API_URL` | Full URL of the ticket resource | placeholder |
| `ROUTER_HOST` | Router hostname or IP | `sandbox-iosxe-latest-1.cisco.com` |
| `ROUTER_PORT` | NETCONF port | `830` |
| `ROUTER_USER` | Router username | `admin` |
| `ROUTER_PASS` | Router password | lab placeholder |
| `WEBEX_BOT_TOKEN` | Webex bot access token | placeholder |
| `WEBEX_ROOM_ID` | Target Webex space ID | placeholder |

Linux or macOS:

```bash
export TICKET_API_URL="https://<your-id>.mockapi.io/api/v1/requests"
export ROUTER_HOST="<router-host>"
export ROUTER_USER="<username>"
export ROUTER_PASS="<password>"
export WEBEX_BOT_TOKEN="<token>"
export WEBEX_ROOM_ID="<room-id>"
```

Windows PowerShell:

```powershell
$env:TICKET_API_URL="https://<your-id>.mockapi.io/api/v1/requests"
$env:ROUTER_HOST="<router-host>"
$env:ROUTER_USER="<username>"
$env:ROUTER_PASS="<password>"
$env:WEBEX_BOT_TOKEN="<token>"
$env:WEBEX_ROOM_ID="<room-id>"
```

Never commit real tokens or passwords.

## Ticket format

The API should return a JSON array like this:

```json
[
  {
    "id": "1",
    "ticket_id": "REQ-101",
    "status": "pending",
    "interface": "2",
    "vlan_id": 20,
    "ip_address": "192.168.20.1",
    "subnet_mask": "255.255.255.0",
    "description": "Eng-VLAN"
  }
]
```

| Field | Meaning |
|---|---|
| `id` | Record ID used in the update URL |
| `ticket_id` | Ticket label shown in logs and reports |
| `status` | Only `pending` tickets are processed |
| `interface` | GigabitEthernet interface number only |
| `vlan_id` | 802.1Q VLAN ID |
| `ip_address`, `subnet_mask` | IPv4 address of the sub-interface |
| `description` | Interface description |

The example creates `GigabitEthernet2.20`. Do not target an interface that carries your management connection.

## Usage

Run from the project root:

```bash
python -m src.main
```

The console shows each stage: querying tickets, provisioning, updating status and sending the summary.

Verify the result on the router:

```
show running-config interface GigabitEthernet2.20
show ip interface brief
```

## Module reference

| Function | File | Purpose |
|---|---|---|
| `run_provisioner()` | `main.py` | Runs the full workflow |
| `get_pending_requests(api_url)` | `api_client.py` | GETs tickets and returns the pending ones |
| `update_ticket_status(api_url, ticket_id, new_status)` | `api_client.py` | PUTs the new status |
| `build_vlan_payload(iface_num, vlan_id, ip_addr, mask, desc)` | `netconf_manager.py` | Returns the XML payload |
| `apply_vlan_config(host, port, username, password, ticket)` | `netconf_manager.py` | Sends `edit-config` and returns whether it succeeded |
| `send_deployment_summary(bot_token, room_id, results)` | `webex_notifier.py` | Posts the report and returns the HTTP status code |

REST and Webex requests use a 10-second timeout and raise an error on HTTP failures.

## Testing

```bash
python -m unittest discover -s tests -v
```

| Test file | What it checks |
|---|---|
| `test_api_client.py` | Only pending tickets are returned |
| `test_netconf.py` | XML contains the VLAN ID and IP; `edit_config` is called once and reports success |
| `test_webex.py` | One POST is made and its status code is returned |

External calls are mocked. Passing tests do not prove that a real router will accept the configuration.

## CI pipeline

The `Jenkinsfile` defines three stages:

1. **Checkout Code**
2. **Install Dependencies** in a virtual environment
3. **Run Python Unit Tests**

To set it up:

1. Create a Jenkins Pipeline job using *Pipeline script from SCM* and this repository.
2. Enable *GitHub hook trigger for GITScm polling*.
3. In GitHub, add a webhook pointing to `http://<jenkins-host>/github-webhook/`. Jenkins must be reachable from GitHub.

The pipeline only tests the code. It does not configure the router.

## Troubleshooting

| Problem | What to check |
|---|---|
| `ModuleNotFoundError: src` | Run commands from the project root |
| NETCONF connection fails | `netconf-yang` is enabled, port 830 is reachable, credentials are correct |
| Router rejects the config | Interface exists, VLAN ID is valid, IP subnet does not overlap |
| Ticket API error | `TICKET_API_URL` is correct and returns a JSON array |
| Webex 401 or 404 | Token is valid, room ID is correct, bot is a member of the space |

## Limitations

- IPv4 802.1Q GigabitEthernet sub-interfaces only
- Ticket values are not validated or XML-escaped
- SSH host-key verification is disabled, so use in a lab only
- Running config is not read back and there is no rollback
- A ticket can be reported as failed if the router accepted it but the status update failed
- If tickets cannot be retrieved, the script stops without a Webex alert

## Future improvements

- Input validation and XML escaping
- Post-change verification and rollback
- SSH host-key verification and a secrets manager
- Separate error reporting for router and API failures
- Support for multiple devices and IPv6

## Team

Team MEGA, 4ITB, College of Information and Computing Sciences, University of Santo Tomas

| Member | Role |
|---|---|
| Ma. Andrea Gabrielle L. German | Scrum Leader / Product Owner |
| Matthew Benedict A. Olanda | Scrum Recorder / Documentation Lead |
| Geoff Kristian R. Mendoza | GitHub Repository Manager |
| Enrico Luis D. Cuyco | Lead Developer |

<!-- live demo build -->

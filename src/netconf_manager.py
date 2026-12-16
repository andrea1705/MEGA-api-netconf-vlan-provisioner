from ncclient import manager


def _normalize_iface_name(iface_num):
    s = str(iface_num).strip()
    if "/" in s:
        return s
    return f"1/0/{s}"


def build_vlan_payload(iface_num, vlan_id, ip_addr, mask, desc):
    """Generates Cisco IOS XE YANG XML payload for a Catalyst switchport VLAN."""
    iface_name = _normalize_iface_name(iface_num)
    return f"""
    <config xmlns="urn:ietf:params:xml:ns:netconf:base:1.0">
      <native xmlns="http://cisco.com/ns/yang/Cisco-IOS-XE-native">
        <interface>
          <GigabitEthernet>
            <name>{iface_name}</name>
            <description>{desc}</description>
            <switchport>
              <access xmlns="http://cisco.com/ns/yang/Cisco-IOS-XE-switch">
                <vlan>
                  <vlan>{vlan_id}</vlan>
                </vlan>
              </access>
            </switchport>
          </GigabitEthernet>
        </interface>
      </native>
    </config>
    """


def apply_vlan_config(host, port, username, password, ticket):
    """Connects via NETCONF (port 830) and pushes the interface/VLAN XML to running-config."""
    payload = build_vlan_payload(
        iface_num=ticket["interface"],
        vlan_id=ticket["vlan_id"],
        ip_addr=ticket["ip_address"],
        mask=ticket["subnet_mask"],
        desc=ticket["description"],
    )
    with manager.connect(
        host=host,
        port=port,
        username=username,
        password=password,
        hostkey_verify=False,
        device_params={"name": "iosxe"},
    ) as conn:
        reply = conn.edit_config(target="running", config=payload)
        return reply.ok
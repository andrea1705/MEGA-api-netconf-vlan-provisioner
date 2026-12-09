from ncclient import manager

def build_vlan_payload(iface_num, vlan_id, ip_addr, mask, desc):
    """Generates Cisco IOS XE YANG XML payload for an 802.1Q VLAN sub-interface."""
    subinterface_name = f"{iface_num}.{vlan_id}"
    return f"""
    <config xmlns="urn:ietf:params:xml:ns:netconf:base:1.0">
      <native xmlns="http://cisco.com/ns/yang/Cisco-IOS-XE-native">
        <interface>
          <GigabitEthernet>
            <name>{subinterface_name}</name>
            <description>{desc}</description>
            <encapsulation>
              <dot1Q>
                <vlan-id>{vlan_id}</vlan-id>
              </dot1Q>
            </encapsulation>
            <ip>
              <address>
                <primary>
                  <address>{ip_addr}</address>
                  <mask>{mask}</mask>
                </primary>
              </address>
            </ip>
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
        desc=ticket["description"]
    )
    with manager.connect(
        host=host,
        port=port,
        username=username,
        password=password,
        hostkey_verify=False,
        device_params={"name": "iosxe"}
    ) as conn:
        reply = conn.edit_config(target="running", config=payload)
        return reply.ok

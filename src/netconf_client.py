import os
import xml.etree.ElementTree as ET
from typing import Any, Dict, Optional

from dotenv import load_dotenv
from ncclient import manager
from ncclient.operations import RPCError
from ncclient.transport.errors import SSHError

load_dotenv()

INTERFACES_SUBTREE_FILTER = """
<interfaces xmlns="urn:ietf:params:xml:ns:yang:ietf-interfaces"/>
"""


def _local_name(tag: str) -> str:
    """Strip XML namespace URI and return the local element name."""
    return tag.split("}", 1)[-1] if "}" in tag else tag


def parse_interfaces_xml(xml_payload: str) -> Dict[str, Dict[str, Any]]:
    """Parse an ietf-interfaces NETCONF XML payload into a normalized dictionary."""
    root = ET.fromstring(xml_payload)
    interfaces: Dict[str, Dict[str, Any]] = {}

    for elem in root.iter():
        if _local_name(elem.tag) != "interface":
            continue

        iface_name: Optional[str] = None
        description = "UNCONFIGURED"
        enabled = True
        ip_address: Optional[str] = None
        netmask: Optional[str] = None

        for child in elem:
            child_tag = _local_name(child.tag)
            if child_tag == "name" and child.text:
                iface_name = child.text.strip()
            elif child_tag == "description" and child.text and child.text.strip():
                description = child.text.strip()
            elif child_tag == "enabled" and child.text:
                enabled = child.text.strip().lower() == "true"
            elif child_tag == "ipv4":
                for ipv4_child in child:
                    if _local_name(ipv4_child.tag) == "address":
                        for addr_child in ipv4_child:
                            addr_tag = _local_name(addr_child.tag)
                            if addr_tag == "ip" and addr_child.text:
                                ip_address = addr_child.text.strip()
                            elif addr_tag == "netmask" and addr_child.text:
                                netmask = addr_child.text.strip()

        if not iface_name:
            continue

        iface_data: Dict[str, Any] = {
            "description": description,
            "enabled": enabled,
        }
        if ip_address is not None:
            iface_data["ip_address"] = ip_address
        if netmask is not None:
            iface_data["netmask"] = netmask

        interfaces[iface_name] = iface_data

    return interfaces


def fetch_interfaces(
    host: Optional[str] = None,
    port: Optional[int] = None,
    username: Optional[str] = None,
    password: Optional[str] = None,
    timeout: int = 30,
) -> Dict[str, Any]:
    """Connect to a Cisco IOS XE device via NETCONF and fetch running interface state."""
    target_host = host or os.getenv("NETCONF_HOST")
    target_port = port or int(os.getenv("NETCONF_PORT", "830"))
    target_user = username or os.getenv("NETCONF_USERNAME")
    target_pass = password or os.getenv("NETCONF_PASSWORD")

    if not all([target_host, target_user, target_pass]):
        raise ValueError(
            "Missing NETCONF connection parameters. Set NETCONF_HOST, "
            "NETCONF_USERNAME, and NETCONF_PASSWORD in your environment or .env file."
        )

    try:
        with manager.connect(
            host=target_host,
            port=target_port,
            username=target_user,
            password=target_pass,
            hostkey_verify=False,
            device_params={"name": "iosxe"},
            allow_agent=False,
            look_for_keys=False,
            timeout=timeout,
        ) as session:
            reply = session.get_config(
                source="running",
                filter=("subtree", INTERFACES_SUBTREE_FILTER),
            )
            parsed_interfaces = parse_interfaces_xml(reply.data_xml)
            return {
                "device": target_host,
                "interfaces": parsed_interfaces,
            }
    except (SSHError, RPCError, OSError) as exc:
        raise ConnectionError(
            f"NETCONF audit query failed for {target_host}:{target_port}: {exc}"
        ) from exc
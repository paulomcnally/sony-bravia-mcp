import os
import logging
from dataclasses import dataclass
from typing import Any

import httpx
from mcp.server.fastmcp import FastMCP

logger = logging.getLogger(__name__)

mcp = FastMCP("Sony Bravia TV")


@dataclass
class Config:
    ip: str
    psk: str


def load_config() -> Config:
    ip = os.environ.get("SONY_BRAVIA_IP", "")
    psk = os.environ.get("SONY_BRAVIA_PSK", "")
    if not ip or not psk:
        raise RuntimeError(
            "SONY_BRAVIA_IP and SONY_BRAVIA_PSK must be set in environment"
        )
    return Config(ip=ip, psk=psk)


class BraviaClient:
    def __init__(self, config: Config) -> None:
        self.base_url = f"http://{config.ip}/sony"
        self.headers = {
            "X-Auth-PSK": config.psk,
            "Content-Type": "application/json",
        }

    def _json_rpc(self, endpoint: str, method: str, params: list[Any] | None = None, version: str = "1.0") -> Any:
        url = f"{self.base_url}/{endpoint}"
        payload: dict[str, Any] = {
            "method": method,
            "id": 1,
            "params": params or [],
            "version": version,
        }
        resp = httpx.post(url, headers=self.headers, json=payload, timeout=10)
        resp.raise_for_status()
        data = resp.json()
        if "error" in data:
            raise RuntimeError(f"API error: {data['error']}")
        return data.get("result", [])

    def _send_ircc(self, ircc_code: str) -> None:
        url = f"{self.base_url}/IRCC"
        soap = f"""<?xml version="1.0"?>
<s:Envelope xmlns:s="http://schemas.xmlsoap.org/soap/envelope/" s:encodingStyle="http://schemas.xmlsoap.org/soap/encoding/">
  <s:Body>
    <u:X_SendIRCC xmlns:u="urn:schemas-sony-com:service:IRCC:1">
      <IRCCCode>{ircc_code}</IRCCCode>
    </u:X_SendIRCC>
  </s:Body>
</s:Envelope>"""
        headers = {
            "X-Auth-PSK": self.headers["X-Auth-PSK"],
            "Content-Type": "text/xml; charset=UTF-8",
            'SOAPACTION': '"urn:schemas-sony-com:service:IRCC:1#X_SendIRCC"',
        }
        resp = httpx.post(url, headers=headers, content=soap, timeout=10)
        resp.raise_for_status()

    def get_power_status(self) -> str:
        result = self._json_rpc("system", "getPowerStatus")
        return result[0].get("status", "unknown")

    def set_power(self, status: bool) -> None:
        self._json_rpc("system", "setPowerStatus", [{"status": status}])

    def get_volume(self) -> list[dict[str, Any]]:
        result = self._json_rpc("audio", "getVolumeInformation")
        if result and isinstance(result[0], list):
            return result[0]
        return []

    def set_volume(self, volume: int) -> None:
        self._json_rpc("audio", "setAudioVolume", [{"target": "speaker", "volume": str(volume)}])

    def get_external_inputs(self) -> list[dict[str, Any]]:
        result = self._json_rpc("avContent", "getCurrentExternalInputsStatus")
        if result and isinstance(result[0], list):
            return result[0]
        return []

    def get_current_input(self) -> list[dict[str, Any]]:
        return self.get_external_inputs()

    def set_input(self, uri: str) -> None:
        self._json_rpc("avContent", "setPlayContent", [{"uri": uri}])

    def get_applications(self) -> list[dict[str, Any]]:
        result = self._json_rpc("appControl", "getApplicationList", [])
        if result and isinstance(result[0], list):
            return result[0]
        return []

    def set_active_app(self, uri: str) -> None:
        self._json_rpc("appControl", "setActiveApp", [{"uri": uri}])

    def get_remote_controller_info(self) -> list[dict[str, Any]]:
        return self._json_rpc("system", "getRemoteControllerInformation")


_client: BraviaClient | None = None


def get_client() -> BraviaClient:
    global _client
    if _client is None:
        _client = BraviaClient(load_config())
    return _client


IRCC_COMMANDS: dict[str, str] = {
    "PowerOff": "AAAAAQAAAAEAAAAvAw==",
    "VolumeUp": "AAAAAQAAAAEAAAASAw==",
    "VolumeDown": "AAAAAQAAAAEAAAATAw==",
    "Mute": "AAAAAQAAAAEAAAAUAw==",
    "ChannelUp": "AAAAAQAAAAEAAAAQAw==",
    "ChannelDown": "AAAAAQAAAAEAAAARAw==",
    "Input": "AAAAAQAAAAEAAAAlAw==",
    "Home": "AAAAAQAAAAEAAABgAw==",
    "Up": "AAAAAQAAAAEAAAB0Aw==",
    "Down": "AAAAAQAAAAEAAAB1Aw==",
    "Left": "AAAAAQAAAAEAAAB2Aw==",
    "Right": "AAAAAQAAAAEAAAB3Aw==",
    "Confirm": "AAAAAQAAAAEAAABlAw==",
    "Return": "AAAAAgAAAJcAAAAjAw==",
    "Exit": "AAAAAQAAAAEAAABjAw==",
    "Options": "AAAAAgAAAJcAAAA2Aw==",
    "Play": "AAAAAgAAAJcAAAAaAw==",
    "Pause": "AAAAAgAAAJcAAAAZAw==",
    "Stop": "AAAAAgAAAJcAAAAYAw==",
    "Forward": "AAAAAgAAAJcAAAAcAw==",
    "Rewind": "AAAAAgAAAJcAAAAbAw==",
    "Next": "AAAAAgAAAJcAAAA8Aw==",
    "Prev": "AAAAAgAAAJcAAAA7Aw==",
    "Netflix": "AAAAAgAAABoAAAB8Aw==",
    "Display": "AAAAAQAAAAEAAAA+Aw==",
    "Info": "AAAAAQAAAAEAAAA6Aw==",
    "Num0": "AAAAAQAAAAEAAAAJAw==",
    "Num1": "AAAAAQAAAAEAAAAAAw==",
    "Num2": "AAAAAQAAAAEAAAABAw==",
    "Num3": "AAAAAQAAAAEAAAACAw==",
    "Num4": "AAAAAQAAAAEAAAADAw==",
    "Num5": "AAAAAQAAAAEAAAAEAw==",
    "Num6": "AAAAAQAAAAEAAAAFAw==",
    "Num7": "AAAAAQAAAAEAAAAGAw==",
    "Num8": "AAAAAQAAAAEAAAAHAw==",
    "Num9": "AAAAAQAAAAEAAAAIAw==",
    "TV": "AAAAAQAAAAEAAAAkAw==",
    "HDMI1": "AAAAAgAAABoAAABaAw==",
    "HDMI2": "AAAAAgAAABoAAABbAw==",
    "HDMI3": "AAAAAgAAABoAAABcAw==",
    "HDMI4": "AAAAAgAAABoAAABdAw==",
    "Subtitle": "AAAAAgAAAJcAAAAoAw==",
    "Red": "AAAAAgAAAJcAAAAlAw==",
    "Green": "AAAAAgAAAJcAAAAmAw==",
    "Yellow": "AAAAAgAAAJcAAAAnAw==",
    "Blue": "AAAAAgAAAJcAAAAkAw==",
}


@mcp.tool()
def send_command(command: str) -> str:
    """Send an IRCC remote control command to the TV.
    
    Args:
        command: Name of the command to send (e.g. VolumeUp, PowerOff, Home, Netflix, etc.)
    """
    code = IRCC_COMMANDS.get(command)
    if not code:
        available = ", ".join(sorted(IRCC_COMMANDS.keys()))
        return f"Unknown command '{command}'. Available: {available}"
    get_client()._send_ircc(code)
    return f"Command '{command}' sent successfully"


@mcp.tool()
def power_on() -> str:
    """Turn on the TV (wake from standby)."""
    get_client().set_power(True)
    return "Power-on signal sent"


@mcp.tool()
def power_off() -> str:
    """Turn off the TV (standby)."""
    send_command("PowerOff")
    return "Power-off signal sent"


@mcp.tool()
def get_power_status() -> str:
    """Get the current power status of the TV."""
    status = get_client().get_power_status()
    return f"TV power status: {status}"


@mcp.tool()
def get_volume_info() -> str:
    """Get current volume level and mute status."""
    info = get_client().get_volume()
    if info:
        vol = info[0]
        level = vol.get("volume", "?")
        mute = vol.get("mute", "?")
        return f"Volume: {level}, Mute: {mute}"
    return "Could not retrieve volume info"


@mcp.tool()
def set_volume(volume: int) -> str:
    """Set the TV volume level.
    
    Args:
        volume: Volume level (0-100)
    """
    if not 0 <= volume <= 100:
        return "Volume must be between 0 and 100"
    get_client().set_volume(volume)
    return f"Volume set to {volume}"


@mcp.tool()
def mute_toggle() -> str:
    """Toggle mute on/off."""
    send_command("Mute")
    return "Mute toggled"


@mcp.tool()
def list_inputs() -> str:
    """List all available external inputs (HDMI, etc.)."""
    inputs = get_client().get_external_inputs()
    if not inputs:
        return "No external inputs found"
    lines = []
    for inp in inputs:
        label = inp.get("title", inp.get("label", inp.get("uri", "?")))
        uri = inp.get("uri", "")
        lines.append(f"  {label} ({uri})")
    return "Available inputs:\n" + "\n".join(lines)


@mcp.tool()
def get_current_input() -> str:
    """Get the currently active input source."""
    inputs = get_client().get_current_input()
    if inputs:
        for inp in inputs:
            if inp.get("connection"):
                label = inp.get("title", inp.get("uri", "?"))
                return f"Current input: {label}"
        label = inputs[0].get("title", inputs[0].get("uri", "?"))
        return f"No active input detected. First available: {label}"
    return "Could not determine current input"


@mcp.tool()
def switch_input(uri: str) -> str:
    """Switch TV to a specific input by its URI.
    
    Args:
        uri: The URI of the input to switch to (e.g. extInput:hdmi?port=1)
    """
    get_client().set_input(uri)
    return f"Switched to input: {uri}"


@mcp.tool()
def switch_to_hdmi(port: int) -> str:
    """Switch TV to a specific HDMI port.
    
    Args:
        port: HDMI port number (1-4)
    """
    if not 1 <= port <= 4:
        return "HDMI port must be between 1 and 4"
    send_command(f"HDMI{port}")
    return f"Switched to HDMI {port}"


@mcp.tool()
def list_applications() -> str:
    """List installed applications on the TV."""
    apps = get_client().get_applications()
    if not apps:
        return "No applications found"
    lines = []
    for app in apps:
        name = app.get("title", app.get("label", app.get("uri", "?")))
        uri = app.get("uri", "")
        lines.append(f"  {name} ({uri})")
    return "Available applications:\n" + "\n".join(lines)


@mcp.tool()
def open_application(uri: str) -> str:
    """Open an application on the TV by its URI.
    
    Args:
        uri: The URI of the application to open (e.g. com.sony.dtv.smartplatform.channels)
    """
    get_client().set_active_app(uri)
    return f"Opened application: {uri}"


@mcp.tool()
def list_available_commands() -> str:
    """List all available IRCC remote commands that can be sent via send_command."""
    commands = sorted(IRCC_COMMANDS.keys())
    return "Available commands:\n" + ", ".join(commands)


@mcp.tool()
def wake_on_lan() -> str:
    """Send a Wake-on-LAN packet to power on the TV from deep standby."""
    config = load_config()
    mac = _get_mac_for_ip(config.ip)
    if not mac:
        return "Could not determine MAC address for TV. Wake-on-LAN requires the MAC address."
    import subprocess
    result = subprocess.run(
        ["wakeonlan", mac] if _has_wakeonlan() else ["etherwake", "-b", mac],
        capture_output=True, text=True, timeout=10,
    )
    if result.returncode == 0:
        return f"Wake-on-LAN packet sent to {mac}"
    return f"Wake-on-LAN failed: {result.stderr.strip() or result.stdout.strip()}"


def _has_wakeonlan() -> bool:
    import shutil
    return shutil.which("wakeonlan") is not None


def _get_mac_for_ip(ip: str) -> str | None:
    import subprocess, re
    try:
        result = subprocess.run(
            ["arp", "-n", ip], capture_output=True, text=True, timeout=5
        )
        match = re.search(r"([0-9A-Fa-f]{2}:[0-9A-Fa-f]{2}:[0-9A-Fa-f]{2}:[0-9A-Fa-f]{2}:[0-9A-Fa-f]{2}:[0-9A-Fa-f]{2})", result.stdout)
        if match:
            return match.group(1)
    except Exception:
        return None
    return None


def main() -> None:
    mcp.run()


if __name__ == "__main__":
    main()

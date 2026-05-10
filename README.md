# Sony Bravia MCP Server

Model Context Protocol server for controlling Sony Bravia TVs over your local network.

## Features

- **Power**: Turn on/off, check power status
- **Volume**: Get/set volume, toggle mute
- **IRCC Remote**: 40+ remote commands (Home, Netflix, VolumeUp, arrows, etc.)
- **Inputs**: List and switch HDMI inputs
- **Apps**: List and launch TV applications (YouTube, Play Store, etc.)
- **Wake-on-LAN**: Power on from deep standby

## Prerequisites

- Sony Bravia TV (2016+) with **IP Control** enabled
- Python 3.10+
- TV must have a **static IP** or DHCP reservation on your router

## TV Setup

1. On your TV: **Settings → Network → Home Network Setup → IP Control**
2. Set **Authentication** to `Normal and Pre-Shared Key`
3. Set a **Pre-Shared Key** (e.g. `my-secret-key`)
4. Save and restart if prompted

## Installation

```bash
git clone <repo-url>
cd sony-bravia-mcp
python3 -m venv .venv
source .venv/bin/activate
pip install -e .
```

## Configuration

Set these environment variables (add to your `~/.zshrc` or `~/.bashrc`):

```bash
export SONY_BRAVIA_IP=192.168.1.100
export SONY_BRAVIA_PSK=your-pre-shared-key
```

Or create a `.env` file in the project root (already in `.gitignore`):

```
SONY_BRAVIA_IP=192.168.1.100
SONY_BRAVIA_PSK=your-pre-shared-key
```

## Usage

### Run directly

```bash
source .venv/bin/activate
sony-bravia-mcp
```

### Run with Python

```bash
source .venv/bin/activate
python -m sony_bravia_mcp
```

## Integration with MCP Clients

### Claude Desktop

Add to your `claude_desktop_config.json`:

```json
{
  "mcpServers": {
    "sony-bravia": {
      "command": "/absolute/path/to/sony-bravia-mcp/.venv/bin/python",
      "args": ["-m", "sony_bravia_mcp"],
      "env": {
        "SONY_BRAVIA_IP": "192.168.1.100",
        "SONY_BRAVIA_PSK": "your-pre-shared-key"
      }
    }
  }
}
```

### OpenCode

Add to your MCP config file:

```json
{
  "mcpServers": {
    "sony-bravia": {
      "command": "/absolute/path/to/sony-bravia-mcp/.venv/bin/python",
      "args": ["-m", "sony_bravia_mcp"],
      "env": {
        "SONY_BRAVIA_IP": "192.168.1.100",
        "SONY_BRAVIA_PSK": "your-pre-shared-key"
      }
    }
  }
}
```

### Cursor

Add in Cursor settings under `Features → MCP Servers`:

| Field | Value |
|-------|-------|
| Name | `sony-bravia` |
| Type | `command` |
| Command | `/path/to/sony-bravia-mcp/.venv/bin/python` |
| Arguments | `-m sony_bravia_mcp` |
| Environment Variables | `SONY_BRAVIA_IP`, `SONY_BRAVIA_PSK` |

## Security

- **No secrets in code**: IP address and pre-shared key are read from environment variables only
- **Local network**: Communication stays within your LAN
- **`.env` is gitignored**: Never commit credentials to the repository

## Available Tools

| Tool | Description |
|------|-------------|
| `power_on` / `power_off` | Turn TV on/off |
| `get_power_status` | Check if TV is active or standby |
| `set_volume(volume)` | Set volume 0-100 |
| `get_volume_info` | Current volume level and mute state |
| `mute_toggle` | Toggle mute |
| `send_command(command)` | Send any IRCC command by name |
| `list_available_commands` | List all 40+ supported IRCC commands |
| `list_inputs` | List available HDMI/AV inputs |
| `get_current_input` | Show currently active input |
| `switch_to_hdmi(port)` | Switch to HDMI 1-4 |
| `switch_input(uri)` | Switch to input by URI |
| `list_applications` | List installed TV apps |
| `open_application(uri)` | Launch app by URI |
| `wake_on_lan` | Send Wake-on-LAN packet |

## Supported IRCC Commands

Power, Volume, Channel, Navigation (arrows/confirm), Number keys, Playback controls, HDMI switching, Netflix, Home, Input, Display, Info, Color buttons, and more.

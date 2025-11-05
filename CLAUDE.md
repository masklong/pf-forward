# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

This is a macOS port forwarding management tool that provides a GUI for configuring PF (Packet Filter) to redirect port 80 traffic to port 8090 on localhost. The application is a single Python script using Tkinter for the GUI.

## Architecture

**Single-File Application Structure:**
- `pf-gui.py`: Self-contained Python application with three main sections:
  - System operations (lines 10-89): Functions for managing PF configuration
  - Status checking (lines 31-42): Verifies if forwarding rules are active
  - GUI layer (lines 97-116): Tkinter interface

**PF Configuration Management:**
- Uses anchor-based configuration (`/etc/pf.anchors/redirect80to8090`)
- Modifies main PF config (`/etc/pf.conf`) to include anchor
- NAT rule: `rdr pass on lo0 inet proto tcp from any to any port 80 -> 127.0.0.1 port 8090`

**Key Operations Flow:**
1. Enable: Create anchor file → Update pf.conf → Validate → Load → Enable PF
2. Disable: Remove anchor file → Clean pf.conf → Reload PF
3. Status: Check anchor file existence + verify loaded NAT rules

## Running the Application

```bash
# Run the GUI application (requires sudo privileges)
python3 pf-gui.py
```

The application will prompt for sudo password when performing PF operations.

## Development Commands

```bash
# Check PF syntax without loading
sudo pfctl -nf /etc/pf.conf

# View current NAT rules
sudo pfctl -s nat -a redirect80to8090

# View all PF rules
sudo pfctl -s all

# Test the forwarding
curl -v http://localhost:80
```

## Important Implementation Details

**Sudo Execution Pattern:**
- All PF operations require root privileges
- The `run_cmd()` function handles sudo wrapping and error handling
- User will be prompted for password during operations

**Error Handling:**
- "already enabled" error from `pfctl -e` is expected and suppressed
- All other command failures are surfaced to the user via messageboxes
- Backup of pf.conf is created before modifications (pf.conf.backup)

**State Management:**
- Status is checked by verifying both file existence AND loaded rules
- This dual check prevents false positives from orphaned config files

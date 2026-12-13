# Automated Network Configuration Auditor

A Python CLI network automation tool that retrieves live running configurations from Cisco IOS XE devices via NETCONF over SSH (TCP port 830), audits interface parameters against a standardized YANG (`ietf-interfaces`) baseline, and sends automated discrepancy alerts to a Level 1 Support room via the Cisco Webex Teams REST API.

## Architecture Overview

1. **Source Control and CI/CD Layer:** GitHub feature branching with Pull Request reviews and a Jenkins declarative pipeline (`Jenkinsfile`) executing automated unit tests.
2. **Network Retrieval Layer:** `src/netconf_client.py` connects over SSH port 830 using `ncclient` to retrieve the running XML datastore.
3. **Compliance Validation Layer:** `src/yang_comparator.py` compares parsed live interface attributes against `config/baseline_interfaces.json`.
4. **Alerting Layer:** `src/webex_notifier.py` sends structured markdown discrepancy alerts to Cisco Webex Teams via HTTPS `POST /v1/messages`.

## Project Structure

```text
automated-network-auditor/
├── config/
│   └── baseline_interfaces.json
├── src/
│   ├── __init__.py
│   ├── main.py
│   ├── netconf_client.py
│   ├── webex_notifier.py
│   └── yang_comparator.py
├── tests/
│   ├── __init__.py
│   └── test_auditor.py
├── .env.example
├── .gitignore
├── Jenkinsfile
├── README.md
└── requirements.txt
```

## Prerequisites

- Python 3.9 or higher
- Access to a NETCONF-enabled Cisco IOS XE router (e.g., Cisco DevNet Always-On Catalyst 8000v Sandbox)
- A Cisco Webex Teams Bot token and target Room ID

## Local Setup

1. Clone the repository and enter the project directory:

   ```bash
   git clone [https://github.com/](https://github.com/)<your-username>/automated-network-auditor.git
   cd automated-network-auditor
   ```

2. Create and activate a virtual environment:

   ```bash
   python3 -m venv venv
   source venv/bin/activate
   ```

   _(On Windows PowerShell, activate with `.\venv\Scripts\Activate.ps1`)_

3. Install dependencies:

   ```bash
   pip install -r requirements.txt
   ```

4. Configure environment variables by copying `.env.example` to `.env` and filling in your router and Webex credentials:
   ```bash
   cp .env.example .env
   ```

## Usage

Run the configuration audit from the project root:

```bash
python src/main.py
```

Run the automated unit test suite:

```bash
python -m unittest discover -s tests -v
```

## Contributors

- [@devmigss](https://github.com/devmigss)
- [@noelthegreatestdeveloper](https://github.com/noelthegreatestdeveloper)
- [@josephmatthewarcacics-spec](https://github.com/josephmatthewarcacics-spec)

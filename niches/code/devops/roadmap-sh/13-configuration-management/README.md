# Configuration Management

Source: [roadmap.sh](https://roadmap.sh/projects/configuration-management)

## Exercise definition

Read the [original exercise definition](https://roadmap.sh/projects/configuration-management).

## Solution

I wrote an Ansible playbook with four tagged roles: `base` safely upgrades Ubuntu and installs utilities plus Fail2ban; `nginx` installs and configures the web server; `app` deploys the bundled static-site archive; and `ssh` adds a supplied public key to the inventory user's `authorized_keys`. The playbook targets a disposable Ubuntu container over SSH, so it exercises Linux package and service management without creating a cloud server.

The playbook and role files are in this lab directory. `inventory.ini.example` documents the expected target fields; copy it to `inventory.ini` and set the private-key path for a local run. `site/` is the source fixture for the archive deployed by the app role. `fixtures/lab_authorized_key.pub` is a disposable test public key; no private key is included. Run the complete stack with `ansible-playbook -i inventory.ini setup.yml`; run one role with `--tags app`, for example.

Validation: the syntax check passed. The full playbook passed against a disposable Ubuntu 24.04 container over SSH; Nginx served the bundled page and both Nginx and Fail2ban were installed. The second run changed one item while the safe package upgrade converged, and the third run reported zero changes. The app archive is copied only when its content changes. The stretch goal to deploy directly from GitHub was not attempted.

## Takeaways

## Applications

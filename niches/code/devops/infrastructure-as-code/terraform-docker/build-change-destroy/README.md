# Build, Change, and Destroy Local Infrastructure

Source: [HashiCorp Developer Tutorials](https://developer.hashicorp.com/terraform/tutorials/docker-get-started)

## Exercise definition

Manage a local Docker container through Terraform plans, state, updates, and teardown.

Follow the linked exercise for its requirements. The checks below define what I want to verify in my attempt; extensions are my additions.

## Before starting

Terraform CLI and a Docker engine. Follow the collection’s Build, Change, and Destroy tutorials as one lifecycle; inspect the provider endpoint for the local engine. Keep .terraform/, state, saved plans, and credentials out of public notes.

## Checks

- Capture a create plan and the served HTTP response, then verify a second plan has no changes.
- Change the external port and explain the update or replacement shown by the plan.
- Compare the resource addresses in state before and after the change.
- Review and apply the destroy plan; verify the managed container is absent.

## Solution

[`main.tf`](main.tf) manages a pinned Nginx image and a container named `labs-terraform-nginx`. I initialized and validated the configuration, planned and applied the create, and confirmed the default Nginx page on `localhost:18080`. The no-change plan was empty after creation.

Changing the published port from `18080` to `18081` made Terraform plan a container replacement. After applying it, the container served on port `18081` and the old port no longer responded. The resource addresses stayed `docker_container.nginx` and `docker_image.nginx`; the container ID changed from `d8c06ef2…` to `0f73080a…`. A follow-up plan reported no changes. I reviewed and applied the destroy plan and confirmed the managed container and Terraform state entries were absent.

For Docker Desktop on macOS, set `DOCKER_HOST` to the Docker Desktop socket when running Terraform. Local state, provider files and saved plans are ignored; the provider lock file is kept for reproducible initialization.

## Takeaways

## Applications

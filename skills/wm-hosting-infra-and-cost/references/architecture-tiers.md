# Architecture tiers

## Contents
1. Tier 0: static and CDN
2. Tier 1: static plus serverless and managed data
3. Tier 2: managed app platform
4. Tier 3: virtual servers you operate
5. Tier 4: orchestrated clusters
6. Upgrade triggers and exit plans

## 1. Tier 0: static and CDN

Pre-built files on a CDN or static host. Lowest cost, highest reliability, simplest security. Forms via a form service. Content via Markdown or a CMS rebuilding on change.

## 2. Tier 1: static plus serverless and managed data

Static frontend with serverless functions for forms, auth callbacks, small APIs, and a managed database or backend service. Watch cold starts, per-invocation costs, connection pooling and vendor limits.

## 3. Tier 2: managed app platform

A platform that runs your container or app with a managed database, previews and scaling. Higher fixed cost, less operations work. Good for steady traffic and WebSockets.

## 4. Tier 3: virtual servers you operate

Virtual machines or dedicated servers with your own reverse proxy, database or managed database, backups and monitoring. Lowest cost per unit at scale; you own patching, security and recovery. Use infrastructure-as-code and automated backups.

## 5. Tier 4: orchestrated clusters

Kubernetes or similar across zones or regions. Only for teams that need it. Cost and complexity are high.

## 6. Upgrade triggers and exit plans

| Trigger | Move |
|---|---|
| Forms and dynamic bits needed | Tier 0 to 1 |
| Steady background work, sockets, heavy compute | Tier 1 to 2 |
| Platform bill dominated by always-on usage and traffic is predictable | Tier 2 to 3 |
| Many services, teams and regions with complex scaling | Tier 3 to 4 |

Exit plan: keep infrastructure described in code, use standard formats (SQL dumps, S3-compatible APIs, containers), keep secrets and DNS under your control, and document restore steps.

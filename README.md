<p align="center">
  <img src="assets/svg/hero.svg" width="100%" alt="Himanshu Koshti, Senior Software Engineer @ IntraEdge: Java and Spring Boot developer with 7+ years of experience building scalable backends, next to the platform's ten apps and Kafka listed like kubectl output" />
</p>

<p align="center">
  <b>Himanshu Koshti</b> · Senior Software Engineer @ IntraEdge ·
  <a href="https://github.com/Himanshu-Koshti-lab/platform-docs">Start here: platform-docs</a> ·
  <a href="https://github.com/Himanshu-Koshti-lab/bifrost">Bifrost</a> ·
  <a href="https://github.com/Himanshu-Koshti-lab/red-skull">Red Skull</a> ·
  <a href="https://github.com/Himanshu-Koshti-lab/heimdall">Heimdall</a>
</p>

<p align="center">
  <img src="assets/svg/map.svg" width="100%" alt="Platform map: EDS, ERS and Falcon in product-dev; PGaas, Vault Manager, Heimdall, RPaaS, Red Skull, Hawkeye, Bifrost and Kafka in infra-dev; card swipes flow from EDS through Kafka to Falcon" />
</p>

<p align="center">
  <img src="assets/svg/section-1.svg" width="100%" alt="01 Set up an app: a database, its secrets and a sign-in page" />
</p>
<p align="center">
  <a href="https://github.com/Himanshu-Koshti-lab/PGaas"><img src="assets/svg/card-pgaas.svg" width="32%" alt="PGaas: Postgres as a Service. Register an app and it gets its own database; a sidecar puts the credentials in its Secret." /></a>
  <a href="https://github.com/Himanshu-Koshti-lab/vault-manager"><img src="assets/svg/card-vault-manager.svg" width="32%" alt="Vault Manager: Write-only, encrypted secrets per app and environment. Pods read theirs with their Kubernetes identity, no stored keys." /></a>
  <a href="https://github.com/Himanshu-Koshti-lab/heimdall"><img src="assets/svg/card-heimdall.svg" width="32%" alt="Heimdall: “Sign in with Heimdall”: an OpenID Connect provider with an account chooser, consent per scope and a Playground." /></a>
</p>
<p align="center">
  <a href="https://github.com/Himanshu-Koshti-lab/PGaas/releases/latest"><img src="https://img.shields.io/github/v/release/Himanshu-Koshti-lab/PGaas?label=PGaas&color=0077b6&labelColor=3b4261&style=for-the-badge" alt="Latest PGaas release" /></a>
  <a href="https://github.com/Himanshu-Koshti-lab/vault-manager/releases/latest"><img src="https://img.shields.io/github/v/release/Himanshu-Koshti-lab/vault-manager?label=Vault%20Manager&color=0077b6&labelColor=3b4261&style=for-the-badge" alt="Latest Vault Manager release" /></a>
  <a href="https://github.com/Himanshu-Koshti-lab/heimdall/releases/latest"><img src="https://img.shields.io/github/v/release/Himanshu-Koshti-lab/heimdall?label=Heimdall&color=0077b6&labelColor=3b4261&style=for-the-badge" alt="Latest Heimdall release" /></a>
</p>

<p align="center">
  <img src="assets/svg/section-2.svg" width="100%" alt="02 Ship and watch it: from release approval to the running pods and the Kafka cluster" />
</p>
<p align="center">
  <a href="https://github.com/Himanshu-Koshti-lab/RPaaS"><img src="assets/svg/card-rpaas.svg" width="32%" alt="RPaaS: A page for every release: schedule, rollback plan, test evidence and a ServiceNow change with two approvals." /></a>
  <a href="https://github.com/Himanshu-Koshti-lab/red-skull"><img src="assets/svg/card-red-skull.svg" width="32%" alt="Red Skull: A Kubernetes console on a live dependency map: blast radius, pods, logs, scale, restart and rollback." /></a>
  <a href="https://github.com/Himanshu-Koshti-lab/hawkeye"><img src="assets/svg/card-hawkeye.svg" width="32%" alt="Hawkeye: A Kafka console. Live flow follows records from producers to consumers; Generate Events writes test traffic." /></a>
</p>
<p align="center">
  <a href="https://github.com/Himanshu-Koshti-lab/RPaaS/releases/latest"><img src="https://img.shields.io/github/v/release/Himanshu-Koshti-lab/RPaaS?label=RPaaS&color=0077b6&labelColor=3b4261&style=for-the-badge" alt="Latest RPaaS release" /></a>
  <a href="https://github.com/Himanshu-Koshti-lab/red-skull/releases/latest"><img src="https://img.shields.io/github/v/release/Himanshu-Koshti-lab/red-skull?label=Red%20Skull&color=0077b6&labelColor=3b4261&style=for-the-badge" alt="Latest Red Skull release" /></a>
  <a href="https://github.com/Himanshu-Koshti-lab/hawkeye/releases/latest"><img src="https://img.shields.io/github/v/release/Himanshu-Koshti-lab/hawkeye?label=Hawkeye&color=0077b6&labelColor=3b4261&style=for-the-badge" alt="Latest Hawkeye release" /></a>
</p>

<p align="center">
  <img src="assets/svg/section-3.svg" width="100%" alt="03 Events flow through: a card-swipe pipeline on Kafka" />
</p>
<p align="center">
  <a href="https://github.com/Himanshu-Koshti-lab/event-data-service"><img src="assets/svg/card-eds.svg" width="32%" alt="EDS: Checks every card swipe (Luhn, duplicates, expiry, limits) and publishes the approved ones to Kafka." /></a>
  <a href="https://github.com/Himanshu-Koshti-lab/event-register-service"><img src="assets/svg/card-ers.svg" width="32%" alt="ERS: Apps ask for an event with only the fields they need; an admin approves and the app gets access." /></a>
  <a href="https://github.com/Himanshu-Koshti-lab/falcon"><img src="assets/svg/card-falcon.svg" width="32%" alt="Falcon: Reads the approved swipes, masks card data and shows spending by category, card and merchant. Signs in with Heimdall." /></a>
</p>
<p align="center">
  <a href="https://github.com/Himanshu-Koshti-lab/event-data-service/releases/latest"><img src="https://img.shields.io/github/v/release/Himanshu-Koshti-lab/event-data-service?label=EDS&color=0077b6&labelColor=3b4261&style=for-the-badge" alt="Latest EDS release" /></a>
  <a href="https://github.com/Himanshu-Koshti-lab/event-register-service/releases/latest"><img src="https://img.shields.io/github/v/release/Himanshu-Koshti-lab/event-register-service?label=ERS&color=0077b6&labelColor=3b4261&style=for-the-badge" alt="Latest ERS release" /></a>
  <a href="https://github.com/Himanshu-Koshti-lab/falcon/releases/latest"><img src="https://img.shields.io/github/v/release/Himanshu-Koshti-lab/falcon?label=Falcon&color=0077b6&labelColor=3b4261&style=for-the-badge" alt="Latest Falcon release" /></a>
</p>

<p align="center">
  <img src="assets/svg/section-4.svg" width="100%" alt="04 Find and run it: one page with every app on the cluster, and a console for the Docker engine under it" />
</p>
<p align="center">
  <a href="https://github.com/Himanshu-Koshti-lab/bifrost"><img src="assets/svg/card-bifrost.svg" width="32%" alt="Bifrost: The front door: a card for every app of the suite, with the version and state read live from Kubernetes." /></a>
  <a href="https://github.com/Himanshu-Koshti-lab/vision"><img src="assets/svg/card-vision.svg" width="32%" alt="Vision: A Docker Desktop-style console: compose projects, logs, stats, images, volumes. Also a desktop app on Linux." /></a>
</p>
<p align="center">
  <a href="https://github.com/Himanshu-Koshti-lab/bifrost/releases/latest"><img src="https://img.shields.io/github/v/release/Himanshu-Koshti-lab/bifrost?label=Bifrost&color=0077b6&labelColor=3b4261&style=for-the-badge" alt="Latest Bifrost release" /></a>
  <a href="https://github.com/Himanshu-Koshti-lab/vision/releases/latest"><img src="https://img.shields.io/github/v/release/Himanshu-Koshti-lab/vision?label=Vision&color=0077b6&labelColor=3b4261&style=for-the-badge" alt="Latest Vision release" /></a>
</p>

<p align="center">
  <img src="assets/svg/section-5.svg" width="100%" alt="05 On the desktop: two tools for Omarchy Linux, both listed on its plugin marketplace" />
</p>
<p align="center">
  <a href="https://github.com/Himanshu-Koshti-lab/docktree"><img src="assets/svg/card-docktree.svg" width="32%" alt="Docktree: A treemap of what Docker containers and Kubernetes pods use, with pod port forwards and a bar widget." /></a>
  <a href="https://github.com/Himanshu-Koshti-lab/omarchy-resource-monitor"><img src="assets/svg/card-resource-monitor.svg" width="32%" alt="Resource Monitor: A Task Manager for the Omarchy bar: processes, CPU, memory, GPUs, disks and network, all from the keyboard." /></a>
</p>
<p align="center">
  <a href="https://github.com/Himanshu-Koshti-lab/docktree/releases/latest"><img src="https://img.shields.io/github/v/release/Himanshu-Koshti-lab/docktree?label=Docktree&color=0077b6&labelColor=3b4261&style=for-the-badge" alt="Latest Docktree release" /></a>
  <a href="https://github.com/Himanshu-Koshti-lab/omarchy-resource-monitor/releases/latest"><img src="https://img.shields.io/github/v/release/Himanshu-Koshti-lab/omarchy-resource-monitor?label=Resource%20Monitor&color=0077b6&labelColor=3b4261&style=for-the-badge" alt="Latest Resource Monitor release" /></a>
</p>

<p align="center">
  <img src="assets/svg/stack.svg" width="100%" alt="Built with: Java 25, Spring Boot 4, Node.js; React, TypeScript, Vite, Qt; PostgreSQL, Kafka, Flyway; Kubernetes, Kustomize, Strimzi; Jenkins, Nexus, GitHub Actions; OIDC, ServiceNow, OpenAPI" />
</p>

<p align="center">
  <b>Also in the lab:</b>
  <a href="https://github.com/Himanshu-Koshti-lab/platform-docs">platform-docs</a> (integration guide) ·
  <a href="https://github.com/Himanshu-Koshti-lab/monitoring-infrastructure">monitoring-infrastructure</a> (Prometheus, Grafana &amp; Loki) ·
  <a href="https://github.com/Himanshu-Koshti-lab/ultron">ultron</a> (Jenkins + Nexus delivery lab) ·
  <a href="https://github.com/Himanshu-Koshti-lab/k8s-learning">k8s-learning</a> (Kubernetes notes)
</p>

<details>
<summary><b>Browse all projects as text</b> (mobile &amp; search friendly)</summary>

| Service | Scope | What it does | Stack |
| --- | --- | --- | --- |
| [PGaas](https://github.com/Himanshu-Koshti-lab/PGaas) | `infra-dev` | Postgres as a Service; registers apps, provisions databases, delivers credentials to a Secret via sidecar | Spring Boot 4, React 19, PostgreSQL |
| [Vault Manager](https://github.com/Himanshu-Koshti-lab/vault-manager) | `infra-dev` | Write-only, encrypted secrets per app and environment; pods read theirs with their Kubernetes identity | Spring Security, React 19 |
| [Heimdall](https://github.com/Himanshu-Koshti-lab/heimdall) | `infra-dev` | OpenID Connect identity provider ("Sign in with Heimdall") with account chooser, scope consent, and Playground | Spring Auth Server, OIDC, React 19 |
| [RPaaS](https://github.com/Himanshu-Koshti-lab/RPaaS) | `infra-dev` | Release page with schedule, rollback plan, test evidence, and a ServiceNow RFC with two approvals | Node.js, React, ServiceNow |
| [Red Skull](https://github.com/Himanshu-Koshti-lab/red-skull) | `infra-dev` | Kubernetes console on a live dependency map with blast radius, pods, logs, scale, restart, and rollback | Spring Boot 4, K8s API, React 19 |
| [Hawkeye](https://github.com/Himanshu-Koshti-lab/hawkeye) | `infra-dev` | Kafka console with live record flow and synthetic event generation | Spring Boot 4, Kafka 4, React 19 |
| [EDS](https://github.com/Himanshu-Koshti-lab/event-data-service) | `product-dev` | Validates card swipes (Luhn, duplicates, expiry, limits) and publishes approved events to Kafka | Spring Kafka, PostgreSQL, React 19 |
| [ERS](https://github.com/Himanshu-Koshti-lab/event-register-service) | `product-dev` | Event access registry where apps request specific event fields for admin approval | Spring Boot 4, Spring Kafka |
| [Falcon](https://github.com/Himanshu-Koshti-lab/falcon) | `product-dev` | Consumes approved swipes, masks sensitive fields, and shows spending dashboards (signs in with Heimdall) | Node.js, KafkaJS, OIDC |
| [Bifrost](https://github.com/Himanshu-Koshti-lab/bifrost) | `infra-dev` | Portal listing every app in the suite with live version and status read from Kubernetes | Spring Boot 4, K8s API, React 19 |
| [Vision](https://github.com/Himanshu-Koshti-lab/vision) | `localhost` | Docker Desktop-style console: compose projects, logs, stats, images, volumes, and networks; also a Linux desktop app | Node.js, Docker API, React 19 |
| [Docktree](https://github.com/Himanshu-Koshti-lab/docktree) | desktop | Treemap of what Docker containers and Kubernetes pods use, with pod port forwards and an Omarchy bar widget | C++, Qt Quick |
| [Resource Monitor](https://github.com/Himanshu-Koshti-lab/omarchy-resource-monitor) | desktop | Task Manager for the Omarchy bar: processes, CPU, memory, GPUs, disks, and network | QML, Python |
| [platform-docs](https://github.com/Himanshu-Koshti-lab/platform-docs) | docs | End-to-end guide for onboarding Spring Boot and Node.js apps onto the platform | Markdown, Architecture |
| [monitoring-infrastructure](https://github.com/Himanshu-Koshti-lab/monitoring-infrastructure) | infra | Metrics, logs, and dashboards stack with Java and Node.js guides | Prometheus, Grafana, Loki |
| [ultron](https://github.com/Himanshu-Koshti-lab/ultron) | delivery | Local CI/CD lab: build Spring Boot services, publish JARs and images to Nexus, verify | Jenkins, Nexus, Shell |

</details>

<p align="center">
  <img src="https://streak-stats.demolab.com/?user=Himanshu-Koshti-lab&theme=default&background=F6F8FB&ring=0077B6&fire=0077B6&currStreakNum=1F2335&sideNums=1F2335&currStreakLabel=0077B6&sideLabels=3B4261&dates=5A6380&stroke=D0D7E2&border=D0D7E2" alt="GitHub streak" />
</p>

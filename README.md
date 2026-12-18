<p align="center">
  <img src="assets/svg/hero.svg" width="100%" alt="Senior Software Engineer @ IntraEdge: Java and Spring Boot developer with 7+ years of experience building scalable backends, next to the platform's ten services listed like kubectl output" />
</p>

👋 **Senior Software Engineer @ IntraEdge**: a Java & Spring Boot developer with 7+ years of experience building scalable backends.

On the side I build and run an internal developer platform end to end on a local **Kubernetes (kind)** cluster. Apps get their database from **PGaas**, their secrets from **Vault Manager**, and sign people in with **Heimdall** (OpenID Connect). They ship through **RPaaS** and are watched in **Red Skull**. **Kafka** runs in the cluster too (Strimzi), with **Hawkeye** showing what happens inside it, and a card-swipe event pipeline (**EDS · ERS · Falcon**) runs on top of it all.

<p align="center">
  <img src="assets/svg/map.svg" width="100%" alt="Platform map: EDS, ERS and Falcon in product-dev; PGaas, Vault Manager, Heimdall, RPaaS, Red Skull, Hawkeye and Kafka in infra-dev; card swipes flow from EDS through Kafka to Falcon" />
</p>

<p align="center"><img src="assets/svg/section-1.svg" width="100%" alt="01 Set up an app: a database, its secrets and a sign-in page" /></p>
<p align="center">
  <a href="https://github.com/Himanshu-Koshti-lab/PGaas"><img src="assets/svg/card-pgaas.svg" width="32%" alt="PGaas: Postgres as a Service. Register an app and it gets its own database; a sidecar puts the credentials in its Secret." /></a>
  <a href="https://github.com/Himanshu-Koshti-lab/vault-manager"><img src="assets/svg/card-vault-manager.svg" width="32%" alt="Vault Manager: Write-only, encrypted secrets per app and environment, read at startup with credentials scoped to that app." /></a>
  <a href="https://github.com/Himanshu-Koshti-lab/heimdall"><img src="assets/svg/card-heimdall.svg" width="32%" alt="Heimdall: “Sign in with Heimdall”: an OpenID Connect provider with an account chooser, consent per scope and a Playground." /></a>
</p>
<p align="center">
  <a href="https://github.com/Himanshu-Koshti-lab/PGaas/releases/latest"><img src="https://img.shields.io/github/v/release/Himanshu-Koshti-lab/PGaas?label=PGaas&color=1a1b26&labelColor=2f3549&style=for-the-badge" alt="Latest PGaas release" /></a>
  <a href="https://github.com/Himanshu-Koshti-lab/vault-manager/releases/latest"><img src="https://img.shields.io/github/v/release/Himanshu-Koshti-lab/vault-manager?label=Vault%20Manager&color=1a1b26&labelColor=2f3549&style=for-the-badge" alt="Latest Vault Manager release" /></a>
  <a href="https://github.com/Himanshu-Koshti-lab/heimdall/releases/latest"><img src="https://img.shields.io/github/v/release/Himanshu-Koshti-lab/heimdall?label=Heimdall&color=1a1b26&labelColor=2f3549&style=for-the-badge" alt="Latest Heimdall release" /></a>
</p>

<p align="center"><img src="assets/svg/section-2.svg" width="100%" alt="02 Ship and watch it: from release approval to the running pods and the Kafka cluster" /></p>
<p align="center">
  <a href="https://github.com/Himanshu-Koshti-lab/RPaaS"><img src="assets/svg/card-rpaas.svg" width="32%" alt="RPaaS: A page for every release: schedule, rollback plan, test evidence and a ServiceNow change with two approvals." /></a>
  <a href="https://github.com/Himanshu-Koshti-lab/red-skull"><img src="assets/svg/card-red-skull.svg" width="32%" alt="Red Skull: A Kubernetes console: apps, pods, live logs, scale and restart, a graph and a dependency map with blast radius." /></a>
  <a href="https://github.com/Himanshu-Koshti-lab/hawkeye"><img src="assets/svg/card-hawkeye.svg" width="32%" alt="Hawkeye: A Kafka console. Live flow follows records from producers to consumers; Generate Events writes test traffic." /></a>
</p>
<p align="center">
  <a href="https://github.com/Himanshu-Koshti-lab/RPaaS/releases/latest"><img src="https://img.shields.io/github/v/release/Himanshu-Koshti-lab/RPaaS?label=RPaaS&color=1a1b26&labelColor=2f3549&style=for-the-badge" alt="Latest RPaaS release" /></a>
  <a href="https://github.com/Himanshu-Koshti-lab/red-skull/releases/latest"><img src="https://img.shields.io/github/v/release/Himanshu-Koshti-lab/red-skull?label=Red%20Skull&color=1a1b26&labelColor=2f3549&style=for-the-badge" alt="Latest Red Skull release" /></a>
  <a href="https://github.com/Himanshu-Koshti-lab/hawkeye/releases/latest"><img src="https://img.shields.io/github/v/release/Himanshu-Koshti-lab/hawkeye?label=Hawkeye&color=1a1b26&labelColor=2f3549&style=for-the-badge" alt="Latest Hawkeye release" /></a>
</p>

<p align="center"><img src="assets/svg/section-3.svg" width="100%" alt="03 Events flow through: a card-swipe pipeline on Kafka" /></p>
<p align="center">
  <a href="https://github.com/Himanshu-Koshti-lab/event-data-service"><img src="assets/svg/card-eds.svg" width="32%" alt="EDS: Checks every card swipe (Luhn, duplicates, expiry, limits) and publishes the approved ones to Kafka." /></a>
  <a href="https://github.com/Himanshu-Koshti-lab/event-register-service"><img src="assets/svg/card-ers.svg" width="32%" alt="ERS: Apps ask for an event with only the fields they need; an admin approves and the app gets access." /></a>
  <a href="https://github.com/Himanshu-Koshti-lab/falcon"><img src="assets/svg/card-falcon.svg" width="32%" alt="Falcon: Reads the approved swipes, masks card data and shows spending by category. Signs people in with Heimdall." /></a>
</p>
<p align="center">
  <a href="https://github.com/Himanshu-Koshti-lab/event-data-service/releases/latest"><img src="https://img.shields.io/github/v/release/Himanshu-Koshti-lab/event-data-service?label=EDS&color=1a1b26&labelColor=2f3549&style=for-the-badge" alt="Latest EDS release" /></a>
  <a href="https://github.com/Himanshu-Koshti-lab/event-register-service/releases/latest"><img src="https://img.shields.io/github/v/release/Himanshu-Koshti-lab/event-register-service?label=ERS&color=1a1b26&labelColor=2f3549&style=for-the-badge" alt="Latest ERS release" /></a>
  <a href="https://github.com/Himanshu-Koshti-lab/falcon/releases/latest"><img src="https://img.shields.io/github/v/release/Himanshu-Koshti-lab/falcon?label=Falcon&color=1a1b26&labelColor=2f3549&style=for-the-badge" alt="Latest Falcon release" /></a>
</p>

<p align="center"><img src="assets/svg/section-4.svg" width="100%" alt="04 More tools" /></p>
<p align="center">
  <a href="https://github.com/Himanshu-Koshti-lab/ultron"><img src="assets/svg/tool-ultron.svg" width="24%" alt="Ultron: builds a service, publishes JAR + image to Nexus" /></a>
  <a href="https://github.com/Himanshu-Koshti-lab/k8s-learning"><img src="assets/svg/tool-k8s-learning.svg" width="24%" alt="k8s-learning: hands-on Kubernetes notes with diagrams" /></a>
  <a href="https://github.com/Himanshu-Koshti-lab/docker-image-cert-scanner"><img src="assets/svg/tool-docker-image-cert-scanner.svg" width="24%" alt="cert-scanner: finds X.509 certificates inside Docker images" /></a>
  <a href="https://github.com/Himanshu-Koshti-lab/c-sysinfo-fetch"><img src="assets/svg/tool-c-sysinfo-fetch.svg" width="24%" alt="c-sysinfo-fetch: a small neofetch-style system info tool" /></a>
</p>

<p align="center">
  <img src="assets/svg/stack.svg" width="100%" alt="Tech stack. Delivery: Jenkins, Nexus, GitHub Actions. Frontend: React, TypeScript, Vite. Backend: Java 21–25, Spring Boot 3.5/4, Spring Security, Spring Authorization Server, Node.js. Data: PostgreSQL 17, Kafka 4, Flyway, Testcontainers. Platform: Kubernetes on kind, Kustomize, Strimzi, sidecars, RBAC. Integrations: ServiceNow, Kubernetes API, OpenID Connect, OpenAPI." />
</p>

<p align="center">
  <img src="https://streak-stats.demolab.com/?user=himanshu-koshti-lab&theme=tokyonight&hide_border=true" alt="GitHub streak" />
</p>

<p align="center">
  <img src="assets/svg/footer.svg" width="100%" alt="All ten services running on kind" />
</p>

<sub>The panels are SVGs drawn by <code>scripts/render_svgs.py</code>: edit it and run <code>python3 scripts/render_svgs.py</code> to redraw them.</sub>

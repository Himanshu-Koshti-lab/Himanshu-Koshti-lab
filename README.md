<p align="center">
  <img src="assets/banner.svg" width="100%" alt="Internal Developer Platform: databases, secrets, sign-in, releases, Kubernetes and Kafka, built and run end to end on kind" />
</p>

<p align="center">
  <img src="https://img.shields.io/badge/Kubernetes-kind-326CE5?logo=kubernetes&logoColor=white" alt="Kubernetes on kind" />
  <img src="https://img.shields.io/badge/namespaces-infra--dev%20·%20product--dev-7aa2f7" alt="Namespaces: infra-dev and product-dev" />
  <img src="https://img.shields.io/badge/Java-25-ED8B00?logo=openjdk&logoColor=white" alt="Java 25" />
  <img src="https://img.shields.io/badge/Spring%20Boot-4-6DB33F?logo=springboot&logoColor=white" alt="Spring Boot 4" />
  <img src="https://img.shields.io/badge/React-19-61DAFB?logo=react&logoColor=black" alt="React 19" />
  <img src="https://img.shields.io/badge/PostgreSQL-17-4169E1?logo=postgresql&logoColor=white" alt="PostgreSQL 17" />
  <img src="https://img.shields.io/badge/Apache%20Kafka-4-231F20?logo=apachekafka&logoColor=white" alt="Apache Kafka 4" />
</p>

An internal developer platform I built and run end to end on a local **Kubernetes (kind)** cluster: apps get their database from **PGaas**, their secrets from **Vault Manager**, sign people in with **Heimdall** (OpenID Connect), ship through **RPaaS** and are watched in **Red Skull**. **Kafka** runs in the cluster too (Strimzi), with **Hawkeye** showing what happens inside it, and a card-swipe event pipeline (**EDS · ERS · Falcon**) runs on top of it all.

## 🗺️ How it fits together

```mermaid
flowchart TB
  subgraph product["product-dev"]
    direction LR
    eds["💳 EDS<br/>validate swipes"]
    ers["📝 ERS<br/>event access"]
    falcon["🦅 Falcon<br/>consumer app"]
  end
  subgraph infra["infra-dev"]
    direction LR
    pgaas["🐘 PGaas<br/>database"]
    vault["🔐 Vault Manager<br/>secrets"]
    rpaas["🚢 RPaaS<br/>release + RFC"]
    skull["💀 Red Skull<br/>pods, logs, scale"]
    heimdall["🛡️ Heimdall<br/>sign-in, OIDC"]
    hawk["🎯 Hawkeye<br/>topics, lag, live flow"] --> kafka[("Kafka · Strimzi<br/>3 brokers, KRaft")]
  end
  eds -- "approved swipes" --> kafka
  kafka -- "card-swipes-approved" --> falcon
  eds & falcon -. "may publish / may read" .-> ers
  falcon -. "Sign in with Heimdall" .-> heimdall
  heimdall -- "database" --> pgaas
  product --> pgaas
  skull -.-> product
```

Each app lives in `product-dev` and reaches the platform services in `infra-dev`; every app, Heimdall included, gets its database from PGaas through a pgaas-agent sidecar, apps like Falcon sign people in with Heimdall over OpenID Connect, and NetworkPolicies, quotas and limits are set per namespace.

## 🚀 Projects

Read it in the order an app meets the platform: it gets set up, it ships and is watched, and then real events flow through it. Click any screenshot to open the project.

<table>
  <tr>
    <td colspan="3"><h3>1 · Set up an app</h3><sub>A database, its secrets and a sign-in page, without writing setup code</sub></td>
  </tr>
  <tr>
    <td width="33%" valign="top">
      <h3>🐘 <a href="https://github.com/Himanshu-Koshti-lab/PGaas">PGaas</a> <a href="https://github.com/Himanshu-Koshti-lab/PGaas/releases/latest"><img src="https://img.shields.io/github/v/release/Himanshu-Koshti-lab/PGaas?label=&color=30363d&style=flat-square" alt="Latest PGaas release" /></a></h3>
      <a href="https://github.com/Himanshu-Koshti-lab/PGaas"><img src="assets/projects/pgaas.png" alt="PGaas console: a PostgreSQL server and the per-app databases it manages" /></a>
      <p>Postgres as a Service. Register an app and it gets its own database; a sidecar drops the credentials into its Kubernetes Secret.</p>
      <sub>Spring Boot 4 · React 19 · PostgreSQL <br/>📸 <a href="https://github.com/Himanshu-Koshti-lab/PGaas/blob/main/docs/screenshots.md">11 screenshots</a></sub>
    </td>
    <td width="33%" valign="top">
      <h3>🔐 <a href="https://github.com/Himanshu-Koshti-lab/vault-manager">Vault Manager</a> <a href="https://github.com/Himanshu-Koshti-lab/vault-manager/releases/latest"><img src="https://img.shields.io/github/v/release/Himanshu-Koshti-lab/vault-manager?label=&color=30363d&style=flat-square" alt="Latest vault-manager release" /></a></h3>
      <a href="https://github.com/Himanshu-Koshti-lab/vault-manager"><img src="assets/projects/vault-manager.png" alt="Vault Manager 2.2 application page for payment-service: environment switch, Secrets, Credentials and Connect tabs, write-only secrets and a danger zone" /></a>
      <p>Write-only, encrypted secrets per app and environment. The app reads them at startup with credentials scoped to itself; deleting anything asks first.</p>
      <sub>Spring Boot · Spring Security · React 19 <br/>📸 <a href="https://github.com/Himanshu-Koshti-lab/vault-manager/blob/main/docs/screenshots.md">14 screenshots</a></sub>
    </td>
    <td width="33%" valign="top">
      <h3>🛡️ <a href="https://github.com/Himanshu-Koshti-lab/heimdall">Heimdall</a> <a href="https://github.com/Himanshu-Koshti-lab/heimdall/releases/latest"><img src="https://img.shields.io/github/v/release/Himanshu-Koshti-lab/heimdall?label=&color=30363d&style=flat-square" alt="Latest heimdall release" /></a></h3>
      <a href="https://github.com/Himanshu-Koshti-lab/heimdall"><img src="assets/projects/heimdall.png" alt="Heimdall consent page: Heimdall Playground wants to access your Heimdall account" /></a>
      <p>“Sign in with Heimdall”, like “Sign in with Google”: an OpenID Connect provider with an account chooser, consent per scope and a Playground.</p>
      <sub>Spring Authorization Server · React 19 <br/>📸 <a href="https://github.com/Himanshu-Koshti-lab/heimdall#screenshots">13 screenshots</a></sub>
    </td>
  </tr>
  <tr>
    <td colspan="3"><h3>2 · Ship and watch it</h3><sub>From release approval to the running pods and the Kafka cluster</sub></td>
  </tr>
  <tr>
    <td width="33%" valign="top">
      <h3>🚢 <a href="https://github.com/Himanshu-Koshti-lab/RPaaS">RPaaS</a> <a href="https://github.com/Himanshu-Koshti-lab/RPaaS/releases/latest"><img src="https://img.shields.io/github/v/release/Himanshu-Koshti-lab/RPaaS?label=&color=30363d&style=flat-square" alt="Latest RPaaS release" /></a></h3>
      <a href="https://github.com/Himanshu-Koshti-lab/RPaaS"><img src="assets/projects/rpaas.png" alt="RPaaS releases dashboard: releases waiting for approval and their progress" /></a>
      <p>A page for every release: schedule, rollback plan, test evidence and a ServiceNow change that needs two approvals.</p>
      <sub>Node.js · React · ServiceNow API <br/>📸 <a href="https://github.com/Himanshu-Koshti-lab/RPaaS/blob/main/docs/screenshots.md">11 screenshots</a></sub>
    </td>
    <td width="33%" valign="top">
      <h3>💀 <a href="https://github.com/Himanshu-Koshti-lab/red-skull">Red Skull</a> <a href="https://github.com/Himanshu-Koshti-lab/red-skull/releases/latest"><img src="https://img.shields.io/github/v/release/Himanshu-Koshti-lab/red-skull?label=&color=30363d&style=flat-square" alt="Latest red-skull release" /></a></h3>
      <a href="https://github.com/Himanshu-Koshti-lab/red-skull"><img src="assets/projects/red-skull.png" alt="Red Skull graph view: apps as health rings with the connections between them" /></a>
      <p>A Kubernetes console: apps, pods, live logs, scale and restart, and a graph of how the apps connect.</p>
      <sub>Spring Boot 4 · Kubernetes API · React 19 <br/>📸 <a href="https://github.com/Himanshu-Koshti-lab/red-skull/blob/main/docs/screenshots.md">42 screenshots</a></sub>
    </td>
    <td width="33%" valign="top">
      <h3>🎯 <a href="https://github.com/Himanshu-Koshti-lab/hawkeye">Hawkeye</a> <a href="https://github.com/Himanshu-Koshti-lab/hawkeye/releases/latest"><img src="https://img.shields.io/github/v/release/Himanshu-Koshti-lab/hawkeye?label=&color=30363d&style=flat-square" alt="Latest hawkeye release" /></a></h3>
      <a href="https://github.com/Himanshu-Koshti-lab/hawkeye"><img src="assets/projects/hawkeye.png" alt="Hawkeye Live flow: producers, three brokers and the consumer groups" /></a>
      <p>A Kafka console. Live flow follows records from producers through the brokers to each consumer, from real offsets.</p>
      <sub>Spring Boot 4 · Kafka 4 (KRaft) · React 19 <br/>📸 <a href="https://github.com/Himanshu-Koshti-lab/hawkeye/blob/main/docs/screenshots.md">26 screenshots</a></sub>
    </td>
  </tr>
  <tr>
    <td colspan="3"><h3>3 · Events flow through</h3><sub>A card-swipe pipeline on Kafka: validate the swipe, grant access, use what was approved</sub></td>
  </tr>
  <tr>
    <td width="33%" valign="top">
      <h3>💳 <a href="https://github.com/Himanshu-Koshti-lab/event-data-service">EDS</a> <sub>Event Data</sub> <a href="https://github.com/Himanshu-Koshti-lab/event-data-service/releases/latest"><img src="https://img.shields.io/github/v/release/Himanshu-Koshti-lab/event-data-service?label=&color=30363d&style=flat-square" alt="Latest event-data-service release" /></a></h3>
      <a href="https://github.com/Himanshu-Koshti-lab/event-data-service"><img src="assets/projects/eds.png" alt="EDS dashboard: swipes over time, approved and rejected counts and rejection reasons" /></a>
      <p>Checks every card swipe (Luhn, duplicates, expiry, limits) and publishes the approved ones to Kafka.</p>
      <sub>Spring Boot 4 · Spring Kafka · PostgreSQL <br/>📸 <a href="https://github.com/Himanshu-Koshti-lab/event-data-service/blob/main/docs/screenshots.md">10 screenshots</a></sub>
    </td>
    <td width="33%" valign="top">
      <h3>📝 <a href="https://github.com/Himanshu-Koshti-lab/event-register-service">ERS</a> <sub>Event Register</sub> <a href="https://github.com/Himanshu-Koshti-lab/event-register-service/releases/latest"><img src="https://img.shields.io/github/v/release/Himanshu-Koshti-lab/event-register-service?label=&color=30363d&style=flat-square" alt="Latest event-register-service release" /></a></h3>
      <a href="https://github.com/Himanshu-Koshti-lab/event-register-service"><img src="assets/projects/ers.png" alt="ERS requests page: EDS and Falcon registered for card-swipe-approved" /></a>
      <p>Apps ask for an event with only the fields they need; an admin approves and the app gets access.</p>
      <sub>Spring Boot 4 · Spring Kafka · React 19 <br/>📸 <a href="https://github.com/Himanshu-Koshti-lab/event-register-service/blob/main/docs/screenshots.md">11 screenshots</a></sub>
    </td>
    <td width="33%" valign="top">
      <h3>🦅 <a href="https://github.com/Himanshu-Koshti-lab/falcon">Falcon</a> <a href="https://github.com/Himanshu-Koshti-lab/falcon/releases/latest"><img src="https://img.shields.io/github/v/release/Himanshu-Koshti-lab/falcon?label=&color=30363d&style=flat-square" alt="Latest falcon release" /></a></h3>
      <a href="https://github.com/Himanshu-Koshti-lab/falcon"><img src="assets/projects/falcon.png" alt="Falcon Spending view: spend per month by category" /></a>
      <p>Reads the approved swipes, masks card data and shows spending by category. Signs people in with Heimdall.</p>
      <sub>Node.js · KafkaJS · OpenID Connect <br/>📸 <a href="https://github.com/Himanshu-Koshti-lab/falcon/blob/main/docs/screenshots.md">9 screenshots</a></sub>
    </td>
  </tr>
  <tr>
    <td colspan="3" valign="top">
      <h3>🧰 More tools</h3>
      <ul>
        <li><b><a href="https://github.com/Himanshu-Koshti-lab/ultron">Ultron</a></b>: builds a Spring Boot service and publishes its JAR and image to Nexus, from a terminal or Jenkins. <i>Jenkins · Nexus · Docker</i></li>
        <li><b><a href="https://github.com/Himanshu-Koshti-lab/k8s-learning">k8s-learning</a></b>: hands-on Kubernetes notes with diagrams. <i>Kubernetes · kind · Kustomize</i></li>
        <li><b><a href="https://github.com/Himanshu-Koshti-lab/docker-image-cert-scanner">docker-image-cert-scanner</a></b>: finds X.509 certificates inside Docker images. <i>GitHub Actions · OpenSSL</i></li>
        <li><b><a href="https://github.com/Himanshu-Koshti-lab/c-sysinfo-fetch">c-sysinfo-fetch</a></b>: a small neofetch-style system info tool. <i>C · Linux</i></li>
      </ul>
    </td>
  </tr>
</table>

## 🧩 Tech stack across these projects

| Layer | What I used |
|:--|:--|
| **Backend** | Java 21–25, Spring Boot 3.5 / 4, Spring Security, Spring Authorization Server (OAuth 2.1 / OIDC), Spring Data JPA, Actuator · Node.js + Express |
| **Frontend** | React 18/19, TypeScript, Vite, TanStack Query, plain HTML/CSS/JS dashboards, dark & light themes |
| **Data** | PostgreSQL 17 (provisioned per app by PGaas), Apache Kafka 4 (KRaft, Strimzi on kind), Flyway, H2 for tests/offline, HikariCP, Testcontainers |
| **Platform** | Docker & Docker Compose, Kubernetes on kind, Kustomize overlays, infra/product namespaces, native sidecars, RBAC, Secrets |
| **Delivery** | Jenkins pipelines, Sonatype Nexus (Maven + Docker registry), GitHub Actions, release PRs & changelogs |
| **Integrations** | ServiceNow Change (RFC) API, Kubernetes API, Swagger / OpenAPI |

---

## 📊 GitHub Stats

<p align="center">
  <img src="https://streak-stats.demolab.com/?user=himanshu-koshti-lab&theme=tokyonight&hide_border=true" alt="GitHub streak" />
</p>




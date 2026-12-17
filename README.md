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
  product --> pgaas
  skull -.-> product
```

Each app lives in `product-dev` and reaches the platform services in `infra-dev`; every app gets its database from PGaas through a pgaas-agent sidecar, and NetworkPolicies, quotas and limits are set per namespace.

### 🧭 See it in motion

<p align="center">
  <a href="https://github.com/Himanshu-Koshti-lab/platform-docs/tree/main/site"><img src="assets/projects/platform-architecture.png" width="85%" alt="Platform Docs landing page: an animated architecture map of PGaas, Vault Manager and RPaaS around orders-service, with a timeline of 17 steps" /></a>
</p>

The [platform-docs](https://github.com/Himanshu-Koshti-lab/platform-docs) landing page follows `orders-service` through the platform in one animated map:
**PGaas provisioning → Vault startup → API request → Production release**, with a timeline of 17 steps you can jump through. <sub>Plain HTML, CSS and SVG · <a href="https://github.com/Himanshu-Koshti-lab/platform-docs/tree/main/site">source</a> · 📸 <a href="https://github.com/Himanshu-Koshti-lab/platform-docs/blob/main/site/screenshots.md">screenshots</a></sub>

## 🚀 Projects

<table>
  <tr>
    <td colspan="2"><h3>🏗️ Platform services</h3><sub>What an app gets without writing any setup code</sub></td>
  </tr>
  <tr>
    <td width="50%" valign="top">
      <h3>🐘 <a href="https://github.com/Himanshu-Koshti-lab/PGaas">PGaas</a></h3>
      <a href="https://github.com/Himanshu-Koshti-lab/PGaas"><img src="assets/projects/pgaas.png" alt="PGaas console: server header with connections, size and cache hit, and a table of the per-app databases it manages" /></a>
      <p>Postgres as a Service: watches PostgreSQL servers (databases, pools, sessions, tables) and creates a database per app from a registry. A pgaas-agent sidecar delivers the credentials into the app’s Kubernetes Secret.</p>
      <p><b>Stack:</b> Java 25 · Spring Boot 4 · React 19 · TypeScript · Vite · PostgreSQL · Testcontainers · Kubernetes</p>
      <p>📸 <a href="https://github.com/Himanshu-Koshti-lab/PGaas/blob/main/docs/screenshots.md">All 10 screenshots</a></p>
    </td>
    <td width="50%" valign="top">
      <h3>🔐 <a href="https://github.com/Himanshu-Koshti-lab/vault-manager">Vault Manager</a></h3>
      <a href="https://github.com/Himanshu-Koshti-lab/vault-manager"><img src="assets/projects/vault-manager.png" alt="Vault Manager application page for order-service: write-only secrets, client credentials and a curl example" /></a>
      <p>A small secrets vault: write-only, encrypted key/value secrets per application and environment, client credentials scoped to one app and environment, and an audit log.</p>
      <p><b>Stack:</b> Java 21 · Spring Boot · Spring Security · React 19 · Vite · PostgreSQL · Docker · Kubernetes</p>
      <p>📸 <a href="https://github.com/Himanshu-Koshti-lab/vault-manager/blob/main/docs/screenshots.md">All 6 screenshots</a></p>
    </td>
  </tr>
  <tr>
    <td colspan="2" valign="top">
      <h3>🛡️ <a href="https://github.com/Himanshu-Koshti-lab/heimdall">Heimdall</a></h3>
      <p align="center"><a href="https://github.com/Himanshu-Koshti-lab/heimdall"><img src="assets/projects/heimdall.png" width="60%" alt="Heimdall consent page: Heimdall Playground wants to access your Heimdall account, with one checkbox per scope" /></a></p>
      <p>An OpenID Connect identity provider: apps put a <b>“Sign in with Heimdall”</b> button on their login page, the way apps offer “Sign in with Google”, and never see the password. OAuth 2.1 with PKCE, refresh token rotation, client credentials, discovery and JWKS; a Google-like account chooser, a consent page per scope and Connected apps to take access back. Developers register their own apps and get a client id and a secret shown once; a Playground runs the whole round trip in the browser.</p>
      <p><b>Stack:</b> Java 25 · Spring Boot 4.2 · Spring Authorization Server (Spring Security 7) · React 19 · TypeScript · Vite · PostgreSQL (PGaas) · Testcontainers · Kubernetes</p>
      <p>📸 <a href="https://github.com/Himanshu-Koshti-lab/heimdall#screenshots">All 12 screenshots</a></p>
    </td>
  </tr>
  <tr>
    <td colspan="2"><h3>🚢 Ship and operate</h3><sub>From release approval to the running pods</sub></td>
  </tr>
  <tr>
    <td width="50%" valign="top">
      <h3>🚢 <a href="https://github.com/Himanshu-Koshti-lab/RPaaS">RPaaS</a></h3>
      <a href="https://github.com/Himanshu-Koshti-lab/RPaaS"><img src="assets/projects/rpaas.png" alt="RPaaS releases dashboard" /></a>
      <p>Release Page as a Service: every release gets its own page with schedule, rollback plan, DEV/QA evidence and a ServiceNow RFC that needs two approvals.</p>
      <p><b>Stack:</b> Node.js · Express · React · TypeScript · TanStack Query · Vite · PostgreSQL · ServiceNow API · Docker</p>
      <p>📸 <a href="https://github.com/Himanshu-Koshti-lab/RPaaS/blob/main/docs/screenshots.md">All 11 screenshots</a></p>
    </td>
    <td width="50%" valign="top">
      <h3>💀 <a href="https://github.com/Himanshu-Koshti-lab/red-skull">Red Skull</a></h3>
      <a href="https://github.com/Himanshu-Koshti-lab/red-skull"><img src="assets/projects/red-skull.png" alt="Red Skull graph view: infra-dev and product-dev apps as health rings, with dashed lines for the connections between them" /></a>
      <p>A Kubernetes console: namespaces, apps, pods, live logs and env vars, with scale and restart for admins. The graph shows each namespace’s apps as health rings and draws the connections between them.</p>
      <p><b>Stack:</b> Java 25 · Spring Boot 4 · Kubernetes API · React 19 · TypeScript · Vite · PostgreSQL · RBAC</p>
      <p>📸 <a href="https://github.com/Himanshu-Koshti-lab/red-skull/blob/main/docs/screenshots.md">All 41 screenshots</a></p>
    </td>
  </tr>
  <tr>
    <td colspan="2"><h3>📡 Kafka and event services</h3><sub>A card-swipe chain on Kafka: validate, grant access, consume what was approved, and a console to see inside it</sub></td>
  </tr>
  <tr>
    <td width="50%" valign="top">
      <h3>💳 <a href="https://github.com/Himanshu-Koshti-lab/event-data-service">Event Data Service</a> <sub>EDS</sub></h3>
      <a href="https://github.com/Himanshu-Koshti-lab/event-data-service"><img src="assets/projects/eds.png" alt="EDS dashboard: swipes over time, approved and rejected counts, rejections by reason, the latest rejections and the card-swipes-approved publisher in the status bar" /></a>
      <p>Checks every card swipe from Kafka (Luhn, duplicates, card status, expiry, limits) and stores the result with its reason, then publishes every approved swipe to <code>card-swipes-approved</code>. Card numbers are kept only as a hash and the last 4 digits, and a database outage pauses it instead of losing swipes.</p>
      <p><b>Stack:</b> Java 25 · Spring Boot 4 · Spring Kafka · Flyway · React 19 · TypeScript · Vite · PostgreSQL (PGaas)</p>
      <p>📸 <a href="https://github.com/Himanshu-Koshti-lab/event-data-service/blob/main/docs/screenshots.md">All 9 screenshots</a></p>
    </td>
    <td width="50%" valign="top">
      <h3>📝 <a href="https://github.com/Himanshu-Koshti-lab/event-register-service">Event Register Service</a> <sub>ERS</sub></h3>
      <a href="https://github.com/Himanshu-Koshti-lab/event-register-service"><img src="assets/projects/ers.png" alt="ERS requests page: EDS and Falcon registered for card-swipe-approved through Kafka direct, with Falcon’s fields, consumer group, lag and last check-in" /></a>
      <p>Apps ask to produce or consume a version of an event with only the fields they need. An admin approves and the app gets a key. ERS either hands out records cut down to those fields, or grants Kafka direct access that apps check once a minute, never per event.</p>
      <p><b>Stack:</b> Java 25 · Spring Boot 4 · Spring Kafka · React 19 · TypeScript · Vite · PostgreSQL (PGaas)</p>
      <p>📸 <a href="https://github.com/Himanshu-Koshti-lab/event-register-service/blob/main/docs/screenshots.md">All 10 screenshots</a></p>
    </td>
  </tr>
  <tr>
    <td width="50%" valign="top">
      <h3>🦅 <a href="https://github.com/Himanshu-Koshti-lab/falcon">Falcon</a></h3>
      <a href="https://github.com/Himanshu-Koshti-lab/falcon"><img src="assets/projects/falcon.png" alt="Falcon Spending view: spend per month stacked by category over 12 months, with a tooltip for November and each category's share" /></a>
      <p>A small consumer app: reads approved swipes straight from Kafka with the access ERS granted, masks the sensitive fields and stores each swipe once in its own PGaas database, committing only after it is stored. A Spending view breaks spend down by category per month or quarter. People sign in with a password or <b>with Heimdall</b>, as viewer or admin.</p>
      <p><b>Stack:</b> Node.js · Express 5 · KafkaJS · OpenID Connect · React 19 · TypeScript · Vite · PostgreSQL (PGaas)</p>
      <p>📸 <a href="https://github.com/Himanshu-Koshti-lab/falcon/blob/main/docs/screenshots.md">All 8 screenshots</a></p>
    </td>
    <td width="50%" valign="top">
      <h3>🎯 <a href="https://github.com/Himanshu-Koshti-lab/hawkeye">Hawkeye</a></h3>
      <a href="https://github.com/Himanshu-Koshti-lab/hawkeye"><img src="assets/projects/hawkeye.png" alt="Hawkeye Live flow for card-swipes: producers, three brokers with partition leaders and followers, and the eds and Falcon consumer groups" /></a>
      <p>A Kafka console for clusters, brokers, topics, messages and consumer groups. Live flow follows records from producers through partition leaders and followers to each group member, driven by real offsets.</p>
      <p><b>Stack:</b> Java 25 · Spring Boot 4 · Apache Kafka 4 (KRaft) · React 19 · TypeScript · Vite · Testcontainers · Docker Compose</p>
      <p>📸 <a href="https://github.com/Himanshu-Koshti-lab/hawkeye/blob/main/docs/screenshots.md">All 25 screenshots</a></p>
    </td>
  </tr>
  <tr>
    <td colspan="2" valign="top">
      <h3>🧰 More tools</h3>
      <ul>
        <li><b><a href="https://github.com/Himanshu-Koshti-lab/ultron">Ultron</a></b>: local delivery lab that builds a Spring Boot service and publishes its JAR and image to Nexus, from a terminal or Jenkins. <i>Jenkins · Nexus · Docker · Maven</i> · 📸 <a href="https://github.com/Himanshu-Koshti-lab/ultron/blob/main/docs/screenshots.md">screenshots</a></li>
        <li><b><a href="https://github.com/Himanshu-Koshti-lab/k8s-learning">k8s-learning</a></b>: hands-on Kubernetes notes with diagrams. <i>Kubernetes · kind · Kustomize</i></li>
        <li><b><a href="https://github.com/Himanshu-Koshti-lab/docker-image-cert-scanner">docker-image-cert-scanner</a></b>: workflow that finds X.509 certificates inside Docker images. <i>GitHub Actions · OpenSSL</i></li>
        <li><b><a href="https://github.com/Himanshu-Koshti-lab/c-sysinfo-fetch">c-sysinfo-fetch</a></b>: lightweight neofetch-style system info tool. <i>C · Linux</i></li>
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




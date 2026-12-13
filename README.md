<p align="center">
  <img src="assets/banner.svg" width="100%" alt="Internal Developer Platform: databases, secrets, releases, Kubernetes, Kafka and observability, built and run end to end on kind" />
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

An internal developer platform I built and run end to end on a local **Kubernetes (kind)** cluster: apps get their database from **PGaas**, their secrets from **Vault Manager**, ship through **RPaaS**, are watched in **Red Skull** and observed with **Prometheus · Loki · Grafana**. **Kafka** runs in the cluster too (Strimzi), with **Hawkeye** showing what happens inside it, and a card-swipe event pipeline (**EDS · ERS · Falcon**) runs on top of it all.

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
    mon["📊 Monitoring<br/>metrics + logs"]
    hawk["🎯 Hawkeye<br/>topics, lag, live flow"] --> kafka[("Kafka · Strimzi<br/>3 brokers, KRaft")]
  end
  falcon -- "ERS key" --> ers
  eds & ers --> kafka
  product --> pgaas
  skull -.-> product
```

Each app lives in `product-dev` and reaches the platform services in `infra-dev`; every app gets its database from PGaas through a pgaas-agent sidecar, and NetworkPolicies, quotas and limits are set per namespace.

### 🧭 See it in motion

<p align="center">
  <a href="https://github.com/Himanshu-Koshti-lab/platform-docs/tree/main/site"><img src="assets/projects/platform-architecture.png" width="85%" alt="Platform Docs landing page: an animated architecture map of PGaas, Vault Manager, Monitoring and RPaaS around orders-service, with a timeline of 22 steps" /></a>
</p>

The [platform-docs](https://github.com/Himanshu-Koshti-lab/platform-docs) landing page follows `orders-service` through the platform in one animated map:
**PGaas provisioning → Vault startup → API request → Monitoring in Grafana → Production release**, with a timeline of 22 steps you can jump through. <sub>Plain HTML, CSS and SVG · <a href="https://github.com/Himanshu-Koshti-lab/platform-docs/tree/main/site">source</a></sub>

## 🚀 Projects

<table>
  <tr>
    <td colspan="2"><h3>🏗️ Platform services</h3><sub>What an app gets without writing any setup code</sub></td>
  </tr>
  <tr>
    <td width="50%" valign="top">
      <h3>🐘 <a href="https://github.com/Himanshu-Koshti-lab/PGaas">PGaas</a></h3>
      <a href="https://github.com/Himanshu-Koshti-lab/PGaas"><img src="assets/projects/pgaas.png" alt="PGaas console" /></a>
      <p>Postgres as a Service: a read-only console that watches many PostgreSQL servers (databases, pools, sessions, tables) and provisions a database per app, delivering credentials to a Kubernetes Secret.</p>
      <p><b>Stack:</b> Java 25 · Spring Boot 4 · React 19 · TypeScript · Vite · PostgreSQL · Testcontainers · Kubernetes</p>
    </td>
    <td width="50%" valign="top">
      <h3>🔐 <a href="https://github.com/Himanshu-Koshti-lab/vault-manager">Vault Manager</a></h3>
      <a href="https://github.com/Himanshu-Koshti-lab/vault-manager"><img src="assets/projects/vault-manager.png" alt="Vault Manager secrets page" /></a>
      <p>A secrets vault: write-only, encrypted key/value secrets per application and environment (dev/qa/prod), scoped client credentials and an audit log.</p>
      <p><b>Stack:</b> Java 21 · Spring Boot · Spring Security · React 19 · Vite · PostgreSQL · Docker · Kubernetes</p>
    </td>
  </tr>
  <tr>
    <td colspan="2"><h3>🚢 Ship and operate</h3><sub>From release approval to the running pods</sub></td>
  </tr>
  <tr>
    <td width="50%" valign="top">
      <h3>🚢 <a href="https://github.com/Himanshu-Koshti-lab/RPaaS">RPaaS</a></h3>
      <a href="https://github.com/Himanshu-Koshti-lab/RPaaS"><img src="assets/projects/rpaas.png" alt="RPaaS releases dashboard" /></a>
      <p>Release Page as a Service: every release gets its own page with schedule, rollback plan, DEV/QA evidence and a ServiceNow RFC with approvals.</p>
      <p><b>Stack:</b> Node.js · Express · React · TypeScript · TanStack Query · Vite · PostgreSQL · ServiceNow API · Docker</p>
    </td>
    <td width="50%" valign="top">
      <h3>💀 <a href="https://github.com/Himanshu-Koshti-lab/red-skull">Red Skull</a></h3>
      <a href="https://github.com/Himanshu-Koshti-lab/red-skull"><img src="assets/projects/red-skull.png" alt="Red Skull graph view with the rpaas app details panel open" /></a>
      <p>A Kubernetes console for namespaces, apps, pods, live logs, events and env variables. A graph view maps namespaces, apps, pods and the connections between them. Role-based sign-in, scale and restart actions.</p>
      <p><b>Stack:</b> Java 25 · Spring Boot 4 · Kubernetes API · React 19 · TypeScript · Vite · PostgreSQL · RBAC</p>
    </td>
  </tr>
  <tr>
    <td colspan="2"><h3>🔭 Observe and stream</h3><sub>Metrics, logs, and what flows through Kafka</sub></td>
  </tr>
  <tr>
    <td width="50%" valign="top">
      <h3>📊 <a href="https://github.com/Himanshu-Koshti-lab/monitoring-infrastructure">Monitoring Infrastructure</a></h3>
      <a href="https://github.com/Himanshu-Koshti-lab/monitoring-infrastructure"><img src="assets/projects/monitoring.png" alt="Grafana node overview dashboard" /></a>
      <p>One metrics and logs stack for dev, qa and prod: Prometheus scrapes hosts and apps, Alloy ships logs to Loki, Grafana ships with dashboards ready.</p>
      <p><b>Stack:</b> Prometheus · Grafana · Loki · Grafana Alloy · Node Exporter · Docker Compose · Kubernetes</p>
    </td>
    <td width="50%" valign="top">
      <h3>🎯 <a href="https://github.com/Himanshu-Koshti-lab/hawkeye">Hawkeye</a></h3>
      <a href="https://github.com/Himanshu-Koshti-lab/hawkeye"><img src="assets/projects/hawkeye.png" alt="Hawkeye Live flow: records moving from producers through partition leaders and followers on three brokers to consumer group members" /></a>
      <p>A Kafka console for clusters, brokers, topics, messages and consumer groups. Its Live flow view animates records from producers through partition leaders and followers to group members, driven by real offsets, with test producers and consumers to start traffic on demand.</p>
      <p><b>Stack:</b> Java 25 · Spring Boot 4 · Apache Kafka 4 (KRaft) · React 19 · TypeScript · Vite · Testcontainers · Docker Compose</p>
    </td>
  </tr>
  <tr>
    <td colspan="2"><h3>📡 Event services</h3><sub>A card-swipe pipeline on Kafka: validate, register access, consume</sub></td>
  </tr>
  <tr>
    <td width="50%" valign="top">
      <h3>💳 <a href="https://github.com/Himanshu-Koshti-lab/eds">EDS</a></h3>
      <a href="https://github.com/Himanshu-Koshti-lab/eds"><img src="assets/projects/eds.png" alt="EDS dashboard: swipes over time, approved and rejected counts, and rejections by reason" /></a>
      <p>Event Data Service: consumes card swipes from Kafka and validates each one (Luhn, duplicates, card status, expiry, limits). Every outcome is stored with its reason; card numbers are kept only as a hash and the last 4 digits. A dashboard shows approvals, rejections by reason and a test generator.</p>
      <p><b>Stack:</b> Java 25 · Spring Boot 4 · Spring Kafka · Flyway · React 19 · TypeScript · Vite · PostgreSQL (PGaas)</p>
    </td>
    <td width="50%" valign="top">
      <h3>📝 <a href="https://github.com/Himanshu-Koshti-lab/ers">ERS</a></h3>
      <a href="https://github.com/Himanshu-Koshti-lab/ers"><img src="assets/projects/ers.png" alt="ERS requests page with an approved consumer registration that receives only cardNumber and holderName" /></a>
      <p>Event Register Service: applications ask to produce or consume a version of an event with only the fields they need. An admin approves, the app gets an access key, and ERS delivers records projected to those fields, with sensitive fields marked.</p>
      <p><b>Stack:</b> Java 25 · Spring Boot 4 · Spring Kafka · React 19 · TypeScript · Vite · PostgreSQL (PGaas)</p>
    </td>
  </tr>
  <tr>
    <td width="50%" valign="top">
      <h3>🦅 <a href="https://github.com/Himanshu-Koshti-lab/falcon">Falcon</a></h3>
      <a href="https://github.com/Himanshu-Koshti-lab/falcon"><img src="assets/projects/falcon.png" alt="Falcon dashboard: events received over time, top merchants, amounts and producers" /></a>
      <p>A small consumer app that reads card swipes through its ERS registration, masks the sensitive fields and stores them in its own PGaas database. The first app to run pgaas-agent as a native sidecar.</p>
      <p><b>Stack:</b> Node.js · Express 5 · React 19 · TypeScript · Vite · PostgreSQL (PGaas)</p>
    </td>
    <td width="50%" valign="top">
      <h3>🔁 How the events flow</h3>
      <ol>
        <li>A producer publishes swipes to the <code>card-swipes</code> topic.</li>
        <li><b>EDS</b> validates every swipe and keeps the stats.</li>
        <li><b>ERS</b> holds the event catalogue: who may read or write which version, and which fields.</li>
        <li><b>Falcon</b> calls ERS with its key and gets only the <code>card-swipe v2</code> fields it was approved for.</li>
        <li><b>Hawkeye</b> shows the topic, lag and consumer groups; <b>Red Skull</b> shows the pods.</li>
      </ol>
    </td>
  </tr>
  <tr>
    <td colspan="2" valign="top">
      <h3>🧰 More tools</h3>
      <ul>
        <li><b><a href="https://github.com/Himanshu-Koshti-lab/ultron">Ultron</a></b>: local delivery lab that builds a Spring Boot service and publishes its JAR and image to Nexus, from a terminal or Jenkins. <i>Jenkins · Nexus · Docker · Maven</i></li>
        <li><b><a href="https://github.com/Himanshu-Koshti-lab/platform-docs">platform-docs</a></b>: onboarding guides and an interactive React atlas of the platform. <i>React · Markdown</i></li>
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
| **Backend** | Java 21–25, Spring Boot 3.5 / 4, Spring Security, Spring Data JPA, Actuator · Node.js + Express |
| **Frontend** | React 18/19, TypeScript, Vite, TanStack Query, plain HTML/CSS/JS dashboards, dark & light themes |
| **Data** | PostgreSQL 17 (provisioned per app by PGaas), Apache Kafka 4 (KRaft, Strimzi on kind), Flyway, H2 for tests/offline, HikariCP, Testcontainers |
| **Platform** | Docker & Docker Compose, Kubernetes on kind, Kustomize overlays, infra/product namespaces, native sidecars, RBAC, Secrets |
| **Delivery** | Jenkins pipelines, Sonatype Nexus (Maven + Docker registry), GitHub Actions, release PRs & changelogs |
| **Observability** | Prometheus, Grafana dashboards, Loki + Grafana Alloy logs, Micrometer `/actuator/prometheus` |
| **Integrations** | ServiceNow Change (RFC) API, Kubernetes API, Swagger / OpenAPI |

---

## 📊 GitHub Stats

<p align="center">
  <img src="https://streak-stats.demolab.com/?user=himanshu-koshti-lab&theme=tokyonight&hide_border=true" alt="GitHub streak" />
</p>




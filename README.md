<!-- ===================== HEADER ===================== -->
<p align="center">
  <img src="https://capsule-render.vercel.app/api?type=waving&color=0:1a1b27,50:3d59a1,100:70a5fd&height=200&section=header&text=Himanshu%20Koshti&fontSize=48&fontColor=ffffff&fontAlignY=38&desc=Senior%20Software%20Engineer&descAlignY=58&descSize=18&animation=fadeIn" alt="Himanshu Koshti banner" />
</p>

---

## 👨‍💻 About Me

<table>
  <tr>
    <td width="60%" valign="top">

**Senior Software Engineer @ IntraEdge** with **7+ years** building scalable Java & Spring Boot backends, from TCS and Capgemini to TEKsystems.

Outside work I build an **internal developer platform** end to end: Spring Boot and Node.js services, React UIs, PostgreSQL, and Kubernetes, with monitoring and release tooling around them.

#### 🔭 Right now
- 🌱 Learning **React with Spring Boot microservices and Kubernetes**
- 🛠️ Running my own platform on a local **kind** cluster (see [Featured Projects](#-featured-projects))
- 🤝 **Open to opportunities**

#### 💬 Ask me about
Java 25 · Spring Boot 4 · Spring Batch · Microservices · AWS · Git · React

#### 📫 Find me
🌐 **[dev-himanshu-koshti.netlify.app](https://dev-himanshu-koshti.netlify.app)**

</td>
    <td width="40%" align="center" valign="middle">
      <img src="https://skillicons.dev/icons?i=java,spring,react,ts,nodejs,postgres,kafka,docker,kubernetes,aws,jenkins,grafana&perline=4" alt="Core skills" />
    </td>
  </tr>
</table>

### 💼 Experience

| Role | Company | Period |
|:--|:--|:--|
| 🧑‍💻 Senior Software Engineer | **IntraEdge** | Jun 2026 – Present |
| 🔭 Senior Software Engineer | TEKsystems | Aug 2024 – Apr 2026 |
| 🧩 Consultant | Capgemini, Pune | Jun 2022 – Jul 2024 |
| ⚙️ System Engineer | Tata Consultancy Services, Indore | Jan 2020 – May 2022 |

🏅 **Awards:** On The Spot Award (TCS) · 2 performance awards at Capgemini (40% efficiency boost, 20% faster search)

> ⚡ *“Great code is not just written, it’s crafted.”*

---

## 🚀 Featured Projects

An internal developer platform I built and run end to end on a local **Kubernetes (kind)** cluster: apps get their database from **PGaas**, their secrets from **Vault Manager**, ship through **RPaaS**, are watched in **Red Skull** and observed with **Prometheus · Loki · Grafana**.

### 🧭 Platform landing page: architecture in motion

<p align="center">
  <a href="https://github.com/Himanshu-Koshti-lab/platform-docs/tree/main/site"><img src="assets/projects/platform-architecture.png" width="85%" alt="Platform Docs landing page: an animated architecture map of PGaas, Vault Manager, Monitoring and RPaaS around orders-service, with a timeline of 22 steps" /></a>
</p>

The [platform-docs](https://github.com/Himanshu-Koshti-lab/platform-docs) landing page follows one app, `orders-service`, through the whole platform in a single animated map that plays on a loop:
**PGaas provisioning → Vault startup → API request → Monitoring in Grafana → Production release**.
Components are coloured by platform, the current phase stays lit, and a timeline of 22 steps lets you jump anywhere. <sub>Plain HTML, CSS and SVG, no framework · <a href="https://github.com/Himanshu-Koshti-lab/platform-docs/tree/main/site">source</a></sub>

<table>
  <tr>
    <td width="50%" valign="top">
      <h3>🐘 <a href="https://github.com/Himanshu-Koshti-lab/PGaas">PGaas</a></h3>
      <a href="https://github.com/Himanshu-Koshti-lab/PGaas"><img src="assets/projects/pgaas.png" alt="PGaas console" /></a>
      <p>Postgres as a Service: a read-only console that watches many PostgreSQL servers (databases, pools, sessions, tables) and provisions a database per app, delivering credentials to a Kubernetes Secret.</p>
      <p><b>Stack:</b> Java 25 · Spring Boot 4 · React 19 · TypeScript · Vite · PostgreSQL · Testcontainers · Kubernetes</p>
    </td>
    <td width="50%" valign="top">
      <h3>🚢 <a href="https://github.com/Himanshu-Koshti-lab/RPaaS">RPaaS</a></h3>
      <a href="https://github.com/Himanshu-Koshti-lab/RPaaS"><img src="assets/projects/rpaas.png" alt="RPaaS releases dashboard" /></a>
      <p>Release Page as a Service: every release gets its own page with schedule, rollback plan, DEV/QA evidence and a ServiceNow RFC with approvals.</p>
      <p><b>Stack:</b> Node.js · Express · React · TypeScript · TanStack Query · Vite · PostgreSQL · ServiceNow API · Docker</p>
    </td>
  </tr>
  <tr>
    <td width="50%" valign="top">
      <h3>💀 <a href="https://github.com/Himanshu-Koshti-lab/red-skull">Red Skull</a></h3>
      <a href="https://github.com/Himanshu-Koshti-lab/red-skull"><img src="assets/projects/red-skull.png" alt="Red Skull graph view with the rpaas app details panel open" /></a>
      <p>A Kubernetes console for namespaces, apps, pods, live logs, events and env variables. A graph view maps namespaces, apps, pods and the connections between them. Role-based sign-in, scale and restart actions.</p>
      <p><b>Stack:</b> Java 25 · Spring Boot 4 · Kubernetes API · React 19 · TypeScript · Vite · PostgreSQL · RBAC</p>
    </td>
    <td width="50%" valign="top">
      <h3>🔐 <a href="https://github.com/Himanshu-Koshti-lab/vault-manager">Vault Manager</a></h3>
      <a href="https://github.com/Himanshu-Koshti-lab/vault-manager"><img src="assets/projects/vault-manager.png" alt="Vault Manager secrets page" /></a>
      <p>A secrets vault: write-only, encrypted key/value secrets per application and environment (dev/qa/prod), scoped client credentials and an audit log.</p>
      <p><b>Stack:</b> Java 21 · Spring Boot · Spring Security · React 19 · Vite · PostgreSQL · Docker · Kubernetes</p>
    </td>
  </tr>
  <tr>
    <td width="50%" valign="top">
      <h3>📊 <a href="https://github.com/Himanshu-Koshti-lab/monitoring-infrastructure">Monitoring Infrastructure</a></h3>
      <a href="https://github.com/Himanshu-Koshti-lab/monitoring-infrastructure"><img src="assets/projects/monitoring.png" alt="Grafana node overview dashboard" /></a>
      <p>One metrics and logs stack for dev, qa and prod: Prometheus scrapes hosts and apps, Alloy ships logs to Loki, Grafana ships with dashboards ready.</p>
      <p><b>Stack:</b> Prometheus · Grafana · Loki · Grafana Alloy · Node Exporter · Docker Compose · Kubernetes</p>
    </td>
    <td width="50%" valign="top">
      <h3>✅ <a href="https://github.com/Himanshu-Koshti-lab/TaskManager">TaskManager</a></h3>
      <a href="https://github.com/Himanshu-Koshti-lab/TaskManager"><img src="assets/projects/taskmanager.png" alt="TaskManager terminal-style UI" /></a>
      <p>A full-stack task manager with a terminal-style UI, a REST API documented in Swagger and health checks, using its database from PGaas.</p>
      <p><b>Stack:</b> Java 21 · Spring Boot 4 · Actuator · Swagger/OpenAPI · React 19 · Vite · PostgreSQL / H2</p>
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

### 🧩 Tech stack across these projects

| Layer | What I used |
|:--|:--|
| **Backend** | Java 21–25, Spring Boot 3.5 / 4, Spring Security, Spring Data JPA, Actuator · Node.js + Express |
| **Frontend** | React 18/19, TypeScript, Vite, TanStack Query, plain HTML/CSS/JS dashboards, dark & light themes |
| **Data** | PostgreSQL 17 (provisioned per app by PGaas), H2 for tests/offline, HikariCP, Testcontainers |
| **Platform** | Docker & Docker Compose, Kubernetes on kind, Kustomize overlays (dev/qa/prod), RBAC, Secrets |
| **Delivery** | Jenkins pipelines, Sonatype Nexus (Maven + Docker registry), GitHub Actions, release PRs & changelogs |
| **Observability** | Prometheus, Grafana dashboards, Loki + Grafana Alloy logs, Micrometer `/actuator/prometheus` |
| **Integrations** | ServiceNow Change (RFC) API, Kubernetes API, Swagger / OpenAPI |

---

## 📊 GitHub Stats

<p align="center">
  <img src="https://github-readme-stats.vercel.app/api?username=himanshu-koshti-lab&show_icons=true&theme=tokyonight&hide_border=true&count_private=true" height="170" alt="GitHub stats" />
  <img src="https://github-readme-stats.vercel.app/api/top-langs/?username=himanshu-koshti-lab&layout=compact&theme=tokyonight&hide_border=true" height="170" alt="Top languages" />
</p>

<p align="center">
  <img src="https://streak-stats.demolab.com/?user=himanshu-koshti-lab&theme=tokyonight&hide_border=true" alt="GitHub streak" />
</p>




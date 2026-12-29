<p align="center">
  <img src="assets/profile/header.svg" width="828" alt="Himanshu Koshti, Senior Software Engineer. Backend services in Java, Spring Boot, Kafka and PostgreSQL. TCS from 2020, Capgemini from 2022, TEKsystems from 2024, IntraEdge from 2026." />
</p>

I have built backend services in Java and Spring Boot since 2020, at TCS, Capgemini, TEKsystems and now IntraEdge. In my own time I design, build and release platform tools: an identity provider, a secrets vault, a Kafka console and more. All of them are public, and the design notes below link to the code.

**[Portfolio](https://dev-himanshu-koshti.netlify.app/)** &nbsp;·&nbsp; **[LinkedIn](https://www.linkedin.com/in/devhimanshukoshti/)**

## A card-swipe pipeline on Kafka

[Event Data Service](https://github.com/Himanshu-Koshti-lab/event-data-service) (EDS) validates card swipes. [Falcon](https://github.com/Himanshu-Koshti-lab/falcon) masks the approved ones, stores them and reports the spending. [Event Register Service](https://github.com/Himanshu-Koshti-lab/event-register-service) (ERS) decides which app may use which event, and which of its fields.

<p align="center">
  <img src="assets/profile/pipeline.svg" width="828" alt="Hawkeye sends test swipes to the Kafka topic card-swipes. Event Data Service validates them, stores them in PostgreSQL and publishes the approved ones to card-swipes-approved. Falcon reads those and stores each swipe once in its own PostgreSQL database. Records that fail 4 times go to a dead-letter topic. Event Register Service approves who may publish and who may read." />
</p>

What I designed for:

- **EDS stops after saving a swipe, but before publishing it.** The saved row is also the outbox. It is marked published only after Kafka acknowledges it, so the swipe goes out after the restart. Code: [ApprovedPublisher](https://github.com/Himanshu-Koshti-lab/event-data-service/blob/v4.5.0/backend/src/main/java/dev/eds/publish/ApprovedPublisher.java#L91)
- **The same swipe arrives twice.** Delivery is at least once, so storing is idempotent. Falcon skips a swipe it already has, and commits its offset only after the insert. Code: [consumer.js](https://github.com/Himanshu-Koshti-lab/falcon/blob/v4.5.2/server/src/consumer.js#L136)
- **The database is down.** EDS retries the same record, up to 30 seconds apart, until the database is back. A record that fails for any other reason goes to the dead-letter topic after 4 tries. Code: [KafkaConfig](https://github.com/Himanshu-Koshti-lab/event-data-service/blob/v4.5.0/backend/src/main/java/dev/eds/kafka/KafkaConfig.java#L49)
- **ERS is down.** Swipes keep moving. EDS and Falcon ask ERS once a minute, not once per swipe, and keep the last approval if it doesn't answer. The trade-off: an app whose access is revoked can keep going for up to a minute. Code: [ErsRegistration](https://github.com/Himanshu-Koshti-lab/event-data-service/blob/v4.5.0/backend/src/main/java/dev/eds/publish/ErsRegistration.java#L81)

## Selected projects

### [DepGuard](https://github.com/Himanshu-Koshti-lab/DepGuard)

<a href="https://github.com/Himanshu-Koshti-lab/DepGuard"><img src="assets/profile/depguard.jpg" width="400" align="right" alt="DepGuard: the map of a project's 15 jars, 7 of them with known vulnerabilities, and the Fix everything button" /></a>

Shows every library a Maven or Gradle build brings in, marks the ones with known vulnerabilities, and rewrites the build file with safe versions where a fix exists.

**Design:** Maven Resolver, the library Maven itself uses, works out the tree. The fixer works in [rounds](https://github.com/Himanshu-Koshti-lab/DepGuard/blob/v1.2.0/backend/src/main/java/com/depguard/fix/FixRounds.java): change, resolve, check again. Every file it gives back has been checked.

**Built with** Java, Spring Boot, React

<a href="https://github.com/Himanshu-Koshti-lab/DepGuard/releases/latest"><img src="https://img.shields.io/github/v/release/Himanshu-Koshti-lab/DepGuard?label=release&color=0077b6&labelColor=4a5f73&style=flat-square" alt="Latest release of DepGuard" /></a><br clear="both" />

### [Heimdall](https://github.com/Himanshu-Koshti-lab/heimdall)

<a href="https://github.com/Himanshu-Koshti-lab/heimdall"><img src="assets/profile/heimdall.jpg" width="400" align="right" alt="Heimdall: the consent page, where a person chooses what an app may see" /></a>

An OpenID Connect provider. It gives my apps a single login, with consent for each scope, PKCE and rotated refresh tokens.

**Design:** the signing key lives in PostgreSQL, and [a lock](https://github.com/Himanshu-Koshti-lab/heimdall/blob/v1.4.1/backend/src/main/java/dev/heimdall/security/SigningKeys.java#L43) makes replicas that start together agree on one. An [integration test](https://github.com/Himanshu-Koshti-lab/heimdall/blob/v1.4.1/backend/src/test/java/dev/heimdall/SignInFlowIntegrationTest.java) runs the sign-in flow against a real PostgreSQL in Testcontainers.

**Built with** Java, Spring Authorization Server, PostgreSQL, React

<a href="https://github.com/Himanshu-Koshti-lab/heimdall/releases/latest"><img src="https://img.shields.io/github/v/release/Himanshu-Koshti-lab/heimdall?label=release&color=0077b6&labelColor=4a5f73&style=flat-square" alt="Latest release of Heimdall" /></a><br clear="both" />

### [Vault Manager](https://github.com/Himanshu-Koshti-lab/vault-manager)

<a href="https://github.com/Himanshu-Koshti-lab/vault-manager"><img src="assets/profile/vault-manager.jpg" width="400" align="right" alt="Vault Manager: the secrets of one application, with every value masked" /></a>

Keeps the secrets of each application and environment. Admins can replace a value but never read it back, and every read and change is audited.

**Design:** values are encrypted with AES-256-GCM. The application, environment and key name are [bound to each value](https://github.com/Himanshu-Koshti-lab/vault-manager/blob/v3.0.0/backend/src/main/java/com/example/vault/crypto/SecretCipher.java#L70), so one that is copied to another place can't be decrypted there.

**Built with** Java, Spring Security, PostgreSQL, React

<a href="https://github.com/Himanshu-Koshti-lab/vault-manager/releases/latest"><img src="https://img.shields.io/github/v/release/Himanshu-Koshti-lab/vault-manager?label=release&color=0077b6&labelColor=4a5f73&style=flat-square" alt="Latest release of Vault Manager" /></a><br clear="both" />

### [PGaas](https://github.com/Himanshu-Koshti-lab/PGaas)

<a href="https://github.com/Himanshu-Koshti-lab/PGaas"><img src="assets/profile/pgaas.jpg" width="400" align="right" alt="PGaas: the list of databases with their size, connections and cache hit rate" /></a>

Postgres as a Service. It monitors PostgreSQL servers and gives each registered app a database of its own.

**Design:** monitoring can't change data. Its connection pools are read-only, no SQL comes from the user, and [a test](https://github.com/Himanshu-Koshti-lab/PGaas/blob/v1.12.0/backend/src/test/java/dev/pgaas/PgaasApplicationTests.java#L143) makes sure that a write is refused.

**Built with** Java, Spring Boot, PostgreSQL, React

<a href="https://github.com/Himanshu-Koshti-lab/PGaas/releases/latest"><img src="https://img.shields.io/github/v/release/Himanshu-Koshti-lab/PGaas?label=release&color=0077b6&labelColor=4a5f73&style=flat-square" alt="Latest release of PGaas" /></a><br clear="both" />

### [Hawkeye](https://github.com/Himanshu-Koshti-lab/hawkeye)

<a href="https://github.com/Himanshu-Koshti-lab/hawkeye"><img src="assets/profile/hawkeye.jpg" width="400" align="right" alt="Hawkeye: the live flow of records from the consumer group eds to the Kafka brokers" /></a>

A Kafka console for clusters, topics, messages and consumer groups, with a live view of records on their way from producer to consumer.

**Design:** looking at a topic leaves no trace. Every read uses a short-lived consumer [without a group id](https://github.com/Himanshu-Koshti-lab/hawkeye/blob/v1.4.1/docs/architecture.md), so it never moves anyone's offsets.

**Built with** Java, Spring Boot, Kafka, React

<a href="https://github.com/Himanshu-Koshti-lab/hawkeye/releases/latest"><img src="https://img.shields.io/github/v/release/Himanshu-Koshti-lab/hawkeye?label=release&color=0077b6&labelColor=4a5f73&style=flat-square" alt="Latest release of Hawkeye" /></a><br clear="both" />

## Experience

**IntraEdge** · Senior Software Engineer · Jun 2026 to now<br />Scalable backends in Java and Spring Boot.

**TEKsystems** · Senior Software Engineer · Aug 2024 to Apr 2026<br />Built a central data system fed by scheduled jobs. Excel uploads are validated, enriched and shown on a real-time dashboard.

**Capgemini** · Consultant · Jun 2022 to Jul 2024<br />Built a global search that cut search time by 20% and an Excel export that cut manual work by 40%. Added central logging with the ELK stack. Two performance awards.

**TCS** · System Engineer · Jan 2020 to May 2022<br />Built Spring Boot microservices on AWS, moved passwords into HashiCorp Vault and built the user notification system. On The Spot Award.

**Education** · B.E. in Computer Science · 2015 to 2019

## Skills

| Area | What I use |
| --- | --- |
| **Backend** | Java, Spring Boot, Spring Security, Spring Batch, JPA, Node.js, Express |
| **Data and messaging** | PostgreSQL, Kafka, Flyway |
| **Security** | OAuth 2.1, OpenID Connect, HashiCorp Vault |
| **Testing** | JUnit, Testcontainers |
| **Frontend** | React, TypeScript, Vite |
| **Delivery** | AWS, Docker, Jenkins, Nexus, GitHub Actions |

## More projects

| Project | What it does | Built with |
| --- | --- | --- |
| [RPaaS](https://github.com/Himanshu-Koshti-lab/RPaaS) | A page for every release: schedule, rollback plan, test evidence and a ServiceNow change | Node.js, React |
| [Bifrost](https://github.com/Himanshu-Koshti-lab/bifrost) | One portal to every app, with its version and state | Java, React |
| [Vision](https://github.com/Himanshu-Koshti-lab/vision) | Docker console in the browser or in its own window | Node.js, React |
| [Docktree](https://github.com/Himanshu-Koshti-lab/docktree) | Treemap of what Docker containers use | C++, Qt |
| [Gittree](https://github.com/Himanshu-Koshti-lab/gittree) | The commits of any Git repository as a tree | C++, Qt |
| [Pixflow](https://github.com/Himanshu-Koshti-lab/pixflow) | Fluid simulation on the GPU, with up to two million pixels | C++, Qt |
| [Pro10 Camera](https://github.com/Himanshu-Koshti-lab/pro10) | Android camera with five one-tap filters | Java, Android |

**Open source:** two merged pull requests to [OmaLife](https://github.com/atomosdovini/omarchy-omalife), a desktop companion for Linux ([#1](https://github.com/atomosdovini/omarchy-omalife/pull/1), [#2](https://github.com/atomosdovini/omarchy-omalife/pull/2)).

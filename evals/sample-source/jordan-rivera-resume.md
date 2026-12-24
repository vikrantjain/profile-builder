# Jordan Rivera

Staff Software Engineer | Chicago, US
jordan.rivera@example.com | +1 555 0100
https://linkedin.com/in/jordan-rivera-example | https://jordan-rivera.example.com

## Summary

Backend engineer with 15 years of experience building data pipelines and event-driven services. Known for making slow batch jobs fast and for careful incident recovery tooling.

## Experience

### Staff Software Engineer, Northwind Systems (Chicago, US), Mar 2021 - Present

- Technical lead for the data platform team of six engineers
- Run the quarterly reliability review for data services

**Kestrel event ingestion service** (Contributor, 2023 - 2024). Kafka-based service that ingests product events from all client apps. Stack: Python, Kafka, PostgreSQL.
- Helped design the partitioning scheme
- Wrote the replay tooling used during incident recovery
- Projected to cut ingestion infrastructure spend by 30% once fully rolled out

**Billing reconciliation pipeline** (Tech lead, 2022). Nightly job that reconciles billing events against the ledger. Stack: Python, Airflow, PostgreSQL.
- Led the rewrite of the nightly job
- Reduced runtime from 6 hours to 40 minutes

**Schema registry rollout** (2021). Central registry for event contracts across 14 teams. Stack: Avro, Kafka.
- Wrote the migration guide and ran weekly office hours

### Senior Software Engineer, Lakeshore Analytics (Chicago, US), Jun 2018 - Feb 2021

- Backend engineer on the customer dashboards team
- Mentored two junior engineers

**Dashboard query cache**. Result cache in front of the analytics query engine. Stack: Java, Redis.
- Co-developed the cache with the query engine team
- Cut p95 dashboard load time by almost 50%

**Tenant export service**. Scheduled CSV and Parquet exports for enterprise tenants. Stack: Java, Spring Boot, Amazon S3.
- Built the retry and resume logic
- Served 220 tenants at launch

### Software Engineer, Lakeshore Analytics (Chicago, US), Jun 2016 - May 2018

- Maintained the nightly import jobs

**Import job monitor**. Alerting for late or failed imports. Stack: Python, Pulsar, Grafana.
- Built the alert rules and the on-call dashboard

### Developer, Belmont Consulting (Milwaukee, US, Contract), Aug 2014 - May 2016

- Delivered reporting tools for three retail clients

**Store inventory reports**. Daily stock reports for a grocery chain. Stack: C#, SQL Server.
- Automated a report that had been assembled by hand

### Junior Developer, Pinecrest Software (Madison, US), Jul 2011 - Jul 2014

- Fixed defects in a desktop scheduling product
- Wrote the installer test suite

## Skills

- Languages: Python, Java, SQL, C#, Bash, Go
- Data: Kafka, PostgreSQL, Redis, Airflow, Avro, Parquet, SQL Server, dbt
- Cloud and Tools: AWS, Docker, Terraform, Grafana, Jenkins, Git
- Frameworks: Spring Boot, FastAPI, Dapper
- Practices: Incident response, Technical leadership, Mentoring

## Education

- M.Sc. Software Engineering, Fairmont State University, 2016 (part-time)
- B.Sc. Computer Science, Fairmont State University, 2011

## Certifications

- AWS Certified Solutions Architect - Associate, Amazon Web Services, 2022, credential ID EX-SAA-10442
- Certified Kafka Developer, Example Streaming Institute, 2020, expires 2023
- Terraform Associate, Example Cloud Academy, 2021

## Patents

- Adaptive replay of partitioned event streams. US00000001B2, granted 2024, filed 2022. Inventors: Jordan Rivera, Casey Lin
- Late-arrival detection for batch imports. US application, pending, filed 2023

## Languages

English (Native), Spanish (Fluent), Portuguese (Basic)

# **Hacker Resources: Llama Lounge Agentic Hackathon**

Thank you for being part of [Llama Lounge Agentic Hackathon](https://cerebralvalley.ai/e/llama-lounge-agentic-hackathon) 2026 as a hacker 👋 This document contains all the key details you’ll need to make the most of the event.

## **1. Next Steps**

- Join the [Llama Lounge Agentic Hackathon discord](https://discord.gg/ACS4pDnGae)! Here, you’ll be able to interface with Snowflake, other hackers, see announcements, and create teams.
- Here, we will be posting announcements, and you’ll be able to find teammates **(a max team size of 4)**.

## **2. Location**

Snowflake Office **|** Silicon Valley AI Hub, 135 Constitution Dr, 8th floor, Menlo Park, California 94025

- **SVAI Hub Location:** We’re on the 8th floor at [135 Constitution Dr. Menlo Park, CA 94025](https://maps.app.goo.gl/FLLX8dcee9new98b6)

- **Parking:** We've got you covered! You can self-park in the garage right next to the 135 building. 

- **FYI for our EV drivers:** While there are charging spots available on-site, they’re currently reserved for employees. So unfortunately, you won’t be able to use them during your visit. Thanks for your understanding!

- **Caltrain:** The Menlo Park Station is our closest stop, with both local and limited service. To find your train in real-time, check out the[ Caltrain schedule](https://www.caltrain.com/schedules/weekday-timetable) or use this new cool [Caltrain Streamlit app](https://caltrain.streamlit.app/).

- **Badge Access – Let's Get You In!** When you arrive, pop over to the reception desk in the 135 building to snag your personalized access badge. This will get you access to the 8th floor and into our designated event spaces. See the elevator with the SVAI Hub logo? That’s your ride from the lobby straight to the good stuff. And hey, please keep that badge visible while you’re with us!


- **Pro Tip: Skip the Line!** Keep an eye on your inbox! About 24 hours before your event kicks off, you’ll get a pre-registration link from Envoy. Fill that out, and you’ll be set for quicker access. 

## **3. Venue Conduct**

- **Respect:** Please treat the venue as you would at your Grandma’s place. We ask all attendees to help maintain a clean and welcoming environment for everyone.

## **4. Food & Drinks**

- **Saturday:** Breakfast, lunch, dinner, and beverages will be provided including coffee and energy drinks.

- **Sunday:** Breakfast, lunch, snacks, and beverages will be provided, including coffee and energy drinks.

## **5. Wifi Information**

- **Username:** SVAI Guest

- **Password:** Artifici@lSn0w!

## **6. Hackathon Schedule**

**Friday, February 27**

- 9:00 AM - 10:00 AM: Doors Open, Breakfast
- 10:00 AM - 10:10 AM: Intro Kickoff/Opening Remarks
- 10:10 AM - 10:30 AM: Rules Overview
- 10:30 AM - 11:30 AM: Partner Workshops
- 11:30 AM - 12:00 PM: Team Formation
- 12:00 PM: Hacking Starts
- 12:30 PM - 1:30 PM: Lunch Served
- 1:00 PM - 5:00 PM: Partner Technical Consultation Stations
- 5:30 PM - 6:30 PM: Dinner Served
- 8:00 PM: Doors Close

**Saturday, February 28**

- 9:00 AM - 10:00 AM: Doors Open, Breakfast
- 10:00 AM - 10:10 AM: Welcome to Day 2
- 12:30 PM - 1:30 PM: Lunch Served
- 1:00 PM - 5:00 PM: Partner Technical Consultation Stations
- 5:00 PM: Projects Due, Dinner Served
- 5:15 PM: First Round Judging Starts
- 6:45 PM: First Round Judging Ends
- 7:00 PM: Final Round Judging Starts
- 7:30 PM: Final Round Judging Deliberations
- 8:15 PM: Winners Announced
- 8:15 PM - 9:00 PM: Photos and Networking
- 9:00 PM: Doors Close

## **7. Hackathon Rules**

To keep things fair and aligned with our goals, all teams must follow these rules:

- **Open Source:** Everything shown in the demo must be fully open source. This includes every component - backend, frontend, models, and any other parts of the project - published under an approved open source license. 

- **New Work Only:** All projects must be started from scratch during the hackathon with no previous work.

- **Team Size:** Teams may have up to 4 members.

- **Banned Projects:** Project will be disqualified if they: violate legal, ethical, or platform policies, use code, data, or assets you do not have the rights to

**🚫 Sample Anti-Projects to NOT DO — STRICTLY NO:**

- AI Mental Health Advisor

- Basic RAG Applications

- Image Analyzers

- “AI for Education” Chatbot

- AI Job Application Screener

- AI Nutrition Coach

- PersonalityAnalyzers

- Any project using AI to generate and give medical advice

## **8. Problem Statement**

Static AI tools don’t fit into real daily workflows. People need *adaptive*, *autonomous*, and *collaborative* agents that can anticipate needs, coordinate across systems, and take meaningful action. Build a personal or professional agent you would genuinely use every day. It should reason, plan, integrate with external tools/APIs, and take real-world actions that save you time, reduce cognitive load, or automate decisions.

## **9. Previous CV Winning Hackathons**

cv.inc/hackathons

## **10. Snowflake Provided Resources**

To claim your Snowflake Account please go to: [https://go.dataops.live/llama-lounge-hackathon](https://go.dataops.live/llama-lounge-hackathon)

**Getting started with Snowflake using Cortex Code CLI:** 

- [Documentation](https://docs.snowflake.com/en/user-guide/cortex-code/cortex-code-cli)

- [Best Practices Guide](https://www.snowflake.com/en/developers/guides/best-practices-cortex-code-cli/)

This supplemental guide offers example prompts based on your use case, organized by data lifecycle stage. If you feel stuck, ask "What skills are available to me?"

1. **Fastest path to data**: Use COPY INTO from a stage or Snowpipe for file-based ingestion

2. **Fastest path to AI**: Use Cortex AI Functions (AI_COMPLETE(...))

3. **Fastest path to an app**: Streamlit in Snowflake—deploy in minutes

4. **Fastest path to insights**: Use Cortex Analyst with a Semantic View for natural language queries

5. Fastest path for unstructured data: Use Cortex Search Service for hybrid search

6. **Need real-time?**: Snowpipe Streaming or Kafka connector for sub-second ingestion

---

## **Data Ingestion**

**Snowpipe**

- **Description:** Automatically loads data from cloud storage (S3, GCS, Azure) into Snowflake as files arrive.
- **Try Asking:** "Set up Snowpipe to auto-ingest CSV files from my S3 bucket"

**Snowpipe Streaming**

- **Description:** Sub-second latency streaming ingestion for real-time data without staging files.
- **Try Asking:** "Stream JSON events into Snowflake in real-time"

**Snowflake Connector for Kafka**

- **Description:** Stream data directly from Apache Kafka topics into Snowflake tables.
- **Try Asking:** "Connect my Kafka topic to a Snowflake table"

**OpenFlow**

- **Description:** NiFi-based visual data integration tool for building ingestion pipelines with 400+ connectors.
- **Try Asking:** "Build a pipeline to pull data from Salesforce into Snowflake"

**Snowpark Connect (for Spark)**

- **Description:** Run existing Apache Spark jobs directly on Snowflake’s compute engine.
- **Try Asking:** "Run my PySpark job on Snowflake instead of Databricks"

**COPY INTO**

- **Description:** Bulk load data from files in stages (internal or external cloud storage) into tables.
- **Try Asking:** "Load this parquet file from S3 into my table"

**External Tables**

- **Description:** Query data in cloud storage (Parquet, JSON, CSV, etc.) without loading it into Snowflake.
- **Try Asking:** "Query my data lake files without importing them"

---

## Data Storage & Formats

**Snowflake Tables**

- **Description:** Native tables optimized for analytics with automatic clustering, compression, and time travel.
- **Try Asking:** "Create a table and show me data from 2 hours ago"

**Iceberg Tables**

- **Description:** Open table format support enabling interoperability with Spark, Trino, and other engines.
- **Try Asking:** "Create an Iceberg table I can also query from Spark"

**Hybrid Tables**

- **Description:** ACID-compliant tables optimized for mixed transactional and analytical workloads.
- **Try Asking:** "Create a table that supports fast single-row lookups and updates"

**Interactive Tables**

- **Description:** New table type optimized for real-time streaming ingestion with specialized indexing.
- **Try Asking:** "Create a table optimized for streaming ingestion"

**Snowflake Postgres**

- **Description:** Fully-managed PostgreSQL for transactional (OLTP) workloads with zero-copy sync to Snowflake.
- **Try Asking:** "Set up a Postgres database for my app's backend"

**Dynamic Tables**

- **Description:** Declarative tables that automatically refresh based on upstream changes — no scheduling needed.
- **Try Asking:** "Create a table that auto-updates when source data changes"

**Stages**

- **Description:** Storage locations (internal or external) for loading and unloading data files.
- **Try Asking:** "Create a stage pointing to my Azure blob container"

---

## Data Transformation

**SQL Worksheets**

- **Description:** Write and execute SQL queries directly in the Snowsight web UI.
- **Try Asking:** "Open a worksheet and run this query"

**Snowpark (Python / Java / Scala)**

- **Description:** DataFrame API for building data pipelines in Python, Java, or Scala that run on Snowflake.
- **Try Asking:** "Write a Python script to transform this table using Snowpark"

**Snowflake Notebooks**

- **Description:** Jupyter-style notebooks with Python, SQL, and Markdown cells running on Snowflake compute.
- **Try Asking:** "Create a notebook to explore and visualize my sales data"

**Stored Procedures**

- **Description:** Encapsulate SQL or Snowpark logic as reusable, callable procedures.
- **Try Asking:** "Create a stored procedure to clean and dedupe this table"

**User-Defined Functions (UDFs)**

- **Description:** Create custom functions in SQL, Python, Java, or JavaScript for use in queries.
- **Try Asking:** "Write a Python UDF to parse phone numbers"

**Tasks**

- **Description:** Schedule and orchestrate SQL statements or stored procedures with dependencies.
- **Try Asking:** "Schedule this query to run every hour"

**Streams**

- **Description:** Track row-level changes (inserts, updates, deletes) on tables for CDC pipelines.
- **Try Asking:** "Capture all changes to this table for incremental processing"

**dbt on Snowflake**

- **Description:** Native dbt integration for SQL-based transformation workflows with version control.
- **Try Asking:** "Set up dbt to manage my transformation models"

---

## AI & Machine Learning

**Cortex LLM Functions**

- **Description:** Call hosted LLMs (Llama, Mistral, etc.) directly in SQL via COMPLETE, SUMMARIZE, TRANSLATE.
- **Try Asking:** "Summarize these customer reviews using an LLM"

**Cortex Analyst**

- **Description:** Natural language to SQL — ask questions about your data and get query results.
- **Try Asking:** "What were our top 10 products by revenue last month?"

**Cortex Agents**

- **Description:** Build AI agents that can reason, use tools, and answer questions over your data.
- **Try Asking:** "Build an agent that can answer questions about our docs"

**Cortex Search**

- **Description:** Hybrid vector + keyword search service for building RAG applications.
- **Try Asking:** "Create a search service over my knowledge base"

**Cortex Fine-tuning**

- **Description:** Fine-tune LLMs on your data without moving it outside Snowflake.
- **Try Asking:** "Fine-tune a model on our support ticket data"

**Snowflake ML (Snowpark ML)**

- **Description:** Train, deploy, and manage ML models with scikit-learn-style APIs on Snowflake compute.
- **Try Asking:** "Train a churn prediction model on my customer data"

**Model Registry**

- **Description:** Version, manage, and deploy ML models with full lineage tracking.
- **Try Asking:** "Register and version my trained model"

**Feature Store**

- **Description:** Centralized repository for ML features with point-in-time correctness.
- **Try Asking:** "Create a feature store for my ML pipeline"

**Document AI**

- **Description:** Extract structured data from PDFs, images, and documents using vision models.
- **Try Asking:** "Extract tables and text from these invoice PDFs"

**AI SQL Functions**

- **Description:** Use AI_FILTER, AI_CLASSIFY, AI_SENTIMENT, AI_REDACT, AI_TRANSCRIBE directly in queries.
- **Try Asking:** "Classify these support tickets by urgency using AI"

---

## Data Serving & Applications

**Streamlit in Snowflake**

- **Description:** Build and deploy interactive Python data apps without managing infrastructure.
- **Try Asking:** "Build a dashboard to visualize my sales metrics"

**Snowflake Native Apps**

- **Description:** Package and distribute full applications (with UI, logic, data) via Snowflake Marketplace.
- **Try Asking:** "Package my app so other Snowflake users can install it"

**Snowpark Container Services**

- **Description:** Run Docker containers (APIs, ML models, custom apps) on Snowflake-managed Kubernetes.
- **Try Asking:** "Deploy my Flask API as a container in Snowflake"

**REST APIs**

- **Description:** Access Snowflake via SQL API, Cortex REST API, and Cortex Analyst API for external apps.
- **Try Asking:** "Call Snowflake from my React app using the REST API"

**Snowflake Marketplace**

- **Description:** Discover and instantly access third-party datasets and applications.
- **Try Asking:** "Find weather data I can join with my sales data"

**Data Sharing**

- **Description:** Share live data with other Snowflake accounts without copying — zero latency, always fresh.
- **Try Asking:** "Share this dataset with our partner's Snowflake account"

**Data Clean Rooms**

- **Description:** Collaborate on sensitive data with partners without exposing raw records.
- **Try Asking:** "Set up a clean room to match customers with a partner"

---

## Governance & Security

**Horizon Catalog**

- **Description:** Unified catalog for discovery, lineage, and governance across all data assets.
- **Try Asking:** "Show me the lineage for this table"

**Semantic Views**

- **Description:** Define business-friendly data models with metrics, dimensions, and synonyms for AI/BI tools.
- **Try Asking:** "Create a semantic view for our revenue metrics"

**Access Control (RBAC)**

- **Description:** Role-based access control with fine-grained privileges on databases, schemas, and objects.
- **Try Asking:** "Grant read access to analysts on this schema"

**Row Access Policies**

- **Description:** Filter rows dynamically based on user context (role, region, department).
- **Try Asking:** "Restrict users to only see data from their region"

**Column Masking Policies**

- **Description:** Mask sensitive columns (SSN, email, etc.) based on user roles.
- **Try Asking:** "Mask the email column for non-admin users"

**Data Classification**

- **Description:** Automatically detect and tag PII and sensitive data using ML-based classifiers.
- **Try Asking:** "Scan this table for PII and sensitive data"

**Object Tagging**

- **Description:** Apply custom metadata tags to objects for governance and cost attribution.
- **Try Asking:** "Tag all tables in this schema with cost_center=marketing"

**Trust Center**

- **Description:** Monitor security posture with automated scanners and recommendations.
- **Try Asking:** "Show me security findings and recommendations"

---

## Developer Tools

**Snowsight**

- **Description:** Modern web UI for querying, visualizing, and managing Snowflake.
- **Try Asking:** "Show me query history for the last 24 hours"

**Snowflake CLI (snow)**

- **Description:** Command-line tool for managing Snowflake objects, deploying apps, and automation.
- **Try Asking:** "Deploy my Streamlit app using the CLI"

**Cortex Code**

- **Description:** AI-powered coding assistant for writing SQL, Python, and exploring your Snowflake environment.
- **Try Asking:** "Help me write a query to find duplicate customers"

**VS Code Extension**

- **Description:** Write and execute Snowflake SQL directly in Visual Studio Code.
- **Try Asking:** "Run this SQL file against Snowflake from VS Code"

**Git Integration**

- **Description:** Connect repositories to Snowflake for version-controlled deployments.
- **Try Asking:** "Connect my GitHub repo to sync SQL scripts"

**Workspaces**

- **Description:** File-based SQL development environment with Git integration in Snowsight.
- **Try Asking:** "Create a workspace for my analytics project"

## **11. Partner-Provided Resources**

**Composio**

- Link to docs: [https://docs.composio.dev/docs](https://docs.composio.dev/docs)

- Link to composio repo: [https://github.com/composiohq/composio](https://github.com/composiohq/composio)

- Link to TrustClaw (Your Personal OS): [https://www.trustclaw.app/](https://www.trustclaw.app/)

- Link to Composio Friction Log (log on anything you think is wrong, the winner gets a free airpod!): [https://tally.so/r/zxYGNk](https://tally.so/r/zxYGNk)

**CrewAI**

Please ensure `uv` is installed on your computers.

- Installation guide for uv also included on our docs:

  - [https://docs.crewai.com/en/installation](https://docs.crewai.com/en/installation)

  - [https://docs.crewai.com/](https://docs.crewai.com/)

- [Build your first CrewAI Flow](https://docs.crewai.com/en/guides/flows/first-flow)

- [Build your first Crew](https://docs.crewai.com/en/guides/crews/first-crew)

**Skyfire**

Welcome to Skyfire! This guide gives you everything you need to get up and running, fast. For deeper details, follow the linked [docs](https://docs.skyfire.xyz/reference/welcome) and reference implementations.

Setup Your Skyfire Account

Skyfire supports two roles:

- Buyer → Your agent creates identity tokens and / or payment tokens 

- Seller → Your service accepts identity and / or payment tokens and optionally charges payment tokens

You can do one or both.

For general Skyfire setup instructions, visit [Skyfire Setup](https://docs.skyfire.xyz/docs/skyfire-setup)

For more detailed information, visit:

- [Buyer Account Creation](https://docs.skyfire.xyz/docs/buyer-account-creation) 

- [Seller Account Creation](https://docs.skyfire.xyz/docs/seller-account-creation)

A more detailed version of the guide is accessible [here](https://drive.google.com/file/d/14p_93WP_1qamJQuhTv1VTuAwVuyETdWz/view?usp=sharing).

## **12. Judging & Submissions**

Judges will be taking place on **Saturday, February 28**. These judges are evaluating your **technical demos** in the following categories. *Show us what you have built* to solve our problem statements. Please **do not** show us a presentation. We'll be checking to ensure your project was built **entirely during the event**; no previous work is allowed. 

**|** **Teams should submit [here](https://cerebralvalley.ai/e/llama-lounge-agentic-hackathon/hackathon/submit) when they have completed hacking. In the submission form, you will have to submit a short one minute demo video.** This should be a video of what you have built, uploaded to Youtube, Loom, or somewhere else.

**Judging Criteria:**

1. **Impact (25%) —** What is the project’s long-term potential for success, growth and impact? Does it fit into the problem statement listed above? Is the project useful, and for who?

2. **Demo (50%) —** How well has the team implemented the idea? Does it work?

3. **Creativity (15%) —** Is the project’s concept innovative? Is their demo unique?

4. **Pitch (10%) *—*** How effectively does the team present their project?

**Judging Process**

Judging proceeds in two rounds:

- Hackers will be seen to a room of a group of judges: you’ll have 3 minutes to pitch followed by 1-2 minutes of Q/A

- The top **six** teams in ranking will get to demo on stage to a panel of judges; \~3 minutes to pitch followed by 2-3 minutes for Q/A.

Links related to getting started with using Composio
Developer Dashboard: https://platform.composio.dev/
Docs: https://docs.composio.dev/
Skills for building with composio using cursor and claude code: npx skills add composiohq/skills
CLI if you want to quickly setup composio api keys on your project curl -fsSL https://composio.dev/install | bash -> composio login -> composio init
If you are building personal assistants, checkout out our consumer dashboard: https://dashboard.composio.dev/
# Microsoft Copilot Architecture Map

Working map of how Microsoft 365 Copilot fits together, written as linked notes for Obsidian. Foundry to follow later.

Last updated: 28 December 2026 (Agent 365 expanded)

---

## Licence tags (one colour each)

- #licence/m365-copilot — Microsoft 365 Copilot (Premium) licence
- #licence/copilot-chat — Copilot Chat on the basic tier
- #licence/copilot-credits — billed through Copilot credits
- #licence/azure-consumption — Azure consumption (Foundry models billed per token)
- #licence/included-core — included with Microsoft 365 / Microsoft cloud subscriptions as a core capability (Agent 365 core)
- #licence/separate — needs its own product licence (Purview, Entra, Power Platform, Dynamics 365 and so on)
- #requires/copilot-plus-pc — needs a Copilot+ PC
- #microsoft-iq — part of the Microsoft IQ family of data sources
- #status/private-preview — in private preview (Today)
- #status/frontier — limited to Microsoft's Frontier early-access programme
- #availability/us-only — US only for now
- #research — confirm current names and licensing

---

## [[User]]

→ [[Copilot App]], [[Copilot in Microsoft 365 Apps]], [[Copilot Studio]], [[Agents]], [[Data Sources]]

---

## [[Copilot App]]

The Microsoft 365 Copilot app has been renamed the Microsoft Copilot app (rolling out from August 2026). Microsoft's own pages still mix the old and new names, and licence names on pricing pages still say Microsoft 365 Copilot.

- Surfaces: [[Windows]], [[Browser]], [[Mobile]] (phone and tablet)
- Features: [[Home]], [[Today]], [[Chat]], [[Cowork]], [[Code]], [[Autopilots]], [[Workflows]], [[Workspaces]], [[Plugins]], [[Agents]], [[Memory]]
- [[Home]] — generally available since 17 November 2026.
- [[Today]] → [[Outlook]] — command centre for mail, calendar, Teams, meetings and tasks. #status/private-preview
- [[Workspaces]] (corrected name, previously listed as Workbooks) → [[SharePoint]], [[OneDrive]]: bring files together from several locations and chat with them while they stay in their original source. Copilot Notebooks evolved into Workspaces, adding an activity feed, team presence and group ownership: Frontier from November 2026, worldwide rollout from December 2026. Copilot Chat users get limited capabilities; the full experience comes with the licence. #licence/m365-copilot
- [[Workflows]] — also referred to as automations; one node.
- [[Autopilots]] → [[Agent 365]], [[MXC]], [[Intune]], [[Entra]], [[Copilot Credits]] #availability/us-only #licence/m365-copilot #licence/copilot-credits
  - A persistent personal agent that runs in a cloud computer, not on your device, so no Copilot+ PC is needed.
  - Needs a Microsoft 365 Copilot licence plus Copilot credits (the licence does not include Autopilot usage), Frontier enrolment, an Entra Agent ID, and an MXC isolated environment (Intune Plan 1 or E3).
- [[Memory]] → [[Work IQ]] — Work IQ MCP exposes the user memory profile to authorised agents, read-only (rolling out December 2026). Not described as part of Work IQ itself.
- [[Agents]] has its own tab; [[Copilot App]], [[Plugins]] and [[Agents]] form a triangle.
- Pages is a cross-app feature, not a navigation item, so it is left off.
- [[Cowork]], [[Code]], [[Autopilots]] → [[Model Choice]]

### [[Code]]

→ [[Model Choice]], [[OneDrive]], [[SharePoint]], [[Copilot Managed Runtime]]

- Single HTML pages publish to [[OneDrive]].
- App data can be hosted in [[SharePoint]].
- Wider solutions publish to the [[Copilot Managed Runtime]].

### [[Cowork]]

Needs a Microsoft 365 Copilot licence; usage is billed in Copilot credits, priced from model use, context retrieval, tool calls and runtime. #licence/m365-copilot #licence/copilot-credits

[[Code]] works the same way: licence plus usage in Copilot credits.

→ [[Model Choice]], [[MCP Servers]], [[Skills]], [[Work IQ]], [[Data Sources]], [[Workflows]]

- [[Skills]] → [[Plugins]]
  - Reusable procedures in the open Agent Skills format: a SKILL.md file (name, description, instructions) plus optional scripts, references and assets, loaded only when a task needs them.
  - Now across Microsoft AI, not just Cowork: Copilot Chat (create from a chat or upload a SKILL.md or zip), Cowork (built-in, plugin and custom skills from OneDrive), Word, Excel and PowerPoint, Copilot Studio agents (new agent experience), Foundry (Toolbox, and managed skills via the Skills REST API in preview), Microsoft Agent Framework and GitHub Copilot.
  - One skill can run across a Studio agent, a workflow, Cowork and coding agents. Shared through plugins and the Microsoft Plugin Registry (public preview in Copilot Studio).
  - ← [[Cowork]], [[Copilot Chat]], [[Agents (Studio)]], [[Foundry Agent Service]] #licence/m365-copilot
- [[Work IQ]] links directly, as a data source.

## [[Plugins]]

→ [[Data Sources]], [[Agents]], [[Skills]]

---

## [[Copilot in Microsoft 365 Apps]]

→ [[Word]], [[Excel]], [[PowerPoint]], [[Teams]], [[Whiteboard]] → [[Model Choice]]

Microsoft lists Word, Excel, PowerPoint, [[OneNote]], [[Outlook]], Teams and [[SharePoint]].

- [[OneNote]] → [[SharePoint]]
- [[Whiteboard]] — Copilot in Whiteboard (suggest, categorise, summarise) in the desktop app, browser, iPad and Teams, with a Microsoft 365 Copilot licence. #licence/m365-copilot
- Basic (unlicensed) users: from 15 April 2026 Copilot was removed from Word, Excel, PowerPoint and OneNote for Copilot Chat users in tenants of more than 2,000 people. They keep Copilot Chat in the Copilot app (including the Word, Excel and PowerPoint agents) and Copilot in Outlook. Smaller tenants keep in-app Copilot with "standard access" (limited). In-product labels: "Copilot Chat (Basic)" and "M365 Copilot (Premium)".

### [[Teams]]

→ [[Work IQ]], [[Transcription]], [[Recap]], [[Facilitator]], [[Interpreter]], [[Agents in Chat and Group Chat]]

- [[Transcription]] → [[Teams]], [[Work IQ]]
- [[Recap]] → [[Teams]], [[Work IQ]]
- [[Facilitator]] → [[Teams]] only
- [[Interpreter]] → [[Teams]] only, and [[Copilot Credits]]: simultaneous interpretation includes 20 hours per person per month with the licence; consecutive interpretation is billed separately in Copilot credits. #licence/m365-copilot #licence/copilot-credits
- [[Channel Agent]] → [[Teams]] only
- [[Agents in Chat and Group Chat]] → [[Teams]] only
- [[Channel Agent]] — Microsoft agent in Teams channels, with the Microsoft 365 Copilot licence.
- Also with the licence: Copilot in Teams chats and channels, meetings and events, Teams Phone calls, Teams Rooms, and Facilitator for Teams Rooms.
- With Teams Premium (no Copilot licence needed): intelligent call and meeting recap, live translated captions and live translated transcription.

### [[Agent Mode]]

→ [[Word]], [[Excel]], [[PowerPoint]], [[Model Choice]]

- Premium models in agent mode are credit-billed through [[Model Choice]]; no direct credits link.

---

## [[Copilot Chat]]

- Basic tier → [[Web IQ]] only, except Outlook, where unlicensed users can ask about their inbox, calendar, meetings and other limited data (confirmed on Microsoft's Outlook support page) #licence/copilot-chat
- Basic tier no longer has Copilot inside Word, Excel, PowerPoint or OneNote in tenants of more than 2,000 people (since 15 April 2026); see [[Copilot in Microsoft 365 Apps]].
- Full licence → [[Work IQ]] #licence/m365-copilot
- → [[Model Choice]]

---

## [[Copilot Studio]]

→ [[Agents (Studio)]], [[Power Platform]]

- Licensing: the Microsoft 365 Copilot licence lets you build agents on the Microsoft Copilot harness, but agents running on that harness use Copilot credits. Licensed users running agents in Copilot Chat, Teams or SharePoint are not charged for answers or Graph grounding. Everything else is billed in Copilot credits.

- Bring your own model: Foundry-hosted models can be used in Studio agents (see [[Foundry Model Catalogue]]).

### [[Power Platform]]

→ [[Power Apps]], [[Power Automate]], [[Environments]], [[Power Platform Connectors]], [[Dataverse]], [[Copilot Managed Runtime]]

- Managed from the admin centre (see [[Copilot Control System]]).
- [[Power Platform Connectors]] → [[Custom Connectors]], [[On-premises Data Gateway]], [[Power Platform Data Policies]] — how Power Platform connects to third parties. #licence/separate
  - More than 1,000 prebuilt connectors, shared by Power Apps, Power Automate, Copilot Studio and Azure Logic Apps. The connector reference marks each one standard or premium, and flags MCP server connectors.
  - Licensing: Microsoft 365 licences cover Microsoft 365 data and standard connectors; premium connectors need Power Apps Premium or Power Automate Premium.
  - [[Custom Connectors]] → [[APIs]] — your own connector to any public or self-hosted API. Counts as premium; can be submitted for Microsoft certification.
  - [[On-premises Data Gateway]] — lets connectors reach systems on your own network.
- [[Power Platform Data Policies]] — admin rules in the Power Platform admin centre: each connector is business, non-business or blocked, and business and non-business connectors can't be used together. Microsoft-owned standard connectors can't be blocked. Also governs Copilot Studio agents (skills, HTTP requests, channels, event triggers); blocking connectors also blocks MCP server tools that rely on them. Not the same as Purview [[DLP]]. #licence/separate
- [[Copilot Managed Runtime]] → [[Code]], [[Cowork]], [[Copilot Studio]], [[Copilot Credits]] — generally available. Run code inside your tenant with sharing, live data connections and IT governance. Publish from Copilot Code, Cowork, Copilot Studio, Lovable or the SDK. Managed through Copilot credits and Power Platform environment routing. #licence/copilot-credits

### [[Agents (Studio)]]

→ [[Harness Types]], [[Tools]], [[Data Sources]], [[Publishing]], [[Model Choice]]

### [[Harness Types]]

→ [[Microsoft Copilot Harness]], [[Customer Conversation Harness]], [[Standard Harness]]

- All three harnesses → [[Data Sources]]

- Harness comparison (from Microsoft's harnesses overview):

| | Microsoft Copilot | Customer Conversation | Standard |
|---|---|---|---|
| Best for | Complex multi-step processes | Contact-centre voice and chat | Rule-based, structured conversations |
| Works with Office files | Yes | No | No |
| Skills and memory | Yes | Yes | No |
| Connectors, knowledge, MCP, connected agents | Yes | Yes | Prompt library and enterprise knowledge |
| Publishing | Internal or external | Website chat or phone number | Internal or external |
| Billing | Credits (licence to build) | Copilot credits | Standard licensing |

| Capability | Standard | Microsoft Copilot |
|---|---|---|
| Dataverse tables | Yes | Yes |
| MCP tool catalogue | Yes | Yes |
| Knowledge connectors | Yes | Yes |
| Azure AI Search knowledge | Yes | No |
| Manual authentication | Yes | No |
| Custom entities | Yes | No |
| Publish to SharePoint | Yes | No |
| Publish to WhatsApp | Yes | No |
| Publish to Dynamics 365 Contact Center | Yes | No |
| Work IQ, Web IQ, APIs | ? | ? |

### [[Tools]]

→ [[Data Sources]], [[MCP Servers]], [[APIs]]

#governance Tools let agents act and write back to systems.

### [[Publishing]]

→ [[Internal Channels]], [[External Channels]]

- [[Internal Channels]] → [[Microsoft 365 Copilot]], [[Teams]], [[SharePoint]]
- [[External Channels]] → [[Websites]], [[Custom Apps]], [[Messaging Channels]]
  - In the new Studio agents experience, Microsoft lists: demo website and web app (available); MCP client and A2A client (preview, early release environments); native apps through Direct Line, Facebook, WhatsApp, Slack, Telegram, GroupMe, Line, Twilio (SMS and voice), email, Genesys, LivePerson, Salesforce and ServiceNow (listed, not yet available there).
  - Teams publishing covers personal chats only; group and meeting chats aren't supported.

---

## [[Data Sources]]

Renamed from Connections: this is the hub for every data source.

→ [[Work IQ]], [[Web IQ]], [[Fabric IQ]], [[Foundry IQ]], [[MCP Servers]], [[APIs]], [[Power Platform Connectors]]

### [[Microsoft IQ]]

← [[Work IQ]], [[Web IQ]], [[Fabric IQ]], [[Foundry IQ]] #microsoft-iq

### [[Work IQ]]

→ [[Outlook]], [[SharePoint]], [[OneDrive]], [[Agents]], [[Work IQ Extensibility]], [[Work IQ API]], [[Work IQ MCP]], [[Microsoft IQ]]

- Teams, transcription and recap also link in (kept from earlier).
- [[Work IQ Extensibility]] — through A2A (agent to agent), the REST API, Work IQ MCP, Copilot connectors and the Work IQ CLI.
- [[Work IQ]] also draws on [[Dynamics 365]] and Power Platform data.
- [[Work IQ API]] → [[External Solutions]] #licence/copilot-credits
- [[Work IQ MCP]] (Model Context Protocol) → [[External Solutions]] #licence/copilot-credits
- Work IQ connections, per Microsoft:
  - Microsoft Graph tenant data: SharePoint and OneDrive files, Outlook email and calendar, Teams chats, channels and meeting transcripts, SharePoint lists, people and org structure, plus collaboration signals.
  - Business data from [[Dynamics 365]] and Power Apps ([[Dataverse]]).
  - External data through [[Copilot Connectors]] (indexed into Graph), [[Power Platform Connectors]] (into Dataverse), and federated connectors (early access, read live over MCP without indexing).
  - Three layers: Data, Memory and Inference.
  - Work IQ MCP gives agents 10 generic tools over mail, calendar, files, people, chat and sites. Licensed users get Work IQ in all Copilot experiences; custom and third-party agents use usage-based billing.
  - [[Dataverse]] → [[Work IQ]] and [[Power Platform Connectors]] → [[Work IQ]] (added 28 December 2026).

### [[Copilot Connectors]]

→ [[Work IQ]], [[Data Sources]]

- Index non-Microsoft data into Microsoft Graph so Copilot can search and ground on it.
- Not the same as [[Power Platform Connectors]], which give agents actions to take.

### [[MCP Servers]]

→ [[Microsoft MCP Servers]], [[Third-party MCP Servers]], [[Custom MCP Servers]], [[Agent 365]], [[Entra]], [[External Solutions]]

- [[Microsoft MCP Servers]] → [[Work IQ MCP]], [[Dataverse]]
- Governed in [[Agent 365]], authenticated through [[Entra]], and the way outside tools reach in.

- Knowledge sources in Studio fold into this node.
- [[MCP Servers]] and [[Work IQ]] are kept separate, with no link between them.
- [[APIs]] — in Copilot Studio, agent tools come in three types: Power Platform connectors (hundreds of services), [[MCP Servers]] and [[Workflows]] (multi-step, deterministic flows).

---

## [[Model Choice]]

Model choice appears almost everywhere, so it is one shared node that many parts link to.

### Models

- [[Auto]] — Microsoft picks the model
- [[Anthropic Models]] — Microsoft subprocessor in Copilot; independent processor in Foundry (see [[Model Hosting Levels]])
- [[OpenAI Models]] — mostly hosted and operated by Microsoft in Copilot; OpenAI-operated models are a subprocessor
- [[xAI Models]] — in Copilot, a Microsoft subprocessor (Microsoft lists the provider as SpaceXAI), switched on by admins through its own setting; also hosted in Foundry. Rollout: beyond Frontier from 15 December 2026, off by default, on by default from 21 January 2027.
- [[Mistral AI Models]] — in Copilot, a Microsoft subprocessor, available in Copilot Studio and Cowork (rolling out through Cowork for Frontier customers from mid-December 2026); also hosted in Foundry.

### Where model choice appears

← [[Copilot Chat]], [[Copilot in Microsoft 365 Apps]], [[Agents (Studio)]], [[Cowork]], [[Code]], [[Autopilots]]

### Licensing

- Premium models differ by service, so they are not tagged individually.

### [[Model Hosting Levels]]

Microsoft classifies every AI provider into one of three levels. The level, not the model name, decides which terms, data protection and residency commitments apply.

| Level | Who runs it | Terms | Admin control | Examples |
|---|---|---|---|---|
| Hosted and operated by Microsoft | Microsoft, on Azure | Microsoft DPA and Product Terms; data does not leave Microsoft | Standard | OpenAI models hosted in Azure, Microsoft MAI models, Black Forest Labs image models |
| Microsoft subprocessor | Third party, on Microsoft's behalf | Microsoft DPA, Product Terms and enterprise data protection still apply | Admin setting in the Microsoft 365 admin centre ("AI providers operating as Microsoft subprocessors") | Anthropic (since 7 January 2026), OpenAI-operated models, Mistral AI, xAI (SpaceXAI) |
| Independent processor | Third party, under its own terms | Provider's own terms, outside Microsoft's DPA and Product Terms | Off unless admins turn it on, in the Microsoft 365 or Power Platform admin centre | Microsoft's page names none |

- EU Data Boundary: Anthropic in Copilot has been outside it; processing moves inside the EU Data Boundary for EU and EFTA from December 2026 (admin setting changed 9 December 2026). Anthropic is on by default outside the EU and EFTA since January 2026.
- Foundry works differently: models are either sold directly by Azure (Microsoft Product Terms) or come from partners and community under the partner's terms. Claude in Foundry can be hosted on Azure or on Anthropic's infrastructure; in both cases Anthropic is the seller and an independent processor. So the same provider can be a subprocessor through Copilot and an independent processor through Foundry.
- Bring your own model: Foundry models used in Copilot Studio follow their Foundry terms.

### [[Microsoft MAI Models]]

- Microsoft AI's own model family, across reasoning, coding, image, voice and transcription. #licence/azure-consumption
- Hosted and operated by Microsoft, so data does not leave Microsoft.
- Already inside Copilot features: image generation in Copilot and PowerPoint (also Bing), and coding in GitHub Copilot and VS Code.
- In Foundry, sold directly by Azure; speech models are also offered through Azure Speech.
- Several are still in private or public preview; none are open source.
- Not linked to [[Model Choice]] yet: they power features in the background rather than appearing in Copilot's model picker. #research (watch)

---

## [[Foundry Model Catalogue]]

All models in this catalogue are hosted in Microsoft Foundry. Foundry is the hosting layer; Copilot Studio consumes them from there.

- Scale: 11,000+ models
- Providers: [[Microsoft MAI Models]], [[OpenAI Models]], [[Anthropic Models]], [[xAI Models]], [[Meta Models]], [[Mistral AI Models]], [[Cohere Models]], [[Hugging Face Models]], [[NVIDIA Models]], [[Stability AI Models]], [[Black Forest Labs Models]]
- Premium models are not named individually, as they change quickly.
- Two sourcing groups: models sold directly by Azure (Microsoft terms, support and SLAs), and models from partners and community, which are most of the catalogue.
- Deployment: serverless pay-per-token (Global, Data Zone or regional; standard, provisioned or batch), managed compute (VM hours in your subscription), and instant access (preview).
- Pick the right model for the right job at the right time.

### Where Foundry models go

→ [[Agents (Studio)]] only, for now. They do not yet reach the wider Copilot surfaces (Copilot App, Office apps, Copilot Chat). #research (watch for change)

### Billing

- Charged on consumption, per token, not through the Copilot licence. #licence/azure-consumption

### [[Guardrails]]

- Customise model and agent safety for Foundry-hosted models, including ones brought into Copilot Studio.
- Content filters for hate, sexual, self-harm and violence, each set stricter or looser.
- Also covers prompt attacks, indirect attacks, protected material, personal data and task adherence.
- Agents can have guardrails on tool calls.
- Choose to annotate, or annotate and block.

### [[Sovereignty]]

- Choose where a model is hosted and where processing happens.
- Lets organisations with data residency requirements keep AI workloads in-region.
- #governance Links to the compliance layer when we build it.

### [[Foundry Agent Service]]

→ [[Foundry Model Catalogue]], [[Foundry IQ]], [[Foundry Tools]], [[Observability and Evaluations]], [[Guardrails]]

- A managed platform to build, deploy and scale agents (prompt agents and hosted agents), using any framework and any model in the catalogue.
- Handles conversations, tool calls, identity and safety. You pay for the models and tools agents use. #licence/azure-consumption

### [[Model Router]]

→ [[Foundry Model Catalogue]]

- Generally available. A trained model that routes each prompt in real time to the best-fit model, balancing cost, performance and quality. Deployed like any Foundry model; also works in Agent Service. #licence/azure-consumption

### [[Observability and Evaluations]]

- Tracing, monitoring and evaluation share one data model, with Application Insights and OpenTelemetry export.
- The agent optimiser (preview) suggests better instructions, tools and model choices. #licence/azure-consumption

### [[Foundry Control Plane]]

→ [[Foundry Agent Service]], [[Observability and Evaluations]]

- Fleet-wide governance and monitoring for agents, models and tools across Foundry projects, including first- and third-party agents.
- Four pillars: controls, observability, security (Defender and Purview) and fleet-wide operations.
- Priced on observability, guardrails and Microsoft Security usage. #licence/azure-consumption

### [[Foundry Tools]]

→ [[MCP Servers]]

- The Foundry tool catalog (generally available): built-in tools, catalogue tools including MCP servers, and custom tools.
- Toolbox shares a curated set of tools through one MCP-compatible endpoint that any framework can use. #licence/azure-consumption

### [[AI FinOps]]

→ [[Foundry Agent Service]], [[Foundry Model Catalogue]]

- Plan, track, control and optimise AI spend in the Foundry portal and Azure Cost Management.
- Track: cost by subscription, project, agent and model deployment. Foundry tags model charges with the project and agent name, so finance can charge back by project in Cost Management. Cost data typically appears 8 to 24 hours after use.
- Control: Cost Management budgets (GA); Foundry cost controls (preview) alert or block requests when spend or tokens reach a budget.
- FinOps toolkit: Microsoft's open-source tools and FinOps hubs, released monthly; version 15 (October 2026) adds an agent plugin that brings cost data into AI tools.
- Copilot Studio and Cowork billed through Azure also show up in Cost Management exports. #licence/azure-consumption

---

## [[Enterprise Data Protection]]

The green shield across all Copilots. Stands on its own, with no links.

- About where the Copilot tooling and models run, not about your data or what it connects to.
- Microsoft's own definition: controls and commitments under the Data Protection Addendum and Product Terms for users of Microsoft Copilot and Copilot Chat. Prompts and responses get the same protection as email in Exchange and files in SharePoint, and aren't used to train foundation models. Web search queries sit outside it (Bing, Microsoft as independent controller). Alex has kept our wording; Microsoft's is here for reference.
- This is where localised processing and retention commitments come from, such as GDPR and other national requirements.

---

## [[Copilot Control System]]

Microsoft's framework of controls for Microsoft 365 Copilot, Copilot Chat, prebuilt agents and Studio agents published to Microsoft 365. Settings live mainly in the Microsoft 365 admin centre, Power Platform admin centre and Copilot Studio. Some newer Learn pages call it "Copilot controls".

Three pillars (the key settings to call out):
- Security and governance — data security, AI security, compliance and privacy. Foundational controls come with E3 (admin centre, [[SharePoint Advanced Management]], Purview); optimised controls with E5 (Purview, Defender for Cloud Apps).
- Management controls — licensing and metering, agent lifecycle (deploy, govern, retire agents and connectors), customisation.
- Measurement and reporting — mainly [[Usage Analysis]] through Copilot Analytics.

→ [[Copilot Credits]], [[Model Choice]], [[Agent 365]], [[MCP Servers]], [[Purview]], [[Entra]], [[Defender]], [[Power Platform]]

- Create profiles, manage credits, manage models.

### [[Copilot Credits]]

Its own node. The common currency for agents since 1 September 2025 (previously "messages"), shared across eligible services. Buy pay-as-you-go or as a prepaid pool. #licence/copilot-credits

- Two ways to buy, using the same currency and controls (per Microsoft's "Billing models overview" slide):
  - Pay-as-you-go: US$0.01 per credit, flexible to scale up or down, no commitment.
  - Prepaid Copilot Credits: for predictable usage, the lowest per-credit cost, on an annual term.
- Value: one Copilot credit = US$0.01 at the pay-as-you-go rate, per Microsoft's Copilot Credits Guide.
- Consumption is driven by four things, as named in Microsoft's Copilot Credits Guide. Microsoft's billing slide calls them model used, context volume, orchestration and tools & actions; its "orchestration" is the Guide's runtime.
  - [[Credits: Models]]
  - [[Credits: Context]]
  - [[Credits: Runtime]]
  - [[Credits: Tools]]

← [[Copilot Control System]], [[Model Choice]], [[Interpreter]], [[Copilot Managed Runtime]]


### [[SharePoint Advanced Management]]

→ [[Copilot Control System]], [[SharePoint]] — oversharing controls in the Copilot admin area; key to tidy up before rollout.

### [[Usage Analysis]]

→ [[Copilot Control System]] (usage reports), [[Viva Insights]] (user analytics, including the Copilot Analytics dashboard)

- Microsoft 365 admin centre: Readiness report and Usage report (adoption, activity trends, top agents). AI Administrator role.
- Viva Insights: Copilot Dashboard (adoption, impact, ROI) and Copilot Analytics analyst tools (report templates, Power BI, custom queries).
- Purview audit log: Copilot activity and prompts.
- Power Platform admin centre: Copilot Studio consumption and capacity.
- Copilot Studio: per-agent analytics.

### Security trio

- [[Purview]] → [[Copilot Control System]], [[Work IQ]], [[Agent 365]], [[DLP]], [[Sensitivity Labels]] — data security and compliance. Microsoft lists 11 capabilities for Copilot: DSPM for AI, auditing, data classification, sensitivity labels, encryption, DLP, Insider Risk Management (risky AI usage), communication compliance, eDiscovery, Data Lifecycle Management (retention) and Compliance Manager.
- [[Entra]] → [[Agents]], [[Agents (Studio)]] — identity for agents, and conditional access
- [[Defender]] → [[Agents]], [[Agents (Studio)]] — threat detection and protection #research (upskill)

### [[Agent 365]]

The registry of every agent: Microsoft, partner, your own and other platforms. Shows risk signals from Entra, Defender and Purview, and manages spend in Copilot credits. Microsoft calls it the observability platform for AI: management, governance, security and business value. #licence/included-core #licence/separate

**Licensing: two tiers.**
- Core capabilities are included with Microsoft cloud subscriptions.
- Premium needs the Agent 365 licence: US$15 per user per month standalone, or included in Microsoft 365 E7 (US$99, which bundles E5, Microsoft 365 Copilot, the Entra Suite and Agent 365).
- Licensed per user (whoever uses, owns, sponsors or manages the agent); agents need no licence of their own, and there are no per-agent charges.
- Works best with E5; a few features need E5 or E7. Not included in E3 or E5.

| Area | Core (included) | Premium (Agent 365 licence) |
|---|---|---|
| Registry | Agent Registry, Connected Platforms, multi-tenant management | Graph API access |
| Visibility | Usage insights for Microsoft agents | Agent Map; usage insights for non-Microsoft agents |
| Identity | Entra Agent ID | Access packages, lifecycle workflows, Conditional Access and identity protection |
| Governance | Admin actions (approve, publish, deploy, block, delete, reassign owner); tenant-wide tool control | Condition-based lifecycle rules, policy templates |
| Data (Purview) | Audit logs and eDiscovery | DLP, sensitivity labels, Insider Risk, DSPM AI observability, Data Lifecycle Management, Compliance Manager |
| Threats (Defender) | Shadow AI agent discovery (E5/E7) | Misconfiguration and exposure, alerts and tool-call blocking, threat hunting |
| Devices (Intune) | Block common unmanaged agent tools (E5/E7) | Device compliance for agents, Windows 365 for Agents enrolment |
| Cost | Spending policies and dashboards for Microsoft agents | Non-Microsoft agents and services |

→ [[Agents]], [[Agents (Studio)]], [[Microsoft Agents]], [[Third-party Agents]], [[Autopilots]], [[Windows 11]], [[Agent 365 Cost Management]], [[Agent 365 Business Analytics]], [[Agent Registry]], [[Agent Map]], [[Tools Registry]], [[Entra Agent ID]], [[Agent Governance]], [[Agent 365 SDK]], [[Defender]], [[Intune]]

- [[Agent Registry]] — every agent in one inventory in the Microsoft 365 admin centre: owner, usage, permissions and risk signals. Connected Platforms sync non-Microsoft agents in; multi-tenant management covers several tenants. #licence/included-core (Graph API access is premium)
- [[Agent Map]] — visual map of agent connections, usage, behaviour and relationships, grouped by platform. #licence/separate
- [[Tools Registry]] → [[MCP Servers]], [[Plugins]], [[Skills]] — Microsoft, third-party and custom plugins, skills and MCP servers in one registry; control which tools agents can use tenant-wide and block MCP servers. #licence/included-core
- [[Entra Agent ID]] → [[Entra]] — each agent gets its own identity for access and lifecycle. #licence/included-core; access packages, lifecycle workflows, Conditional Access and identity protection are premium.
- [[Agent Governance]] — approvals, ownership, publish, deploy, block and delete (core); condition-based lifecycle rules and policy templates (premium). Purview keeps the audit record.
- [[Agent 365 SDK]] → [[MCP Servers]] — identity, governed MCP tooling (including Work IQ) and notifications for agents built to plug into Agent 365; observability through OpenTelemetry. #licence/included-core
- Security: risk signals from [[Defender]], [[Entra]] and [[Purview]] in one place; block a risky agent straight away. Purview stops oversharing, Defender watches for threats and can block tool calls, [[Intune]] adds device compliance for agents.

- [[Agent 365 Cost Management]] → [[Copilot Credits]] — spending policies and alerts at tenant, group, user, agent and environment level; dashboards by user, group, feature and model family; set which model families each group can use, including what Auto picks in Cowork; charge usage to Azure subscriptions or resource groups; delegate policy management; route credit requests to tools such as ServiceNow; manage via Graph APIs; project spend in the action centre. Users see their own credit use in Copilot Studio and Copilot Code. Core for Microsoft agents; non-Microsoft agents and services are premium. #licence/included-core #licence/separate
- [[Agent 365 Business Analytics]] → [[Copilot Credits]] — where AI spend delivers value: usage, spend forecasting and recommendations, measured by use case with assisted hours, assisted value, success rate and satisfaction. Covers Microsoft and non-Microsoft AI. Filter by manager hierarchy, organisation and job function; gather feedback through Pulse; export to Fabric, Power BI, data warehouses or MCP. Needs at least one Microsoft 365 Copilot licence in the tenant. Roadmap 583100 adds AI value and task completion metrics to the admin centre. #licence/included-core #licence/separate #status/frontier #research (licensing after Frontier)

- [[Microsoft Agents]] — Microsoft's support page names eight: Researcher, Analyst, Visual Creator, Idea Coach, Writing Coach, Prompt Coach, Learning Coach and Career Coach. In Teams: Facilitator and [[Channel Agent]]. Plus the role-based agents below.
  - [[Copilot for Sales]], [[Copilot for Service]], [[Copilot for Finance]] → [[Dynamics 365]] — role-based agents, included with the Microsoft 365 Copilot licence #licence/m365-copilot
  - [[Copilot for Legal]] → [[Word]] — generally available since 15 October 2026, with more than 20 legal skills, delivered as a legal plugin in Word desktop (on by default) and a plugin users add in Cowork. Grew out of the Legal agent in Word. Included with a Microsoft 365 Copilot commercial licence, no separate price; Cowork use draws on Copilot credits. Admins control the Word plugin through the "Legal Skills in M365 Copilot in Word" policy. #licence/m365-copilot

### [[Dynamics 365]]

→ [[Dataverse]]

- Customer engagement apps such as Sales and Customer Service run on Dataverse.
- Finance and Supply Chain have their own database and integrate with Dataverse.
- [[Third-party Agents]] — from partners.
- [[Windows 11]] — local agents in MXC, in the hybrid intelligence cluster.

## [[Agents]]

→ [[Agent 365]], [[Copilot Studio]], [[Agent Builder]], [[Work IQ]], [[Plugins]], [[Copilot App]], [[Entra]], [[Defender]]

- [[Agent Builder]] — build agents inside Copilot.

### [[Intune]]

← [[MXC]] — device management; MXC agent activity can connect to Intune alongside Agent 365.

---

## [[Hybrid Intelligence]]

Microsoft's Windows strategy, announced 7 October 2026: run AI locally on the PC or in the cloud, wherever each task fits best, under user and IT control. Not linked to the main Copilot surfaces yet. #requires/copilot-plus-pc

→ [[Copilot+ PC]], [[Windows 11]], [[Local Models]], [[GitHub HydraFusion]]

- [[Copilot+ PC]] — device requirement: an NPU of 40+ TOPS and 16 GB of RAM. Not every Windows device can do this. #requires/copilot-plus-pc
- [[Windows 11]] → [[MXC]]
- [[MXC]] — Microsoft Execution Containers. Generally available on Windows 11. Local agents and apps run in a container; organisations set which files and networks an agent can reach, enforced at runtime. Already supported by GitHub Copilot, Codex and OpenClaw. Three modes: Enforcement, Learning and Permissive. Also the isolated environment Autopilot needs. Intune policy for MXC process containers is announced as "coming soon", with no date.
  - [[MXC]] → [[Local Agents]], [[Local Apps]] — both run locally on the PC, isolated inside the container.
  - [[MXC]] → [[Agent 365]] (on-device controls announced, no date yet) #research, [[Intune]]
- [[Local Models]] — on-device models; Windows ML adds llama.cpp support across GPU, NPU and CPU. #requires/copilot-plus-pc
- [[GitHub HydraFusion]] → [[Local Models]] — routes GitHub Copilot work between cloud and on-device models. Experimental preview in the GitHub Copilot app, GitHub Copilot CLI and Visual Studio Code.

Fact check (14 December 2026):
- The October announcement named GitHub Copilot (through HydraFusion). It did not name Microsoft 365 Copilot. #research (watch for this)
- There is no "efficient" mode; MXC's modes are Enforcement, Learning and Permissive.

## Integration types

A separate lens from licensing: every node where something connects into or out of Copilot, tagged by type. In the map, turn on Integration view. Publishing channels are deliberately not tagged.

### Connectors #integration/connector
[[Copilot Connectors]], [[Power Platform Connectors]], [[Custom Connectors]], [[On-premises Data Gateway]]

### MCP #integration/mcp
[[MCP Servers]], [[Microsoft MCP Servers]], [[Third-party MCP Servers]], [[Custom MCP Servers]], [[Work IQ MCP]], [[Foundry Tools]]

### APIs #integration/api
[[APIs]], [[Work IQ API]]

### Agent to agent #integration/a2a
[[Work IQ Extensibility]] (A2A, plus the REST API, MCP, connectors and CLI)

### Extensions #integration/extension
[[Plugins]], [[Skills]], [[Tools]]

### Outbound #integration/outbound
[[External Solutions]]

17 nodes in all.

---

## Licence tagging

Every node tagged by how it is paid for. Nodes with two tags sit under both. On the map, turn on Licence view to see this as colour.

### Microsoft 365 Copilot licence

[[Copilot App]], [[Windows]], [[Browser]], [[Mobile]], [[Chat]], [[Cowork]], [[Code]], [[Autopilots]], [[Workflows]], [[Workspaces]], [[Plugins]], [[Home]], [[Today]], [[Memory]], [[Skills]], [[Copilot in M365 Apps]], [[Word]], [[Excel]], [[PowerPoint]], [[Teams]], [[Recap]], [[Facilitator]], [[Channel Agent]], [[Interpreter]], [[Agents in Chat and Group Chat]], [[Whiteboard]], [[OneNote]], [[Agent Mode]], [[Copilot Chat]], [[Copilot Studio]], [[Agents (Studio)]], [[Harness Types]], [[Standard Harness]], [[Microsoft Copilot Harness]], [[Tools]], [[Publishing]], [[Work IQ]], [[Web IQ]], [[Microsoft IQ]], [[Outlook]], [[Copilot Connectors]], [[Agents]], [[Agent Builder]], [[Model Choice]], [[Auto]], [[Anthropic Models]], [[OpenAI Models]], [[xAI Models]], [[Mistral AI Models]], [[Copilot Control System]], [[Microsoft Agents]], [[SharePoint Advanced Management]], [[Usage Analysis]], [[Copilot for Sales]], [[Copilot for Service]], [[Copilot for Finance]], [[Copilot for Legal]]

### Copilot credits

[[Cowork]], [[Code]], [[Autopilots]], [[Interpreter]], [[Copilot Studio]], [[Copilot Managed Runtime]], [[Agents (Studio)]], [[Harness Types]], [[Standard Harness]], [[Microsoft Copilot Harness]], [[Customer Conversation Harness]], [[Tools]], [[Publishing]], [[Work IQ API]], [[Work IQ MCP]], [[Copilot Credits]], [[Credits: Models]], [[Credits: Context]], [[Credits: Runtime]], [[Credits: Tools]]

### Azure consumption

[[Foundry IQ]], [[Anthropic Models]], [[OpenAI Models]], [[xAI Models]], [[Foundry Model Catalogue]], [[Microsoft MAI Models]], [[Meta Models]], [[Hugging Face Models]], [[Mistral AI Models]], [[Cohere Models]], [[NVIDIA Models]], [[Stability AI Models]], [[Black Forest Labs Models]], [[Foundry Agent Service]], [[Model Router]], [[Observability and Evaluations]], [[Foundry Control Plane]], [[Foundry Tools]], [[AI FinOps]], [[Guardrails]], [[Sovereignty]]

### Copilot Chat (basic)

[[Chat]], [[Copilot Chat]], [[Web IQ]]

### Included with Microsoft 365 (core)

[[Agent 365]], [[Agent Registry]], [[Tools Registry]], [[Entra Agent ID]], [[Agent Governance]], [[Agent 365 SDK]], [[Agent 365 Cost Management]], [[Agent 365 Business Analytics]]

### Separate licence

[[Transcription]], [[Power Platform]], [[Environments]], [[Power Platform Connectors]], [[Custom Connectors]], [[On-premises Data Gateway]], [[Power Platform Data Policies]], [[Dataverse]], [[Power Apps]], [[Power Automate]], [[SharePoint]], [[OneDrive]], [[Fabric IQ]], [[Agent 365]], [[Agent 365 Cost Management]], [[Agent 365 Business Analytics]], [[Agent Registry]], [[Agent Map]], [[Entra Agent ID]], [[Agent Governance]], [[Purview]], [[DLP]], [[Sensitivity Labels]], [[Viva Insights]], [[Dynamics 365]], [[Entra]], [[Intune]], [[Defender]]

Not tagged: structural hubs and placeholders (data sources, MCP servers, APIs, publishing channels, external solutions), and the hybrid intelligence cluster, which carries the Copilot+ PC tag instead.

---

## GitHub launch plan (Copilot Architectural Brain)

Decisions so far, for when the repository is set up.

### Structure
- **The brain** — this notes file — is the master: open data that the community contributes to.
- **Things built on it** are separate contributions. The first is Alex's A1 poster, a showcase of what the brain makes possible. Others can build their own, such as the model bake-off posters.

### Licence and credit
- Put the notes and data under Creative Commons Attribution (CC BY).
- Attribution line: "Built from the Copilot Architectural Brain by Alex".
- Keep the brain logo outside the CC licence, with simple usage guidelines. Encourage people to add the badge to anything built from the brain, though the licence itself can only require the text credit.

### Disclaimer
- Add to the README, the poster and anything built from the brain: "An independent community project, not affiliated with or endorsed by Microsoft."
- Microsoft logos (such as Copilot) may be used as non-commercial community content, in line with past MVP work like the Copilot cheese wheel. Check Microsoft's brand guidelines, or with an MVP contact, if unsure.
- This is a starting point, not legal advice.

### Contributions
- Issue template asking for: the node, the change, and a Microsoft source link.
- Review issues, fold accepted changes into the next version, and credit contributors.

### Versioning
- Small additions or fixes: 1.1, 1.2 and so on. A big Microsoft change, such as a new licence model: 2.0.
- Keep a short changelog in this file.
- The poster carries its version, date and the model that built it.

### Launch ideas
- Model bake-off: the same brief run through several models, with people voting on the posters.

---

## Official links

Official Microsoft sources for each node (Microsoft Learn first, then Microsoft blogs and support pages). Checked 25 December 2026; re-check periodically.

- [[Copilot App]]: [Introducing the new Copilot with Home, Code and Autopilot](https://blogs.microsoft.com/blog/2026/09/25/introducing-the-new-copilot-with-home-code-and-autopilot/) · [Copilot Cowork common questions](https://learn.microsoft.com/en-us/microsoft-365/copilot/cowork/cowork-faq) · [The Microsoft 365 app transition to the Microsoft Copilot app](https://support.microsoft.com/microsoft-365-copilot/the-microsoft-365-app-transition-to-the-microsoft-365-copilot-app)
- [[Windows]]: [Copilot Cowork common questions](https://learn.microsoft.com/en-us/microsoft-365/copilot/cowork/cowork-faq) · [Introducing the new Copilot with Home, Code and Autopilot](https://blogs.microsoft.com/blog/2026/09/25/introducing-the-new-copilot-with-home-code-and-autopilot/)
- [[Browser]]: [Copilot Cowork common questions](https://learn.microsoft.com/en-us/microsoft-365/copilot/cowork/cowork-faq) · [Introducing the new Copilot with Home, Code and Autopilot](https://blogs.microsoft.com/blog/2026/09/25/introducing-the-new-copilot-with-home-code-and-autopilot/)
- [[Mobile]]: [Copilot Cowork common questions](https://learn.microsoft.com/en-us/microsoft-365/copilot/cowork/cowork-faq) · [Introducing the new Copilot with Home, Code and Autopilot](https://blogs.microsoft.com/blog/2026/09/25/introducing-the-new-copilot-with-home-code-and-autopilot/)
- [[Chat]]: [Privacy and protections in Copilot Chat](https://learn.microsoft.com/copilot/privacy-and-protections) · [Frequently asked questions about Copilot](https://learn.microsoft.com/en-us/copilot/faq)
- [[Cowork]]: [Copilot Cowork is now generally available](https://microsoft.com/en-us/microsoft-365/blog/2026/06/16/copilot-cowork-is-now-generally-available) · [Copilot Cowork overview](https://learn.microsoft.com/microsoft-365/copilot/cowork) · [Cowork admin and governance](https://learn.microsoft.com/en-ca/microsoft-365/copilot/cowork/cowork-admin-governance)
- [[Code]]: [Introducing the new Copilot with Home, Code and Autopilot](https://blogs.microsoft.com/blog/2026/09/25/introducing-the-new-copilot-with-home-code-and-autopilot/) · [Copilot Credits Guide](https://www.microsoft.com/licensing/guidance/CopilotCreditsGuide) · [Copilot Managed Runtime](https://learn.microsoft.com/en-us/copilot/managed-runtime/)
- [[Autopilots]]: [Autopilot requirements](https://learn.microsoft.com/copilot/autopilot/requirements) · [Introducing the new Copilot with Home, Code and Autopilot](https://blogs.microsoft.com/blog/2026/09/25/introducing-the-new-copilot-with-home-code-and-autopilot/)
- [[Plugins]]: [Copilot Cowork common questions](https://learn.microsoft.com/en-us/microsoft-365/copilot/cowork/cowork-faq) · [Agent Builder, skills and plugins](https://learn.microsoft.com/plugins/agent-builder)
- [[Home]]: [Introducing the new Copilot with Home, Code and Autopilot](https://blogs.microsoft.com/blog/2026/09/25/introducing-the-new-copilot-with-home-code-and-autopilot/)
- [[Memory]]: [Work IQ overview](https://learn.microsoft.com/microsoft-365/copilot/extensibility/work-iq/)
- [[Skills]]: [Create and edit skills with Copilot](https://support.microsoft.com/en-us/microsoft-365-copilot/create-edit-skills-copilot) · [Skills in Copilot Studio](https://learn.microsoft.com/microsoft-copilot-studio/agents-experience/skills-overview) · [Cowork plugin development](https://learn.microsoft.com/microsoft-365/copilot/cowork/cowork-plugin-development) · [Agent Skills in Microsoft Agent Framework](https://devblogs.microsoft.com/agent-framework/give-your-agents-domain-expertise-with-agent-skills-in-microsoft-agent-framework)
- [[Copilot in M365 Apps]]: [Microsoft 365 Copilot service description](https://learn.microsoft.com/en-us/office365/servicedescriptions/office-365-platform-service-description/microsoft-365-copilot) · [How Copilot Chat works in Microsoft 365 apps](https://support.microsoft.com/microsoft-365-copilot/how-copilot-chat-works-in-microsoft-365-apps) · [Microsoft 365 Copilot in the apps you use](https://www.microsoft.com/en-ca/microsoft-365-copilot/in-apps-for-work)
- [[Word]]: [How Copilot Chat works in Microsoft 365 apps](https://support.microsoft.com/microsoft-365-copilot/how-copilot-chat-works-in-microsoft-365-apps) · [Microsoft 365 Copilot service description](https://learn.microsoft.com/en-us/office365/servicedescriptions/office-365-platform-service-description/microsoft-365-copilot) · [What you can do with Microsoft Copilot](https://support.microsoft.com/en-au/topic/what-you-can-do-with-microsoft-copilot-e727a38d-0e68-4841-92d6-dc2e39a95ea6)
- [[Excel]]: [How Copilot Chat works in Microsoft 365 apps](https://support.microsoft.com/microsoft-365-copilot/how-copilot-chat-works-in-microsoft-365-apps) · [Microsoft 365 Copilot service description](https://learn.microsoft.com/en-us/office365/servicedescriptions/office-365-platform-service-description/microsoft-365-copilot) · [What you can do with Microsoft Copilot](https://support.microsoft.com/en-au/topic/what-you-can-do-with-microsoft-copilot-e727a38d-0e68-4841-92d6-dc2e39a95ea6)
- [[PowerPoint]]: [How Copilot Chat works in Microsoft 365 apps](https://support.microsoft.com/microsoft-365-copilot/how-copilot-chat-works-in-microsoft-365-apps) · [Microsoft 365 Copilot service description](https://learn.microsoft.com/en-us/office365/servicedescriptions/office-365-platform-service-description/microsoft-365-copilot) · [What you can do with Microsoft Copilot](https://support.microsoft.com/en-au/topic/what-you-can-do-with-microsoft-copilot-e727a38d-0e68-4841-92d6-dc2e39a95ea6)
- [[Teams]]: [Overview of AI in Microsoft Teams for IT admins](https://learn.microsoft.com/en-us/microsoftteams/copilot-ai-agents-overview) · [Use Copilot in Microsoft Teams meetings](https://support.microsoft.com/en-us/copilot-teams) · [Microsoft 365 Copilot service description](https://learn.microsoft.com/en-us/office365/servicedescriptions/office-365-platform-service-description/microsoft-365-copilot)
- [[Transcription]]: [Use Copilot in Microsoft Teams meetings](https://support.microsoft.com/en-us/copilot-teams) · [Overview of AI in Microsoft Teams for IT admins](https://learn.microsoft.com/en-us/microsoftteams/copilot-ai-agents-overview)
- [[Recap]]: [Use Copilot in Microsoft Teams meetings](https://support.microsoft.com/en-us/copilot-teams) · [Overview of AI in Microsoft Teams for IT admins](https://learn.microsoft.com/en-us/microsoftteams/copilot-ai-agents-overview)
- [[Facilitator]]: [Facilitator in Microsoft Teams meetings](https://support.microsoft.com/en-us/office/facilitator-in-microsoft-teams-meetings-37657f91-39b5-40eb-9421-45141e3ce9f6) · [Keep meetings focused with Facilitator in Teams](https://techcommunity.microsoft.com/blog/microsoft365insiderblog/keep-meetings-focused-and-production-with-facilitator-in-teams/4456029) · [Overview of AI in Microsoft Teams for IT admins](https://learn.microsoft.com/en-us/microsoftteams/copilot-ai-agents-overview)
- [[Channel Agent]]: [Overview of AI in Microsoft Teams for IT admins](https://learn.microsoft.com/en-us/microsoftteams/copilot-ai-agents-overview)
- [[Interpreter]]: [Interpreter in Microsoft Teams meetings and calls](https://support.microsoft.com/en-us/topic/c7efe2bb-535d-42ab-a5c4-d2d91619b46d) · [Manage Interpreter agent for your organisation](https://learn.microsoft.com/microsoftteams/interpreter-agent-teams) · [Overview of AI in Microsoft Teams for IT admins](https://learn.microsoft.com/en-us/microsoftteams/copilot-ai-agents-overview)
- [[Agents in Chat and Group Chat]]: [Overview of AI in Microsoft Teams for IT admins](https://learn.microsoft.com/en-us/microsoftteams/copilot-ai-agents-overview)
- [[Whiteboard]]: [Microsoft 365 Copilot in the apps you use](https://www.microsoft.com/en-ca/microsoft-365-copilot/in-apps-for-work) · [Microsoft 365 Copilot video tutorials](https://support.microsoft.com/en-us/topic/25a1b328-79be-4e8a-af96-1f894e52bcf6)
- [[OneNote]]: [How Copilot Chat works in Microsoft 365 apps](https://support.microsoft.com/microsoft-365-copilot/how-copilot-chat-works-in-microsoft-365-apps) · [Microsoft 365 Copilot service description](https://learn.microsoft.com/en-us/office365/servicedescriptions/office-365-platform-service-description/microsoft-365-copilot)
- [[Agent Mode]]: [How Copilot Chat works in Microsoft 365 apps](https://support.microsoft.com/microsoft-365-copilot/how-copilot-chat-works-in-microsoft-365-apps)
- [[Copilot Chat]]: [Privacy and protections in Copilot Chat](https://learn.microsoft.com/copilot/privacy-and-protections) · [Frequently asked questions about Copilot](https://learn.microsoft.com/en-us/copilot/faq) · [How Copilot Chat works in Microsoft 365 apps](https://support.microsoft.com/microsoft-365-copilot/how-copilot-chat-works-in-microsoft-365-apps)
- [[Copilot Studio]]: [Copilot Studio billing and licensing](https://learn.microsoft.com/microsoft-copilot-studio/billing-licensing) · [Copilot Studio harnesses overview](https://learn.microsoft.com/en-us/microsoft-copilot-studio/harnesses-overview) · [Key concepts: publish and deploy your agent](https://learn.microsoft.com/en-gb/microsoft-Copilot-studio/publication-fundamentals-publish-channels)
- [[Power Platform]]: [Explore Microsoft Power Platform (training)](https://learn.microsoft.com/en-ca/training/modules/describe-business-value-microsoft-power-platform-services/2-explore-microsoft-power-platform) · [Power Platform developer overview](https://learn.microsoft.com/power-platform/developer/get-started) · [Power Platform environments overview](https://learn.microsoft.com/power-platform/admin/environments-overview)
- [[Environments]]: [Power Platform environments overview](https://learn.microsoft.com/power-platform/admin/environments-overview) · [Manage Power Platform environments](https://learn.microsoft.com/power-platform/admin/manage-environments) · [Create and manage environments](https://learn.microsoft.com/en-nz/power-platform/admin/create-environment)
- [[Power Platform Connectors]]: [Examine Power Platform connectors](https://learn.microsoft.com/en-us/training/modules/identify-foundational-components-microsoft-power-platfor/5-examine-power-platform-connectors) · [Power Platform connectors](https://www.microsoft.com/en-us/power-platform/connectors) · [Add tools to custom agents](https://learn.microsoft.com/microsoft-copilot-studio/add-tools-custom-agent) · [Add tools and resources from an MCP server](https://learn.microsoft.com/microsoft-copilot-studio/mcp-add-components-to-agent)
- [[Custom Connectors]]: [Explore data connectors (custom connectors)](https://learn.microsoft.com/en-us/training/modules/introduction-power-platform-business-central/2-data-connectors) · [Power Platform connectors and certification](https://www.microsoft.com/en-us/power-platform/connectors)
- [[On-premises Data Gateway]]: [On-premises data gateway reference](https://learn.microsoft.com/power-automate/gateway-reference)
- [[Power Platform Data Policies]]: [Data policies (DLP) in Power Platform](https://learn.microsoft.com/power-platform/admin/wp-data-loss-prevention) · [Data policy strategy](https://learn.microsoft.com/en-us/power-platform/guidance/adoption/dlp-strategy) · [Configure data policies for Copilot Studio agents](https://learn.microsoft.com/microsoft-copilot-studio/admin-data-loss-prevention)
- [[Dataverse]]: [Manage Power Platform environments](https://learn.microsoft.com/power-platform/admin/manage-environments) · [Get started with AI in Dynamics 365](https://learn.microsoft.com/en-us/dynamics365/copilot/ai-get-started) · [Explore Microsoft Power Platform (training)](https://learn.microsoft.com/en-ca/training/modules/describe-business-value-microsoft-power-platform-services/2-explore-microsoft-power-platform)
- [[Copilot Managed Runtime]]: [Copilot Managed Runtime](https://learn.microsoft.com/en-us/copilot/managed-runtime/)
- [[Power Apps]]: [Explore Microsoft Power Platform (training)](https://learn.microsoft.com/en-ca/training/modules/describe-business-value-microsoft-power-platform-services/2-explore-microsoft-power-platform) · [Power Platform developer overview](https://learn.microsoft.com/power-platform/developer/get-started)
- [[Power Automate]]: [Explore Microsoft Power Platform (training)](https://learn.microsoft.com/en-ca/training/modules/describe-business-value-microsoft-power-platform-services/2-explore-microsoft-power-platform) · [Power Platform developer overview](https://learn.microsoft.com/power-platform/developer/get-started)
- [[Agents (Studio)]]: [Copilot Studio harnesses overview](https://learn.microsoft.com/en-us/microsoft-copilot-studio/harnesses-overview) · [Add tools to custom agents](https://learn.microsoft.com/microsoft-copilot-studio/add-tools-custom-agent) · [Agents for Microsoft 365 Copilot](https://learn.microsoft.com/microsoft-365/copilot/extensibility/agents-overview)
- [[Harness Types]]: [Copilot Studio harnesses overview](https://learn.microsoft.com/en-us/microsoft-copilot-studio/harnesses-overview) · [Copilot Studio billing and licensing](https://learn.microsoft.com/microsoft-copilot-studio/billing-licensing)
- [[Standard Harness]]: [Copilot Studio harnesses overview](https://learn.microsoft.com/en-us/microsoft-copilot-studio/harnesses-overview)
- [[Microsoft Copilot Harness]]: [Copilot Studio harnesses overview](https://learn.microsoft.com/en-us/microsoft-copilot-studio/harnesses-overview) · [Copilot Studio billing and licensing](https://learn.microsoft.com/microsoft-copilot-studio/billing-licensing)
- [[Customer Conversation Harness]]: [Copilot Studio harnesses overview](https://learn.microsoft.com/en-us/microsoft-copilot-studio/harnesses-overview) · [Copilot Studio billing and licensing](https://learn.microsoft.com/microsoft-copilot-studio/billing-licensing)
- [[Tools]]: [Add tools to custom agents](https://learn.microsoft.com/microsoft-copilot-studio/add-tools-custom-agent) · [Tools available in Copilot Studio](https://learn.microsoft.com/en-us/microsoft-copilot-studio/agents-experience/tools-available) · [Extend your agent with MCP](https://learn.microsoft.com/microsoft-copilot-studio/agent-extend-action-mcp)
- [[Publishing]]: [Key concepts: publish and deploy your agent](https://learn.microsoft.com/en-gb/microsoft-Copilot-studio/publication-fundamentals-publish-channels) · [Publish agents to channels and clients](https://learn.microsoft.com/microsoft-copilot-studio/guidance/channels) · [Copilot Studio publication channels overview](https://learn.microsoft.com/en-za/microsoft-copilot-studio/agents-experience/publication-channels-overview)
- [[Internal Channels]]: [Publish Copilot Studio agents to Microsoft 365 Copilot](https://www.microsoft.com/en/microsoft-copilot/blog/copilot-studio/publish-your-microsoft-copilot-studio-agents-to-microsoft-365-copilot/) · [Publish an agent to SharePoint](https://learn.microsoft.com/en-au/microsoft-copilot-studio/publication-add-bot-to-sharepoint) · [Publish agents to channels and clients](https://learn.microsoft.com/microsoft-copilot-studio/guidance/channels)
- [[External Channels]]: [Copilot Studio publication channels overview](https://learn.microsoft.com/en-za/microsoft-copilot-studio/agents-experience/publication-channels-overview) · [Data policy for agent publishing channels](https://learn.microsoft.com/en-us/microsoft-copilot-studio/dlp-example-6) · [Key concepts: publish and deploy your agent](https://learn.microsoft.com/en-gb/microsoft-Copilot-studio/publication-fundamentals-publish-channels)
- [[M365 Copilot (channel)]]: [Publish Copilot Studio agents to Microsoft 365 Copilot](https://www.microsoft.com/en/microsoft-copilot/blog/copilot-studio/publish-your-microsoft-copilot-studio-agents-to-microsoft-365-copilot/) · [Key concepts: publish and deploy your agent](https://learn.microsoft.com/en-gb/microsoft-Copilot-studio/publication-fundamentals-publish-channels)
- [[SharePoint]]: [Microsoft 365 Copilot service description](https://learn.microsoft.com/en-us/office365/servicedescriptions/office-365-platform-service-description/microsoft-365-copilot) · [Get ready for Copilot with SharePoint Advanced Management](https://learn.microsoft.com/sharepoint/sharepoint-copilot-best-practices) · [Publish an agent to SharePoint](https://learn.microsoft.com/en-au/microsoft-copilot-studio/publication-add-bot-to-sharepoint)
- [[OneDrive]]: [Privacy and protections in Copilot Chat](https://learn.microsoft.com/copilot/privacy-and-protections) · [Data protection and auditing for Microsoft Copilot](https://learn.microsoft.com/copilot/plan/architecture-data-protection-auditing)
- [[Websites]]: [Key concepts: publish and deploy your agent](https://learn.microsoft.com/en-gb/microsoft-Copilot-studio/publication-fundamentals-publish-channels) · [Publish agents to channels and clients](https://learn.microsoft.com/microsoft-copilot-studio/guidance/channels)
- [[Custom Apps]]: [Publish agents to channels and clients](https://learn.microsoft.com/microsoft-copilot-studio/guidance/channels) · [Key concepts: publish and deploy your agent](https://learn.microsoft.com/en-gb/microsoft-Copilot-studio/publication-fundamentals-publish-channels)
- [[Messaging Channels]]: [Copilot Studio publication channels overview](https://learn.microsoft.com/en-za/microsoft-copilot-studio/agents-experience/publication-channels-overview) · [Data policy for agent publishing channels](https://learn.microsoft.com/en-us/microsoft-copilot-studio/dlp-example-6)
- [[Data Sources]]: [Microsoft IQ documentation](https://learn.microsoft.com/microsoft-iq/) · [Copilot connectors overview](https://learn.microsoft.com/microsoftsearch/connectors-overview) · [Work IQ overview](https://learn.microsoft.com/microsoft-365/copilot/extensibility/work-iq/)
- [[Work IQ]]: [Work IQ overview](https://learn.microsoft.com/microsoft-365/copilot/extensibility/work-iq/) · [Microsoft IQ documentation](https://learn.microsoft.com/microsoft-iq/) · [Microsoft IQ](https://www.microsoft.com/ai/microsoft-iq)
- [[Web IQ]]: [Web IQ overview](https://learn.microsoft.com/en-us/web-iq/overview) · [What is Microsoft Web IQ?](https://devblogs.microsoft.com/webiq/what-is-microsoft-web-iq/) · [Microsoft Web IQ](https://www.microsoft.com/en-us/webiq)
- [[Fabric IQ]]: [Fabric IQ overview](https://learn.microsoft.com/en-us/fabric/iq/overview) · [Microsoft IQ documentation](https://learn.microsoft.com/microsoft-iq/)
- [[Foundry IQ]]: [Foundry IQ](https://azure.microsoft.com/en-us/products/foundry/IQ) · [Microsoft IQ documentation](https://learn.microsoft.com/microsoft-iq/)
- [[Microsoft IQ]]: [Microsoft IQ documentation](https://learn.microsoft.com/microsoft-iq/) · [Microsoft IQ](https://www.microsoft.com/ai/microsoft-iq) · [Introducing the new Microsoft IQ](https://azure.microsoft.com/en-us/blog/introducing-the-new-microsoft-iq-putting-your-organizations-intelligence-to-work-in-every-agent/)
- [[Outlook]]: [How Copilot Chat works in Microsoft 365 apps](https://support.microsoft.com/microsoft-365-copilot/how-copilot-chat-works-in-microsoft-365-apps) · [Microsoft 365 Copilot service description](https://learn.microsoft.com/en-us/office365/servicedescriptions/office-365-platform-service-description/microsoft-365-copilot) · [What you can do with Microsoft Copilot](https://support.microsoft.com/en-au/topic/what-you-can-do-with-microsoft-copilot-e727a38d-0e68-4841-92d6-dc2e39a95ea6)
- [[Work IQ Extensibility]]: [Work IQ overview](https://learn.microsoft.com/microsoft-365/copilot/extensibility/work-iq/) · [Introducing the new Microsoft IQ](https://azure.microsoft.com/en-us/blog/introducing-the-new-microsoft-iq-putting-your-organizations-intelligence-to-work-in-every-agent/)
- [[Work IQ API]]: [Work IQ overview](https://learn.microsoft.com/microsoft-365/copilot/extensibility/work-iq/) · [Introducing the new Microsoft IQ](https://azure.microsoft.com/en-us/blog/introducing-the-new-microsoft-iq-putting-your-organizations-intelligence-to-work-in-every-agent/)
- [[Work IQ MCP]]: [Work IQ overview](https://learn.microsoft.com/microsoft-365/copilot/extensibility/work-iq/) · [Introducing the new Microsoft IQ](https://azure.microsoft.com/en-us/blog/introducing-the-new-microsoft-iq-putting-your-organizations-intelligence-to-work-in-every-agent/)
- [[Copilot Connectors]]: [Copilot connectors overview](https://learn.microsoft.com/microsoftsearch/connectors-overview) · [Microsoft-built Copilot connectors gallery](https://learn.microsoft.com/microsoft-365/copilot/connectors/connectors-gallery-microsoft) · [Bring external content into Microsoft 365 Copilot](https://learn.microsoft.com/graph/connecting-external-content-deploy-teams)
- [[Microsoft MCP Servers]]: [Add tools and resources from an MCP server](https://learn.microsoft.com/microsoft-copilot-studio/mcp-add-components-to-agent) · [Get started with AI in Dynamics 365](https://learn.microsoft.com/en-us/dynamics365/copilot/ai-get-started)
- [[Third-party MCP Servers]]: [Connect your agent to an existing MCP server](https://learn.microsoft.com/en-za/microsoft-Copilot-studio/mcp-add-existing-server-to-agent) · [Extend your agent with MCP](https://learn.microsoft.com/microsoft-copilot-studio/agent-extend-action-mcp)
- [[Custom MCP Servers]]: [Extend your agent with MCP](https://learn.microsoft.com/microsoft-copilot-studio/agent-extend-action-mcp) · [Connect your agent to an existing MCP server](https://learn.microsoft.com/en-za/microsoft-Copilot-studio/mcp-add-existing-server-to-agent)
- [[External Solutions]]: [Work IQ overview](https://learn.microsoft.com/microsoft-365/copilot/extensibility/work-iq/) · [Extend your agent with MCP](https://learn.microsoft.com/microsoft-copilot-studio/agent-extend-action-mcp)
- [[MCP Servers]]: [Extend your agent with MCP](https://learn.microsoft.com/microsoft-copilot-studio/agent-extend-action-mcp) · [Add tools and resources from an MCP server](https://learn.microsoft.com/microsoft-copilot-studio/mcp-add-components-to-agent) · [Connect your agent to an existing MCP server](https://learn.microsoft.com/en-za/microsoft-Copilot-studio/mcp-add-existing-server-to-agent)
- [[APIs]]: [Publish agents to channels and clients](https://learn.microsoft.com/microsoft-copilot-studio/guidance/channels) · [Work IQ overview](https://learn.microsoft.com/microsoft-365/copilot/extensibility/work-iq/)
- [[Agents]]: [Agents for Microsoft 365 Copilot](https://learn.microsoft.com/microsoft-365/copilot/extensibility/agents-overview) · [Agents built by Microsoft](https://support.microsoft.com/en-us/microsoft-365-copilot/agents-built-by-microsoft) · [Agent 365 overview](https://learn.microsoft.com/en-us/microsoft-agent-365/overview)
- [[Agent Builder]]: [Agent Builder in Microsoft 365 Copilot](https://learn.microsoft.com/en-us/microsoft-365/copilot/extensibility/agent-builder) · [Agent Builder, skills and plugins](https://learn.microsoft.com/plugins/agent-builder) · [Declarative agents for Microsoft 365 Copilot](https://learn.microsoft.com/microsoft-365/copilot/extensibility/overview-declarative-agent)
- [[Model Choice]]: [Choosing the right AI model in Microsoft 365](https://techcommunity.microsoft.com/blog/microsoft365insiderblog/choosing-the-right-ai-model-in-microsoft-365-flexibility-control-and-confidence/4530762) · [Expanding model choice in Microsoft 365 Copilot](https://microsoft.com/en-us/microsoft-365/blog/2025/09/24/expanding-model-choice-in-microsoft-365-copilot/) · [Anthropic models in Microsoft Online Services](https://learn.microsoft.com/en-us/microsoft-365/copilot/connect-to-ai-subprocessor)
- [[Model Hosting Levels]]: [Understanding AI functionality and models in Microsoft Online Services](https://learn.microsoft.com/en-us/microsoft-365/copilot/ai-models-overview) · [Choose a model for Copilot Cowork](https://learn.microsoft.com/en-us/copilot/cowork/cowork-models) · [Compare Azure-hosted and Anthropic-hosted Claude models in Foundry](https://learn.microsoft.com/en-us/azure/foundry/foundry-models/concepts/claude-models-hosting-comparison)
- [[Auto]]: [Choosing the right AI model in Microsoft 365](https://techcommunity.microsoft.com/blog/microsoft365insiderblog/choosing-the-right-ai-model-in-microsoft-365-flexibility-control-and-confidence/4530762)
- [[Anthropic Models]]: [Anthropic models in Microsoft Online Services](https://learn.microsoft.com/en-us/microsoft-365/copilot/connect-to-ai-subprocessor) · [Anthropic joins the Copilot Studio model line-up](https://www.microsoft.com/microsoft-copilot/blog/copilot-studio/anthropic-joins-the-multi-model-lineup-in-microsoft-copilot-studio) · [Foundry model catalogue](https://azure.microsoft.com/en-us/products/ai-model-catalog) · [Data, privacy and security for Claude models in Microsoft Foundry](https://learn.microsoft.com/en-us/azure/foundry/responsible-ai/claude-models/data-privacy) · [Compare Azure-hosted and Anthropic-hosted Claude models](https://learn.microsoft.com/en-us/azure/foundry/foundry-models/concepts/claude-models-hosting-comparison) · [Allow external models in Copilot Studio](https://learn.microsoft.com/en-za/power-platform/admin/allow-llm-generative-responses)
- [[OpenAI Models]]: [Foundry model catalogue](https://azure.microsoft.com/en-us/products/ai-model-catalog) · [Microsoft Foundry Models overview](https://learn.microsoft.com/azure/ai-foundry/concepts/foundry-models-overview) · [Choosing the right AI model in Microsoft 365](https://techcommunity.microsoft.com/blog/microsoft365insiderblog/choosing-the-right-ai-model-in-microsoft-365-flexibility-control-and-confidence/4530762) · [Understanding AI functionality and models in Microsoft Online Services](https://learn.microsoft.com/en-us/microsoft-365/copilot/ai-models-overview)
- [[xAI Models]]: [Mistral Large 4 and more Grok availability in Copilot](https://techcommunity.microsoft.com/blog/microsoft-copilot-blog/available-today-mistral-large-4-and-more-grok-availability-in/4582112) · [Expanding model choice in Copilot with Grok](https://techcommunity.microsoft.com/blog/microsoft-copilot-blog/expanding-model-choice-in-copilot-with-grok/4555749) · [Foundry model catalogue](https://azure.microsoft.com/en-us/products/ai-model-catalog)
- [[Foundry Model Catalogue]]: [Foundry model catalogue](https://azure.microsoft.com/en-us/products/ai-model-catalog) · [Microsoft Foundry Models overview](https://learn.microsoft.com/azure/ai-foundry/concepts/foundry-models-overview) · [Microsoft Foundry documentation](https://learn.microsoft.com/azure/ai-studio)
- [[Microsoft MAI Models]]: [New MAI models in Microsoft Foundry across text, image, voice and speech](https://azurefeeds.com/2026/06/03/new-mai-models-in-microsoft-foundry-across-text-image-voice-and-speech/) · [Announcing new MAI models, available in Foundry](https://microsoft.ai/news/today-were-announcing-3-new-world-class-mai-models-available-in-foundry/) · [Foundry model catalogue](https://azure.microsoft.com/en-us/products/ai-model-catalog) · [Microsoft Foundry Models overview](https://learn.microsoft.com/azure/ai-foundry/concepts/foundry-models-overview)
- [[Meta Models]]: [Foundry model catalogue](https://azure.microsoft.com/en-us/products/ai-model-catalog) · [Microsoft Foundry Models overview](https://learn.microsoft.com/azure/ai-foundry/concepts/foundry-models-overview)
- [[Hugging Face Models]]: [Microsoft Foundry Models overview](https://learn.microsoft.com/azure/ai-foundry/concepts/foundry-models-overview) · [Foundry model catalogue](https://azure.microsoft.com/en-us/products/ai-model-catalog)
- [[Mistral AI Models]]: [Mistral Large 4 and more Grok availability in Copilot](https://techcommunity.microsoft.com/blog/microsoft-copilot-blog/available-today-mistral-large-4-and-more-grok-availability-in/4582112) · [Use the Mistral AI Large model in Copilot Cowork](https://learn.microsoft.com/copilot/implement/mistral-ai-large) · [Connect to Mistral AI models](https://learn.microsoft.com/en-us/microsoft-365/copilot/connect-mistral-ai-models)
- [[Cohere Models]]: [Foundry model catalogue](https://azure.microsoft.com/en-us/products/ai-model-catalog) · [Microsoft Foundry Models overview](https://learn.microsoft.com/azure/ai-foundry/concepts/foundry-models-overview)
- [[NVIDIA Models]]: [Foundry model catalogue](https://azure.microsoft.com/en-us/products/ai-model-catalog) · [Microsoft Foundry Models overview](https://learn.microsoft.com/azure/ai-foundry/concepts/foundry-models-overview)
- [[Stability AI Models]]: [Foundry model catalogue](https://azure.microsoft.com/en-us/products/ai-model-catalog) · [Microsoft Foundry Models overview](https://learn.microsoft.com/azure/ai-foundry/concepts/foundry-models-overview)
- [[Black Forest Labs Models]]: [Foundry model catalogue](https://azure.microsoft.com/en-us/products/ai-model-catalog) · [Microsoft Foundry Models overview](https://learn.microsoft.com/azure/ai-foundry/concepts/foundry-models-overview)
- [[Guardrails]]: [Foundry guardrails overview](https://learn.microsoft.com/azure/ai-foundry/guardrails/guardrails-overview) · [Microsoft Foundry documentation](https://learn.microsoft.com/azure/ai-studio)
- [[Sovereignty]]: [Microsoft Sovereign Cloud](https://learn.microsoft.com/en-us/azure/azure-sovereign-clouds/microsoft-sovereign-cloud) · [Foundry region support](https://learn.microsoft.com/azure/foundry/reference/region-support) · [Foundry deployment types and data residency](https://learn.microsoft.com/azure/ai-services/openai/how-to/deployment-types)
- [[Enterprise Data Protection]]: [Enterprise data protection in Microsoft 365 Copilot and Copilot Chat](https://learn.microsoft.com/en-us/copilot/microsoft-365/enterprise-data-protection) · [Privacy and protections in Copilot Chat](https://learn.microsoft.com/copilot/privacy-and-protections) · [Data protection and auditing for Microsoft Copilot](https://learn.microsoft.com/copilot/plan/architecture-data-protection-auditing)
- [[Copilot Control System]]: [Copilot Control System: management controls](https://learn.microsoft.com/en-us/microsoft-365/copilot/copilot-control-system/management-controls) · [Copilot Control System: measurement and reporting](https://learn.microsoft.com/en-us/copilot/microsoft-365/copilot-control-system/measurement-reporting) · [Microsoft 365 Copilot reports for admins](https://learn.microsoft.com/en-us/microsoft-365/copilot/microsoft-365-copilot-reports-for-admins)
- [[Copilot Credits]]: [Copilot Credits Guide](https://www.microsoft.com/licensing/guidance/CopilotCreditsGuide) · [Usage-based billing with Copilot Credits](https://learn.microsoft.com/en-us/microsoft-365/copilot/usage-based-billing-overview-copilot-credits) · [Copilot Studio billing and licensing](https://learn.microsoft.com/microsoft-copilot-studio/billing-licensing)
- [[Credits: Models]]: [Copilot Credits Guide](https://www.microsoft.com/licensing/guidance/CopilotCreditsGuide)
- [[Credits: Context]]: [Copilot Credits Guide](https://www.microsoft.com/licensing/guidance/CopilotCreditsGuide)
- [[Credits: Runtime]]: [Copilot Credits Guide](https://www.microsoft.com/licensing/guidance/CopilotCreditsGuide)
- [[Credits: Tools]]: [Copilot Credits Guide](https://www.microsoft.com/licensing/guidance/CopilotCreditsGuide)
- [[Foundry Agent Service]]: [What is Microsoft Foundry Agent Service?](https://learn.microsoft.com/en-us/azure/foundry/agents/overview) · [Microsoft Foundry capability reference](https://learn.microsoft.com/en-us/azure/foundry/concepts/capability-reference)
- [[Model Router]]: [Model router concepts](https://learn.microsoft.com/azure/foundry/openai/concepts/model-router) · [Use model router for Microsoft Foundry](https://learn.microsoft.com/azure/foundry/openai/how-to/model-router) · [How model router works in Microsoft Foundry](https://learn.microsoft.com/en-us/azure/foundry/openai/concepts/model-router-how-it-works)
- [[Observability and Evaluations]]: [Microsoft Foundry product and capability map](https://learn.microsoft.com/en-us/azure/foundry/concepts/capabilities) · [What is Microsoft Foundry Agent Service?](https://learn.microsoft.com/en-us/azure/foundry/agents/overview)
- [[Foundry Control Plane]]: [What is Microsoft Foundry Control Plane?](https://learn.microsoft.com/azure/foundry/control-plane/overview) · [Manage agents in Foundry Control Plane](https://learn.microsoft.com/en-us/azure/foundry/control-plane/how-to-manage-agents) · [Monitor across your fleet](https://learn.microsoft.com/azure/foundry/control-plane/monitoring-across-fleet)
- [[Foundry Tools]]: [Agent tools overview for Foundry Agent Service](https://learn.microsoft.com/azure/ai-foundry/agents/concepts/tool-catalog) · [What is Toolbox in Foundry?](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/toolbox-overview) · [Microsoft catalog for MCP servers](https://learn.microsoft.com/en-us/mcp-servers/)
- [[AI FinOps]]: [Cost and FinOps in Microsoft Foundry](https://learn.microsoft.com/en-us/azure/foundry/concepts/manage-costs) · [FinOps in Microsoft Foundry: see your token spend, hit your quality bar for less, and set limits](https://techcommunity.microsoft.com/blog/azure-ai-foundry-blog/finops-in-microsoft-foundry-see-your-token-spend-hit-your-quality-bar-for-less-a/4570010) · [What's new in FinOps toolkit 15](https://techcommunity.microsoft.com/blog/finopsblog/whats-new-in-finops-toolkit-15-%E2%80%93-october-2026/4571153)
- [[Agent 365 Cost Management]]: [Microsoft Agent 365 service description](https://learn.microsoft.com/en-us/office365/servicedescriptions/microsoft-agent-365/microsoft-agent-365) · [Overview of Microsoft Agent 365](https://learn.microsoft.com/en-us/microsoft-agent-365/overview)
- [[Agent 365 Business Analytics]]: [How to use the Agent 365 Business Analytics Agents page (Frontier)](https://learn.microsoft.com/en-us/a365-business-analytics/services/agents) · [What's new in Microsoft Agent 365: Ignite 2026](https://techcommunity.microsoft.com/blog/agent-365-blog/whats-new-in-microsoft-agent-365-ignite-2026/4571753)
- [[Agent 365]]: [Overview of Microsoft Agent 365](https://learn.microsoft.com/en-us/microsoft-agent-365/overview) · [Microsoft Agent 365 service description](https://learn.microsoft.com/en-us/office365/servicedescriptions/microsoft-agent-365/microsoft-agent-365) · [Microsoft 365 E7 and Agent 365 are now generally available](https://techcommunity.microsoft.com/blog/microsoft_365blog/microsoft-365-e7-and-agent-365-are-now-generally-available/4516295) · [Agent 365 licensing FAQ](https://www.microsoft.com/licensing/faqs/122)
- [[Agent Registry]]: [Overview of Microsoft Agent 365](https://learn.microsoft.com/en-us/microsoft-agent-365/overview) · [Microsoft Agent 365 service description](https://learn.microsoft.com/en-us/office365/servicedescriptions/microsoft-agent-365/microsoft-agent-365)
- [[Agent Map]]: [Microsoft Agent 365 service description](https://learn.microsoft.com/en-us/office365/servicedescriptions/microsoft-agent-365/microsoft-agent-365) · [Microsoft Agent 365 resources](https://microsoft.github.io/agent-resources/agent365/)
- [[Tools Registry]]: [Microsoft Agent 365 service description](https://learn.microsoft.com/en-us/office365/servicedescriptions/microsoft-agent-365/microsoft-agent-365) · [Agent 365 lifecycles, interfaces and APIs (FastTrack)](https://microsoft.github.io/FastTrack/copilot-agent-strategy/agent-365-lifecycle-atlas/)
- [[Entra Agent ID]]: [Microsoft Agent 365 service description](https://learn.microsoft.com/en-us/office365/servicedescriptions/microsoft-agent-365/microsoft-agent-365) · [Microsoft Agent 365 resources](https://microsoft.github.io/agent-resources/agent365/)
- [[Agent Governance]]: [Overview of Microsoft Agent 365](https://learn.microsoft.com/en-us/microsoft-agent-365/overview) · [Microsoft Agent 365 service description](https://learn.microsoft.com/en-us/office365/servicedescriptions/microsoft-agent-365/microsoft-agent-365)
- [[Agent 365 SDK]]: [Microsoft Agent 365 SDK overview](https://learn.microsoft.com/en-us/microsoft-agent-365/developer/agent-365-sdk) · [Agent 365 lifecycles, interfaces and APIs (FastTrack)](https://microsoft.github.io/FastTrack/copilot-agent-strategy/agent-365-lifecycle-atlas/)
- [[Microsoft Agents]]: [Agents built by Microsoft](https://support.microsoft.com/en-us/microsoft-365-copilot/agents-built-by-microsoft) · [Get started with Researcher](https://support.microsoft.com/microsoft-365-copilot/get-started-with-researcher-in-microsoft-365-copilot) · [Researcher agent FAQ](https://learn.microsoft.com/copilot/microsoft-365/faq-researcher)
- [[Third-party Agents]]: [Agent 365 overview](https://learn.microsoft.com/en-us/microsoft-agent-365/overview) · [Secure AI agents at scale with Agent 365](https://learn.microsoft.com/security/security-for-ai/agent-365-security)
- [[Purview]]: [Purview protections for generative AI apps](https://learn.microsoft.com/purview/ai-microsoft-purview) · [Purview for Microsoft 365 Copilot](https://learn.microsoft.com/en-us/purview/ai-m365-copilot) · [Information protection considerations for Copilot](https://learn.microsoft.com/en-us/purview/ai-m365-copilot-considerations)
- [[DLP]]: [Purview DLP for Microsoft 365 Copilot](https://learn.microsoft.com/purview/dlp-microsoft365-copilot-location-learn-about) · [Purview for Microsoft 365 Copilot](https://learn.microsoft.com/en-us/purview/ai-m365-copilot)
- [[Sensitivity Labels]]: [Information protection considerations for Copilot](https://learn.microsoft.com/en-us/purview/ai-m365-copilot-considerations) · [Purview for Microsoft 365 Copilot](https://learn.microsoft.com/en-us/purview/ai-m365-copilot)
- [[SharePoint Advanced Management]]: [SharePoint Advanced Management overview](https://learn.microsoft.com/en-us/sharepoint/advanced-management) · [Get ready for Copilot with SharePoint Advanced Management](https://learn.microsoft.com/sharepoint/sharepoint-copilot-best-practices) · [Prevent oversharing in Microsoft 365 Copilot: blueprint](https://learn.microsoft.com/en-us/copilot/microsoft-365/microsoft-365-copilot-blueprint-oversharing)
- [[Usage Analysis]]: [Microsoft 365 Copilot reports for admins](https://learn.microsoft.com/en-us/microsoft-365/copilot/microsoft-365-copilot-reports-for-admins) · [Microsoft 365 Copilot usage report](https://learn.microsoft.com/en-us/microsoft-365/admin/activity-reports/microsoft-365-copilot-usage) · [Copilot Control System: measurement and reporting](https://learn.microsoft.com/en-us/copilot/microsoft-365/copilot-control-system/measurement-reporting)
- [[Viva Insights]]: [Copilot Analytics introduction](https://learn.microsoft.com/viva/insights/copilot-analytics-introduction) · [Connect to the Microsoft Copilot Dashboard](https://learn.microsoft.com/en-us/viva/insights/org-team-insights/copilot-dashboard)
- [[Dynamics 365]]: [Dynamics 365 documentation](https://learn.microsoft.com/dynamics365) · [Get started with AI in Dynamics 365](https://learn.microsoft.com/en-us/dynamics365/copilot/ai-get-started) · [Copilots and generative AI in Dynamics 365](https://learn.microsoft.com/en-us/dynamics365/copilot/)
- [[Copilot for Sales]]: [Use the Sales agent in Microsoft 365 Copilot](https://learn.microsoft.com/en-ie/microsoft-sales-copilot/use-sales-chat) · [Sales, service and finance in Microsoft 365 Copilot](https://www.microsoft.com/en-us/microsoft-365/blog/?p=279009) · [Copilots and generative AI in Dynamics 365](https://learn.microsoft.com/en-us/dynamics365/copilot/)
- [[Copilot for Service]]: [Sales, service and finance in Microsoft 365 Copilot](https://www.microsoft.com/en-us/microsoft-365/blog/?p=279009) · [Copilot for Dynamics 365 overview](https://learn.microsoft.com/en-us/copilot/roadmap/copilot-for-dynamics365) · [Copilots and generative AI in Dynamics 365](https://learn.microsoft.com/en-us/dynamics365/copilot/)
- [[Copilot for Finance]]: [Finance solution in Microsoft 365 Copilot](https://microsoft.com/en-us/dynamics-365/blog/it-professional/2025/10/20/empowering-finance-with-an-ai-assistant-in-microsoft-365-copilot) · [Get started with finance agents (training)](https://learn.microsoft.com/en-us/training/modules/get-started-copilot-for-finance) · [Sales, service and finance in Microsoft 365 Copilot](https://www.microsoft.com/en-us/microsoft-365/blog/?p=279009)
- [[Copilot for Legal]]: [Introducing Microsoft Copilot for Legal](https://techcommunity.microsoft.com/blog/microsoft-copilot-blog/introducing-microsoft-copilot-for-legal/4564246) · [Get started with the Legal agent in Word](https://support.microsoft.com/en-us/word/get-started-with-the-legal-agent-frontier)
- [[Entra]]: [What is Microsoft Entra Agent ID?](https://learn.microsoft.com/en-us/entra/agent-id/what-is-microsoft-entra-agent-id) · [Microsoft Entra security for AI overview](https://learn.microsoft.com/en-us/entra/agent-id/security-for-ai-overview) · [Entra Agent ID capabilities for Agent 365](https://learn.microsoft.com/microsoft-agent-365/admin/capabilities-entra)
- [[Intune]]: [MXC and Intune policy (Windows blog)](https://blogs.windows.com/windows/2026/10/07/microsoft-execution-containers-policy-driven-containment-for-ai-agents/) · [Agent 365 now generally available](https://microsoft.com/en-us/security/blog/2026/05/01/microsoft-agent-365-now-generally-available-expands-capabilities-and-integrations) · [How Microsoft Defender supports Agent 365](https://learn.microsoft.com/microsoft-agent-365/guidance/defender-agent-365)
- [[Hybrid Intelligence]]: [Microsoft Execution Containers: policy-driven containment](https://blogs.windows.com/windowsdeveloper/2026/10/07/microsoft-execution-containers-policy-driven-containment-for-ai-agents/) · [AI development on Windows: llama.cpp to Windows ML](https://devblogs.microsoft.com/foundry-on-windows/build-on-winml-oct-7-26/) · [Microsoft Foundry on Windows overview](https://learn.microsoft.com/en-us/windows/ai/overview)
- [[Copilot+ PC]]: [Copilot+ PCs](https://www.microsoft.com/en-ie/windows/copilot-plus-pcs) · [Copilot+ PC minimum system requirements](https://support.microsoft.com/en-us/topic/windows-next-generation-ai-device-hardware-requirements-35782169-6eab-4d63-a5c5-c498c3037364) · [Windows 11 specifications](https://www.microsoft.com/en-IE/windows/windows-11-specifications)
- [[Windows 11]]: [Windows 11 specifications](https://www.microsoft.com/en-IE/windows/windows-11-specifications) · [Microsoft Execution Containers: policy-driven containment](https://blogs.windows.com/windowsdeveloper/2026/10/07/microsoft-execution-containers-policy-driven-containment-for-ai-agents/)
- [[MXC]]: [Microsoft Execution Containers: policy-driven containment](https://blogs.windows.com/windowsdeveloper/2026/10/07/microsoft-execution-containers-policy-driven-containment-for-ai-agents/) · [Microsoft Execution Containers on GitHub](https://github.com/microsoft/mxc) · [Windows platform security for AI agents](https://blogs.windows.com/windowsdeveloper/?p=57808)
- [[Local Agents]]: [Microsoft Execution Containers: policy-driven containment](https://blogs.windows.com/windowsdeveloper/2026/10/07/microsoft-execution-containers-policy-driven-containment-for-ai-agents/) · [AI agent runtime protection with Defender for Endpoint](https://learn.microsoft.com/en-us/defender-endpoint/ai-agent-runtime-protection-overview)
- [[Local Apps]]: [Microsoft Execution Containers on GitHub](https://github.com/microsoft/mxc) · [Microsoft Foundry on Windows overview](https://learn.microsoft.com/en-us/windows/ai/overview)
- [[Local Models]]: [Local LLMs on Windows](https://learn.microsoft.com/windows/ai/apis/local-llms) · [Get started with Foundry Local](https://learn.microsoft.com/en-us/windows/ai/foundry-local/get-started) · [AI development on Windows: llama.cpp to Windows ML](https://devblogs.microsoft.com/foundry-on-windows/build-on-winml-oct-7-26/)
- [[GitHub HydraFusion]]: [Project HydraFusion](https://github.blog/ai-and-ml/github-copilot/project-hydrafusion-frontier-quality-via-multi-model-orchestration/) · [HydraFusion in VS Code and the GitHub Copilot app](https://github.blog/changelog/2025-07-10-hydrafusion-in-vs-code-and-the-github-copilot-app/)
- [[Defender]]: [How Microsoft Defender supports Agent 365](https://learn.microsoft.com/microsoft-agent-365/guidance/defender-agent-365) · [Detect and protect AI agents with Defender](https://learn.microsoft.com/en-us/defender-xdr/security-for-ai/ai-agent-detection-protection) · [AI agent runtime protection with Defender for Endpoint](https://learn.microsoft.com/en-us/defender-endpoint/ai-agent-runtime-protection-overview)

No official page found yet: [[User]], [[Workflows]], [[Workspaces]], [[Today]].

---

## Logo map

One line per node that has a logo: file (in the logos folder), size, and source. Large logos mark the architecture pieces. All logos are Microsoft trademarks, so keep the "not affiliated with Microsoft" line on anything that uses them.

| Node | Logo file | Size | Source |
|---|---|---|---|
| [[Copilot App]] | logos/copilot-icon.png | Large | Official: Microsoft Agent Resources |
| [[Cowork]] | logos/cowork-icon.png | Large | Supplied by Alex |
| [[Agent 365]] | logos/agent365-icon.png | Large | Official: Microsoft Agent Resources |
| [[Copilot Studio]] | logos/copilot-studio-icon.png | Large | Supplied by Alex (matches official design) |
| [[Windows 11]] | logos/svg/windows-11.svg | Large | Community: theSVG |
| [[Foundry Model Catalogue]] | logos/foundry-icon.png | Medium | Official: Microsoft Agent Resources (SVG alternative: svg/foundry-models.svg) |
| [[Copilot Chat]] | logos/copilot-icon.png | Small | Official: Microsoft Agent Resources |
| [[Copilot Control System]] | logos/copilot-icon.png | Small | Official: Microsoft Agent Resources (stand-in: no logo of its own) |
| [[Copilot Managed Runtime]] | logos/copilot-icon.png | Small | Official: Microsoft Agent Resources (stand-in: no logo of its own) |
| [[Word]] | logos/svg/word.svg | Small | Community: theSVG |
| [[Excel]] | logos/svg/excel.svg | Small | Community: theSVG |
| [[PowerPoint]] | logos/svg/powerpoint.svg | Small | Community: theSVG |
| [[Outlook]] | logos/svg/outlook.svg | Small | Community: theSVG |
| [[Teams]] | logos/svg/teams.svg | Small | Community: theSVG |
| [[OneNote]] | logos/svg/onenote.svg | Small | Community: theSVG |
| [[SharePoint]] | logos/svg/sharepoint.svg | Small | Community: theSVG |
| [[OneDrive]] | logos/svg/onedrive.svg | Small | Community: theSVG |
| [[Power Platform]] | logos/svg/power-platform.svg | Small | Community: theSVG |
| [[Dynamics 365]] | logos/svg/dynamics-365.svg | Small | Community: theSVG (proprietary, no redistribution licence) |
| [[Purview]] | logos/svg/purview.svg | Small | Community: theSVG (proprietary, no redistribution licence) |
| [[Defender]] | logos/svg/defender.svg | Small | Community: theSVG |
| [[Intune]] | logos/svg/intune.svg | Small | Community: theSVG (stand-in: Azure-style icon, not the product logo) |
| [[Viva Insights]] | logos/svg/viva-insights.svg | Small | Community: theSVG (proprietary, no redistribution licence) |
| [[Fabric IQ]] | logos/svg/fabric-iq.svg | Small | Community: theSVG (proprietary, no redistribution licence) |
| [[Foundry IQ]] | logos/svg/foundry-iq.svg | Small | Community: theSVG |
| [[Local Models]] | logos/svg/foundry-local.svg | Small | Community: theSVG |
| [[GitHub HydraFusion]] | logos/svg/github-copilot.svg | Small | Community: theSVG |

Still missing: [[Whiteboard]], [[Power Apps]], [[Power Automate]], [[Dataverse]], [[Entra]]. Nodes not listed have no logo and stay text-only.

Also held for later: logos/svg/azure.svg (for the Azure consumption tag), logos/svg/fabric.svg and logos/agent-framework-icon.png.

---

## Logos to collect

Official source found: Microsoft's Agent Resources site (microsoft.github.io/agent-resources), run by Microsoft's Copilot Acceleration Team. Its repository (github.com/microsoft/agent-resources) is MIT-licensed code, but the logos are Microsoft trademarks, so the MIT licence does not grant rights to the marks themselves. Files are kept in the logos folder.

SVG logos for most of the remaining products come from theSVG (thesvg.org, github.com/glincker/thesvg), community library. theSVG lists most of these as MIT, but they are Microsoft trademarks whatever the library's licence field says. Keep the disclaimer line, and swap in official Microsoft files where you have them.

Alex to collect the rest. Record each logo's source (official Microsoft or community) when it is added. Keep the "not affiliated with Microsoft" line on anything that uses them.

### Must have
- [x] Microsoft Copilot: [[Copilot App]], [[Copilot Chat]] — logos/copilot-icon.png (798 × 798 PNG, official, Agent Resources)
- [x] Copilot Cowork: [[Cowork]] — logos/cowork-icon.png (264 × 272 PNG, supplied by Alex. An SVG would print better at A1)
- [x] Microsoft Agent 365: [[Agent 365]] — logos/agent365-icon.png (1000 × 630 PNG, official, Agent Resources)
- [x] Copilot Studio: [[Copilot Studio]] — logos/copilot-studio-icon.png (242 × 254 PNG, supplied by Alex; same design as the official Agent Resources icon. An SVG would still print better at A1)
- [x] Microsoft Foundry: [[Foundry Model Catalogue]] — logos/foundry-icon.png (500 × 500 PNG, official, Agent Resources)
- [x] Microsoft Agent Framework (not a node yet; for agent development) — logos/agent-framework-icon.png (314 × 328 PNG, official, Agent Resources)

### Microsoft 365 apps
- [x] Word: [[Word]] — logos/svg/word.svg
- [x] Excel: [[Excel]] — logos/svg/excel.svg
- [x] PowerPoint: [[PowerPoint]] — logos/svg/powerpoint.svg
- [x] Outlook: [[Outlook]] — logos/svg/outlook.svg
- [x] Teams: [[Teams]] — logos/svg/teams.svg
- [x] OneNote: [[OneNote]] — logos/svg/onenote.svg
- [x] SharePoint: [[SharePoint]] — logos/svg/sharepoint.svg
- [x] OneDrive: [[OneDrive]] — logos/svg/onedrive.svg
- [ ] Whiteboard: [[Whiteboard]] (not on theSVG)

### Power Platform and business apps
- [x] Power Platform: [[Power Platform]] — logos/svg/power-platform.svg
- [ ] Power Apps: [[Power Apps]] (not on theSVG)
- [ ] Power Automate: [[Power Automate]] (not on theSVG)
- [ ] Dataverse: [[Dataverse]] (not on theSVG)
- [x] Dynamics 365: [[Dynamics 365]] — logos/svg/dynamics-365.svg (listed by theSVG as a Microsoft proprietary icon with no redistribution licence)

### Security and management
- [x] Microsoft Purview: [[Purview]] — logos/svg/purview.svg (listed by theSVG as a Microsoft proprietary icon with no redistribution licence)
- [ ] Microsoft Entra: [[Entra]] (theSVG only has Entra sub-service icons, not the main logo)
- [x] Microsoft Defender: [[Defender]] — logos/svg/defender.svg
- [x] Microsoft Intune: [[Intune]] — logos/svg/intune.svg (an Azure architecture-style icon, not the current Intune product logo; replace if you find the product logo)
- [x] Viva Insights: [[Viva Insights]] — logos/svg/viva-insights.svg (listed by theSVG as a Microsoft proprietary icon with no redistribution licence)

### Data, platforms and devices
- [x] Microsoft Fabric: [[Fabric IQ]] — logos/svg/fabric.svg, plus svg/fabric-iq.svg for [[Fabric IQ]]
- [x] Azure: Azure consumption tag — logos/svg/azure.svg
- [x] Windows 11: [[Windows 11]] — logos/svg/windows-11.svg
- [x] GitHub Copilot: [[GitHub HydraFusion]] — logos/svg/github-copilot.svg (black version for light backgrounds)

### Logo sizes (for the architecture diagram)

The biggest products are the architecture pieces, so their logos are largest. Everything else uses small logos.

- **Large (hero):** [[Copilot App]] (Microsoft Copilot), [[Cowork]], [[Agent 365]], [[Copilot Studio]], and [[Windows 11]] for the hybrid intelligence corner.
- **Medium:** [[Foundry Model Catalogue]] (Microsoft Foundry), which anchors the models band.
- **Small:** everything else, including the Microsoft 365 apps, Power Platform, Dynamics 365, the security products, Fabric, Azure, GitHub Copilot, the IQ family, and the Copilot logo where it stands in for [[Copilot Control System]] and [[Copilot Managed Runtime]].

### Bonus SVGs from theSVG
- [x] Foundry IQ: [[Foundry IQ]] — logos/svg/foundry-iq.svg
- [x] Foundry Models: [[Foundry Model Catalogue]] — logos/svg/foundry-models.svg (SVG alternative to the Foundry PNG)
- [x] Foundry Local: [[Local Models]] — logos/svg/foundry-local.svg
- [~] Microsoft Copilot SVG — logos/svg/copilot.svg (older Copilot design; use the official PNG from Agent Resources instead)

### Check whether a logo exists
- [ ] Microsoft IQ family (Work IQ, Web IQ, Fabric IQ, Foundry IQ): [[Microsoft IQ]]
- [x] Copilot Control System: [[Copilot Control System]] — no logo of its own; use logos/copilot-icon.png (decided by Alex)
- [x] Copilot Managed Runtime: [[Copilot Managed Runtime]] — no logo of its own; use logos/copilot-icon.png (decided by Alex)
- [ ] Copilot app features (Home, Code, Autopilot, Workspaces): likely in-app icons only

---

## Changelog

### 29 December 2026 — model providers made consistent
- xAI Grok renamed xAI Models, like the other providers.
- xAI confirmed as a Microsoft subprocessor (listed as SpaceXAI); watch flag removed and added to the hosting levels table.
- xAI and Mistral no longer carry their own Copilot credits tag, in line with the rule that premium models aren't tagged individually; every Copilot model provider now carries the same two tags.

### 28 December 2026 — MAI models
- Microsoft Models renamed Microsoft MAI Models and described by modality (no model names); marked hosted by Microsoft; watch flag for Copilot model choice.

### 28 December 2026 — model hosting levels
- Fact-checked model hosting: Microsoft uses three levels (hosted by Microsoft, subprocessor, independent processor), and Foundry has its own split. Added a Model Hosting Levels node and table; provider nodes now say their level.
- Anthropic: subprocessor in Copilot, independent processor in Foundry (Azure- or Anthropic-hosted).
- Removed a named Mistral model from the Mistral node.
- xAI Grok's level flagged to confirm.

### 28 December 2026 — Agent 365 expanded
- Licensing corrected: Agent 365 has core capabilities included with Microsoft cloud subscriptions and premium ones on the Agent 365 licence (US$15 standalone or in E7). New tag #licence/included-core.
- Added Agent Registry, Agent Map, Tools Registry, Entra Agent ID, Agent Governance and Agent 365 SDK; links to Defender and Intune.
- Cost Management and Business Analytics expanded from the service description.

### 28 December 2026 — integration types
- Added an integration lens: 17 nodes tagged connector, MCP, API, agent to agent, extension or outbound, with an Integration view in the map. Publishing channels not tagged; no Federated Connectors node (Alex).

### 28 December 2026 — Power Platform third-party connections
- Power Platform Connectors expanded (1,000+ connectors, standard and premium licensing, shared across products).
- Added Custom Connectors, On-premises Data Gateway and Power Platform Data Policies.

### 28 December 2026 — skills
- Skills widened from Cowork-only to a shared node across products; added links from Copilot Chat, Agents (Studio) and Foundry Agent Service.

### 28 December 2026 — credits slide
- Alex's Microsoft billing slide found: its drivers are model used, context volume, orchestration and tools & actions. Orchestration maps to the Guide's runtime, so the node names stay. Added pay-as-you-go versus prepaid (annual, lowest per-credit cost). Slide action closed.

### 28 December 2026 — Foundry trimmed
- Added Foundry Agent Service, Model Router, Observability and Evaluations, Foundry Control Plane, Foundry Tools and AI FinOps.
- Added Agent 365 Cost Management and Agent 365 Business Analytics (Frontier).
- Removed DeepSeek and Reasoning Models (Alex: not important enough to call out).
- Removed a named on-device model from Local Models.

### 28 December 2026 — fact checks
- Copilot Chat basic: confirmed the Outlook exception; added the 15 April 2026 removal of in-app Copilot for tenants over 2,000 people.
- Workspaces: no longer Frontier only (worldwide rollout from December 2026).
- MXC: Intune policy is "coming soon", not in preview.
- DeepSeek: considered for Cowork, not confirmed.
- Enterprise Data Protection: Microsoft's definition added alongside ours, for a decision.
- Whiteboard confirmed; Teams, Microsoft agents, Studio channels, Studio tool types, Copilot Control System pillars, Purview and usage reports filled in.
- Dropped the model availability reference page (we don't name models).
- Enterprise Data Protection: Alex keeps our wording.
- Work IQ connections, Foundry model types and Copilot for Legal licensing researched and filled in.
- Added links Dataverse → Work IQ and Power Platform Connectors → Work IQ.
- Renamed Decision Models to Reasoning Models (later removed).

### 25 December 2026: review corrections
- Copilot Studio: the licence lets you build on the Microsoft Copilot harness, but agents on that harness use Copilot credits. Harness billing row updated; standard harness given its own licensing note.
- Cowork and Code: now tagged licence plus Copilot credits.
- Interpreter: 20 hours of simultaneous interpretation included; consecutive interpretation billed in credits.
- Credit drivers: Integration renamed Runtime, to match Microsoft's Copilot Credits Guide (models, context, tools, runtime).
- Grok: available beyond Frontier from 15 December 2026, billed in credits.
- Mistral: added to Copilot model choice (Copilot Studio, and Mistral Large 4 through Cowork for Frontier), billed in credits.
- DeepSeek: Copilot model choice link marked unconfirmed.
- Workspaces: Frontier tag added. MXC and Intune: marked preview. Copilot Chat basic tier: Outlook exception noted.
- Naming: Microsoft 365 Copilot app renamed the Microsoft Copilot app; noted on the Copilot app.
- Not changed: the review said Copilot Chat and standard harness agents come at no extra cost while the Microsoft Copilot harness falls outside the licence. Microsoft's billing page still says the licence lets you build on the Microsoft Copilot harness, with agent usage in credits, so the map follows that wording.

---

## Still to do

- Create a logo for the Copilot Architectural Brain
- Set up the GitHub repository (see GitHub launch plan)
- Find the missing logos: Whiteboard, Power Apps, Power Automate, Dataverse, Entra
- Watch: hybrid intelligence for Microsoft 365 Copilot, a date for Agent 365 controls and Intune policy on [[MXC]]

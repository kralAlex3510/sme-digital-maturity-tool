"""
Domain definitions, questions, and Likert descriptors for the
SME Digital Transformation Maturity Assessment.

Based on Li (2022) – five highest-influence criteria:
  A31  Customer Value Creation    25 %
  A21  Digital Strategy           15 %
  B31  Process Automation         20 %
  C33  IT System Support          25 %
  D11  Internal Collaboration     15 %
"""

LIKERT_LABELS = {
    1: "Very Low",
    2: "Low",
    3: "Moderate",
    4: "High",
    5: "Very High",
}

DOMAINS = {
    "A31": {
        "label": "Customer Value Creation",
        "weight": 0.25,
        "icon": "🎯",
        "description": (
            "Extent to which digital capabilities are used to understand, "
            "attract, and retain customers while delivering measurable value."
        ),
        "questions": [
            {
                "id": "A31_Q1",
                "text": "How extensively does your company use digital channels to collect and act on customer feedback?",
                "options": {
                    1: "No digital feedback channels. Decisions are based purely on intuition.",
                    2: "Occasional online surveys or basic contact forms; rarely reviewed.",
                    3: "Regular CRM-supported feedback collection with some segmentation.",
                    4: "Real-time analytics and NPS dashboards; feedback drives product decisions.",
                    5: "AI-driven customer-insight platform fully integrated into development cycles.",
                },
            },
            {
                "id": "A31_Q2",
                "text": "To what degree are digital tools used to personalise products, services, or communications for customers?",
                "options": {
                    1: "No personalisation; uniform offering for all customers.",
                    2: "Broad segment-based communication (e.g. mass e-mail blasts).",
                    3: "Basic personalisation using CRM tags and purchase history.",
                    4: "Dynamic personalisation across web, e-mail, and support channels.",
                    5: "Hyper-personalisation via machine learning models at every touchpoint.",
                },
            },
            {
                "id": "A31_Q3",
                "text": "How well does your company measure and improve the digital customer experience (e.g. journey mapping, UX testing)?",
                "options": {
                    1: "No measurement of digital customer experience.",
                    2: "Ad-hoc usability testing done rarely.",
                    3: "Structured UX reviews and journey maps revisited annually.",
                    4: "Continuous A/B testing and analytics with quarterly roadmap updates.",
                    5: "Ongoing multi-channel experience optimisation with closed-loop feedback.",
                },
            },
        ],
    },

    "A21": {
        "label": "Digital Strategy",
        "weight": 0.15,
        "icon": "📐",
        "description": (
            "Clarity, ambition, and execution of a formal digital strategy "
            "aligned with overall business objectives."
        ),
        "questions": [
            {
                "id": "A21_Q1",
                "text": "Does your company have a documented digital transformation strategy with clear goals and timelines?",
                "options": {
                    1: "No digital strategy exists; digital initiatives are ad hoc.",
                    2: "Informal digital goals mentioned in business plans but not documented.",
                    3: "A written digital strategy exists but is reviewed infrequently.",
                    4: "Documented strategy with KPIs reviewed quarterly and updated annually.",
                    5: "Living digital roadmap with OKRs, risk registers, and continuous board oversight.",
                },
            },
            {
                "id": "A21_Q2",
                "text": "How well is digital transformation aligned with and funded through the overall business strategy?",
                "options": {
                    1: "Digital is seen as an IT concern; no dedicated budget.",
                    2: "Small discretionary budget; digital discussed only at IT level.",
                    3: "Dedicated digital budget; strategy referenced in board discussions.",
                    4: "Digital goals embedded in business strategy with ring-fenced investment.",
                    5: "Digital transformation is the core strategic pillar with executive sponsorship.",
                },
            },
            {
                "id": "A21_Q3",
                "text": "How actively does leadership champion and communicate the digital vision company-wide?",
                "options": {
                    1: "Leadership is unaware of or uninterested in digital topics.",
                    2: "Leadership mentions digital occasionally in company meetings.",
                    3: "C-suite presents digital goals at least annually; some evangelism.",
                    4: "Leadership regularly communicates progress and celebrates digital wins.",
                    5: "Transformation story is embedded in culture; leaders are visible digital role models.",
                },
            },
        ],
    },

    "B31": {
        "label": "Process Automation",
        "weight": 0.20,
        "icon": "⚙️",
        "description": (
            "Degree to which repetitive and error-prone business processes "
            "have been automated, streamlined, or orchestrated digitally."
        ),
        "questions": [
            {
                "id": "B31_Q1",
                "text": "What proportion of your core operational processes (invoicing, inventory, HR, etc.) are automated?",
                "options": {
                    1: "Almost entirely manual; paper or spreadsheet-based.",
                    2: "A few isolated tasks automated (e.g. e-mail reminders).",
                    3: "Several key workflows automated with rule-based tools or ERP modules.",
                    4: "Majority of processes automated; exceptions handled by staff.",
                    5: "End-to-end process automation with intelligent orchestration and self-healing.",
                },
            },
            {
                "id": "B31_Q2",
                "text": "How effectively are automation tools integrated across departments (no data silos)?",
                "options": {
                    1: "Each department uses separate, disconnected systems.",
                    2: "Some manual data transfer between systems (e.g. CSV imports).",
                    3: "Partial integration via APIs or middleware; some silos remain.",
                    4: "Core systems fully integrated; near-real-time data flow across functions.",
                    5: "Unified data platform with event-driven integration and a single source of truth.",
                },
            },
            {
                "id": "B31_Q3",
                "text": "Does your company monitor automated processes and use data to continuously improve them?",
                "options": {
                    1: "No monitoring; issues discovered only when customers complain.",
                    2: "Periodic manual checks; ad-hoc fixes applied.",
                    3: "Basic dashboards tracking SLAs; monthly review meetings.",
                    4: "Real-time monitoring with alerts; improvement backlog actively managed.",
                    5: "AI-assisted process mining identifies and resolves inefficiencies proactively.",
                },
            },
        ],
    },

    "C33": {
        "label": "IT System Support",
        "weight": 0.25,
        "icon": "🖥️",
        "description": (
            "Maturity, reliability, and scalability of the underlying IT "
            "infrastructure and systems that enable digital operations."
        ),
        "questions": [
            {
                "id": "C33_Q1",
                "text": "How modern and scalable is your core IT infrastructure (servers, cloud, networking)?",
                "options": {
                    1: "Ageing on-premises servers; frequent downtime; no redundancy.",
                    2: "Partially modernised; some cloud services used opportunistically.",
                    3: "Hybrid cloud strategy in place; most systems up-to-date.",
                    4: "Cloud-first architecture; auto-scaling, disaster recovery tested regularly.",
                    5: "Fully cloud-native, serverless where appropriate; zero-trust security model.",
                },
            },
            {
                "id": "C33_Q2",
                "text": "How well do your IT systems support data collection, storage, and analysis at scale?",
                "options": {
                    1: "Data scattered in spreadsheets and local drives; no central repository.",
                    2: "Basic database in place; limited reporting capability.",
                    3: "Data warehouse or lake with structured reporting and BI dashboards.",
                    4: "Advanced analytics platform; self-service BI available to non-technical staff.",
                    5: "Real-time data streaming and ML pipelines; data treated as a strategic asset.",
                },
            },
            {
                "id": "C33_Q3",
                "text": "How robust are your cybersecurity practices and IT governance policies?",
                "options": {
                    1: "No formal policies; basic antivirus only; staff untrained.",
                    2: "Some policies exist on paper; patching irregular; no incident response plan.",
                    3: "ISO-27001 or equivalent framework partially implemented; annual security reviews.",
                    4: "Formal ISMS with regular audits, penetration testing, and staff training.",
                    5: "Continuous security monitoring (SOC), zero-trust, full compliance with relevant standards.",
                },
            },
        ],
    },

    "D11": {
        "label": "Internal Collaboration",
        "weight": 0.15,
        "icon": "🤝",
        "description": (
            "Effectiveness of digital tools and culture in enabling seamless "
            "communication, knowledge sharing, and teamwork across the organisation."
        ),
        "questions": [
            {
                "id": "D11_Q1",
                "text": "How extensively are digital collaboration tools (e.g. Teams, Slack, intranets) used for day-to-day work?",
                "options": {
                    1: "Communication is primarily via phone and in-person; e-mail only for formal messages.",
                    2: "E-mail dominant; messaging apps adopted by a few teams.",
                    3: "Company-wide collaboration platform in use; most teams onboarded.",
                    4: "Integrated workspace (chat, video, docs) with active usage metrics tracked.",
                    5: "Digital-first async culture with knowledge base, wikis, and automated workflows.",
                },
            },
            {
                "id": "D11_Q2",
                "text": "How well does your organisation capture and share knowledge digitally (documentation, wikis, lessons learned)?",
                "options": {
                    1: "Knowledge lives in individuals' heads or local files; high key-person risk.",
                    2: "Shared drives used; structure inconsistent and rarely maintained.",
                    3: "Wiki or intranet with reasonable coverage; updated semi-regularly.",
                    4: "Searchable knowledge base with version control; teams contribute regularly.",
                    5: "AI-assisted knowledge management surfaces relevant content automatically.",
                },
            },
            {
                "id": "D11_Q3",
                "text": "To what extent do cross-functional teams collaborate digitally on projects (shared tools, joint dashboards)?",
                "options": {
                    1: "Departments work in silos; hand-offs via e-mail or meetings only.",
                    2: "Occasional cross-team projects; ad-hoc tool use.",
                    3: "Project management tools (e.g. Jira, Asana) used for major initiatives.",
                    4: "Shared dashboards and workspaces standard for all cross-functional projects.",
                    5: "Fully transparent digital operating model; all work visible and collaborative.",
                },
            },
        ],
    },
}

DOMAIN_ORDER = ["A31", "A21", "B31", "C33", "D11"]

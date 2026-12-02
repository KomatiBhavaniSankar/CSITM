"""Default content for the CSITM site, taken from the CSITM pages on iimb.ac.in
(Home, About Us, Research, Events, Faculty Support) and from IIMB news items.

Used for a fresh content.json (content.seed) and, once, to fill in an older
content.json (content.migrate, schema 3). Section and event bodies are HTML
from the same small set of tags the admin rich-text editor allows."""
from __future__ import annotations

import hashlib

IIMB = "https://www.iimb.ac.in"


def _id(slug: str) -> str:
    return "s" + hashlib.sha1(slug.encode()).hexdigest()[:7]


def _a(url: str, text: str) -> str:
    return f'<a href="{url}">{text}</a>'


def _ul(items) -> str:
    return "<ul>" + "".join(f"<li>{i}</li>" for i in items) + "</ul>"


# =====================================================================
# Pages
# =====================================================================
ABOUT_PAGE = {
    "title": "About Us",
    "subtitle": "Launched in 1998, CSITM is IIM Bangalore's platform for co-creating knowledge with the technology "
                "industry, bringing together researchers, practitioners and policymakers.",
    "hero_image": "/static/assets/img/about-campus.jpg",
    "hero_full": False,
    "sections": [
        {"heading": "Vision", "image": "", "body":
            "<p>To be a global, renowned, academic centre of excellence enabling management researchers, "
            "practitioners, policymakers, bureaucrats and intellectuals to learn, contemplate on, and disseminate "
            "knowledge on the diverse effects of contemporary technologies on business, government, and society</p>"},
        {"heading": "History", "image": "", "body":
            "<p>Bengaluru has been the epicentre of the Indian IT industry since the early 1990s. To build a platform "
            "for co-creation of knowledge with the Indian IT industry, IIM Bangalore launched the Centre for Software "
            "and Information Technology Management (CSITM) in 1998. Over the decades, CSITM has consolidated "
            "research, consulting, teaching, and training efforts on management issues concerning the evolving "
            "Indian and global technology industry, especially in areas related to internet governance, "
            "cybersecurity, cloud, managing innovation with IT, and so on. CSITM has been extremely active as an "
            "intellectual hub of IT management, having conducted hundreds of events hosting prominent scholars and "
            "speakers from top universities and businesses from across the globe.</p>"},
        {"heading": "Activities", "image": "", "body": _ul([
            "Conducting talks and seminars by renowned scholars and experts on contemporary topics that are at the "
            "intersection of technology, business, and society",
            "Conducting conferences and summits bringing together business students, management researchers, and "
            "practitioners of technology industry",
            "Conducting workshops to encourage young faculty and research students to conduct high quality research "
            "work and to enable them to publish their work in top tier research journals on Information Systems and "
            "other management areas",
            "Conducting workshops to enable early career and prospective information systems academics to interact, "
            "conceptualize, design and develop graduate-level courses",
            "Conducting workshop to coach academics on research paper development",
            "Seminars to encourage and enable the Government of India (GoI) and State government policymakers to "
            "implement Digital Transformation initiatives",
            "Conducting panel discussions and roundtable workshops aimed at providing inputs to lawmakers and to "
            "discuss contemporary topics concerning technology and society",
            "Supporting research activities in emerging areas of technology management",
            "Training and consulting activities aiding digital transformation of organizations",
        ])},
        {"heading": "Collaboration", "image": "", "body":
            "<p>CSITM has been collaborating with International Software Product Management Association ("
            + _a("https://ispma.org", "ISPMA.org") + "), Software Freedom Law Centre ("
            + _a("https://sflc.in", "SFLC.in") + "), Association for Information Systems ("
            + _a("https://aisnet.org", "https://aisnet.org") + "), Wadhwani Institute of Technology and Policy ("
            + _a("https://witp.wfglobal.org", "https://witp.wfglobal.org") + ") and other IIMs in India, IITs and "
            "IIIT Bangalore.</p>"},
    ],
}

# Headings of the About page as shipped in schema 3; an About page still showing them gets the text above
ABOUT_HEADINGS_V3 = ["Vision", "History", "Activities", "Collaboration", "About IIM Bangalore"]

RESEARCH_PAGE = {
    "title": "Research",
    "subtitle": "How the Indian and global technology industry is managed: IT services and software products, "
                "outsourcing, governance, human resources and e-governance.",
    "hero_image": "/static/assets/img/research-banner.jpg",
    "hero_full": True,           # the whole photo, uncropped
    "sections": [
        {"heading": "Our research", "image": "", "body":
            "<p>CSITM's research examines how the Indian and global technology industry is managed, from IT "
            "services and software products to outsourcing, governance, human resources and e-governance. Our work "
            "includes study reports, peer-reviewed papers, working papers and completed research projects, listed "
            "below.</p>"},
        {"heading": "Research themes", "image": "", "body":
            "<h3>Industry and strategy</h3>" + _ul([
                "Business Strategies and Challenges in Indian IT services and software product organizations",
                "Innovation and Competition in IT industry",
                "Quality of products, processes and services in the Indian IT industry",
                "Metrics and data generation on Indian IT industry",
            ]) +
            "<h3>Work and organisations</h3>" + _ul([
                "Various aspects of software engineering management and project management in global IT and "
                "software organizations",
                "Outsourcing of knowledge-intensive services",
                "Globally distributed work",
                "Human Resource Management in IT and ITES organizations",
                "Knowledge Management in Indian software and IT organizations",
            ]) +
            "<h3>Technology, society and governance</h3>" + _ul([
                "IT in Economic Development",
                "Governance in the Indian IT sector",
                "E-Governance",
                "Contemporary IT based learning systems",
            ])},
    ],
}

SUPPORT_PAGE = {
    "title": "Faculty Support",
    "subtitle": "Faculty from IIM Bangalore's Information Systems area who lead the Centre's work.",
    "hero_image": "/static/assets/img/support-banner.jpg",
    "hero_full": False,
    "sections": [
        {"heading": "Faculty supporting CSITM", "image": "", "body":
            "<p>CSITM is supported by faculty from IIM Bangalore's Information Systems area. They lead the Centre's "
            "research, summits, seminars and academic programmes on managing digital technologies.</p>"
            f"<p>See all {_a(IIMB + '/faculty-information-systems', 'Information Systems area faculty')} or the "
            f"{_a(IIMB + '/faculty', 'IIMB faculty directory')}.</p>"},
    ],
    "people": [
        {"name": "Mayank Kumar", "role": "Chairperson, CSITM", "area": "Information Systems",
         "profile": IIMB + "/user/268/mayank-kumar", "photo": "", "email": "",
         "bio": "Chairs the First Doctoral Consortium under InCIS 2027 and co-chaired the 'Scholarship in the AI "
                "Age' workshop with the AIS India Chapter (January 2026). Member of the Academic Track committee "
                "of the 8th India Software Product Management Summit."},
        {"name": "Shankhadeep Banerjee", "role": "Faculty", "area": "Information Systems",
         "profile": IIMB + "/user/206/shankhadeep-banerjee", "photo": "", "email": "",
         "bio": "Chairperson of CSITM in 2022. Co-chaired the IS Curriculum & Pedagogy Practicum (August 2022) and "
                "the Academic Track of the 4th India Software Product Management Summit (January 2022), and took "
                "part in unveiling the ISPMA University Chapter at IIM Bangalore (February 2024)."},
        {"name": "Spurthy Dharanikota", "role": "Faculty", "area": "Information Systems",
         "profile": IIMB + "/user/235/spurthy-dharanikota", "photo": "", "email": "",
         "bio": "Program Chair for the Academic Track of the 5th (March 2023) and 6th (February 2024) India "
                "Software Product Management Summits, and took part in unveiling the ISPMA University Chapter at "
                "IIM Bangalore (February 2024)."},
        {"name": "Shankar Venkatagiri", "role": "Faculty", "area": "Information Systems",
         "profile": IIMB + "/user/153/shankar-venkatagiri", "photo": "", "email": "",
         "bio": "Led 'Openworld', a CSITM research project studying open-source e-learning environments that can "
                "be integrated to enhance the learning portal at IIMB and make it replicable."},
    ],
}

EVENTS_PAGE = {
    "title": "Events",
    "subtitle": "Seminars, panel discussions, conferences, summits and workshops hosted by CSITM.",
    "hero_image": "/static/assets/img/events-banner.jpg",
    "hero_full": False,
    "sections": [
        {"heading": "Flagship: India Software Product Management Summit", "image": "", "body":
            "<p>Since 2019, CSITM and the International Software Product Management Association (ISPMA) have "
            "co-hosted the India Software Product Management Summit, bringing together product management "
            "professionals, academics and students for keynotes, workshops, research and industry tracks, a student "
            "case competition and the SPM Excellence Awards.</p>" + _ul([
                _a("/events/spm-summit-2019", "1st edition, 2019") + ": first of its kind in India; 150+ attendees",
                _a("/events/spm-summit-2020", "2nd edition, 2020") + ": 200+ attendees",
                _a("/events/spm-summit-india-2021", "3rd edition, 2021") + ": The Product Management Renaissance: 2021 &amp; Beyond (virtual)",
                _a("/events/spm-summit-india-2022", "4th edition, 2022") + ": Building safe, secure and smart digital products &amp; platforms (virtual)",
                _a("/events/spm-summit-india-2023", "5th edition, 2023") + ": Bridging New Frontiers and Opportunities – Product Management as a Catalyst",
                _a("/events/spm-summit-india-2024", "6th edition, 2024") + ": Product AI: Navigating The Future of Product Management",
                _a("/events/7th-india-software-product-management-summit", "7th edition, 2025") + ": Software Product Management Excellence at Scale",
                _a("/events/8th-india-software-product-management-summit", "8th edition, 2026") + ": Building a Product Nation: Agile, AI-Driven and Accountable",
                _a("/events/9th-india-software-product-management-summit", "9th edition, 2027") + ": product management in the age of Agentic AI",
            ])},
        {"heading": "Event series", "image": "", "body":
            "<h3>Technology and Society, and Future of Tech</h3>"
            "<p>Workshops and roundtables with Software Freedom Law Centre (SFLC.in) on contemporary topics at the "
            "intersection of technology and society, such as healthcare IT, ethics by design in AI, internet "
            "shutdowns and encryption.</p>"
            "<h3>Being Future Ready: Masterclass series for policymakers</h3>"
            "<p>A masterclass webinar series for Government of India and State government policymakers, run with "
            "the Wadhwani Institute of Technology and Policy (WITP) and Karmayogi Bharat / Digital India. Fourteen "
            "episodes from October 2022 to February 2024, also live streamed.</p>"
            "<h3>Rendezvous with Information System Researchers</h3>"
            "<p>Twelve virtual research-method webinars held with the India Chapter of the Association for "
            "Information Systems (INAIS) from June to September 2020.</p>"
            "<h3>Top IS Publications from India</h3>"
            "<p>A series honouring top IS research papers published in reputed journals (FT50 / ABDC A*) by "
            "research scholars from Indian B-schools.</p>"
            "<h3>Tech &amp; Us</h3>"
            "<p>Online book-talks with authors of non-fiction books on our relationship with contemporary "
            "technologies, part of CSITM's efforts to fuel sociotechnical thought leadership in India.</p>"
            "<h3>IS research seminars and panels</h3>"
            "<p>Regular seminars and panel discussions with researchers from universities in India and around the "
            "world, most held in hybrid mode.</p>"},
        {"heading": "Event archives", "image": "", "body": _ul([
            _a(IIMB + "/sites/default/files/inline-files/Past-Events-CSITM-2024.pdf",
               "View details of conferences held in 2024 (PDF)"),
            _a(IIMB + "/sites/default/files/inline-files/Events%20and%20Conferences_04%20Sep%202023.doc.pdf",
               "View the archive of events, workshops and seminars, as of September 2023 (PDF)"),
        ])},
    ],
}

# Home page: the full second overview paragraph from the CSITM home page
OVERVIEW_TEXT_FULL = (
    "For more than two decades, CSITM has been using its global network and resources to serve as a hub for open "
    "exchange of information among academia, government, and industry on the evolving nature and impact of "
    "contemporary technologies on business, government, and society. To this end, CSITM has conducted numerous "
    "events in the form of seminars, panel discussions, conferences, and workshops. Also, for dissemination and "
    "application of the collected knowledge, it has been conducting training, research, and consulting activities "
    "on managing digital technologies in organizations.")

HOME_RECENT = [
    {"kind": "Summit", "title": "Software Product Management India Summit 2021",
     "meta": "In association with the International Software Product Management Association (ISPMA)",
     "url": "/events/spm-summit-india-2021"},
    {"kind": "Expert panel discussions", "title": "Technology and Society series",
     "meta": "In partnership with Software Freedom Law Centre (SFLC.in), on several current topics of debate "
             "(Encryption, Internet Shutdowns, etc.)",
     "url": "/events/roundtable-encryption-debate-in-india"},
    {"kind": "Talk series", "title": "Ethics in AI Talk Series: A Conversation on Information Regulation, "
                                     "Artificial Intelligence, and Governance",
     "meta": "In partnership with the Centre for Law and Policy Research",
     "url": "/events/panel-discussion-on-ai-and-governance"},
]

IIMB_LINKS = {
    "IIMB Home": IIMB,
    "About IIMB": IIMB + "/about-institute",
    "Centres of Excellence": IIMB + "/centres-of-excellence",
    "Information Systems faculty": IIMB + "/faculty-information-systems",
    "IIMB Research": IIMB + "/iimb-research",
    "IIMB Management Review": IIMB + "/imr/",
    "Programmes": IIMB + "/programmes",
    "Library": "https://library.iimb.ac.in/library",
}


# =====================================================================
# Events
# =====================================================================
def _ev(slug, title, type_, start, end=None, precision="day", venue="", desc="", body="", links=None,
        highlight=False):
    return {"id": _id("ev:" + slug), "slug": slug, "title": title, "type": type_, "date": start,
            "end_date": end or start, "date_precision": precision, "time": "", "venue": venue,
            "description": desc, "body": body, "image": "", "images": [], "links": links or [],
            "highlight": highlight}


def _more(url, label="Read more on IIMB"):
    return [{"label": label, "url": url}]


SPM = "International Software Product Management Association (ISPMA)"

EVENTS = [
    # ---------------- upcoming / recent (news items on the Events page) ----------------
    _ev("ai-for-everyday-productivity", "AI for Everyday Productivity", "Workshop", "2026-11-19",
        venue="IIM Bangalore campus · in partnership with AIS India",
        desc="A one-day programme hosted by CSITM in partnership with AIS India.",
        body="<p>CSITM, in partnership with AIS India, hosted 'AI for Everyday Productivity', a one-day workshop on "
             "19 November 2026 at the IIM Bangalore campus.</p>",
        links=_more(IIMB + "/node/14833")),
    _ev("the-india-lens-building-theory-from-indian-phenomena",
        "The India Lens: Building Theory from Indian Phenomena", "Workshop", "2026-12-01", "2026-12-02",
        venue="With the AIS India Chapter",
        desc="A two-day Scholarly Advancement Mentorship Workshop with the AIS India Chapter, led by Prof. Abhay "
             "Mishra. CSITM invites paper submissions.",
        body="<p>CSITM invites paper submissions for 'The India Lens: Building Theory from Indian Phenomena', a "
             "Scholarly Advancement Mentorship Workshop.</p>"
             "<p>The two-day workshop with the AIS India Chapter, led by Prof. Abhay Mishra, will be held on 1 and 2 "
             "December 2026.</p>",
        links=_more(IIMB + "/node/768", "Details and submissions")),
    _ev("semiconductor-conclave-2026", "Semiconductor Conclave 2026", "Conference", "2026-12-05",
        venue="Jointly with the IEEE CEDA Bangalore Chapter",
        desc="Themed 'Beyond Technology: The Business and Management of Semiconductors'.",
        body="<p>The Centre for Software &amp; IT Management, jointly with the IEEE CEDA Bangalore Chapter, hosts "
             "Semiconductor Conclave 2026 on 5 December.</p>"
             "<p>Themed on 'Beyond Technology: The Business and Management of Semiconductors', the event aims to "
             "boost management capabilities and research agenda to scale India's semiconductor industry.</p>",
        links=_more(IIMB + "/node/6609")),
    _ev("9th-india-software-product-management-summit", "9th India Software Product Management Summit",
        "Summit", "2027-02-11", "2027-02-13", venue="IIM Bangalore · with " + SPM,
        desc="A three-day summit with ISPMA exploring product management in the age of Agentic AI.",
        body="<p>CSITM will host the 9th India Software Product Management Summit, a three-day summit in "
             "collaboration with the International Software Product Management Association, to explore product "
             "management in the age of Agentic AI.</p>"
             "<p>The Research Track will be held on 11 February 2027 as a pre-summit event, followed by the main "
             "summit on 12–13 February 2027 at IIM Bangalore. The programme will feature keynote addresses, "
             "interactive workshops, panel discussions, fireside chats, a student case competition, and "
             "demonstrations of industry best practices.</p>"
             "<p>Research Track submissions were due on 1 December 2026.</p>",
        links=[{"label": "Summit page", "url": IIMB + "/ispma-2027"},
               {"label": "Research Track call for papers", "url": "https://easychair.org/cfp/spmsummit2027"}],
        highlight=True),
    _ev("first-doctoral-consortium-incis-2027", "First Doctoral Consortium under InCIS 2027",
        "Doctoral consortium", "2027-03-11",
        venue="IIM Bangalore · pre-conference event of InCIS 2027",
        desc="CSITM hosts the Doctoral Consortium of the third India Conference on Information Systems (InCIS "
             "2027). Applications for limited seats opened on 25 July 2026.",
        body="<p>CSITM invites applications for the Doctoral Consortium of the third India Conference on "
             "Information Systems (InCIS 2027), the first such consortium under InCIS. It takes place at IIM "
             "Bangalore on 11 March 2027 as a pre-conference event.</p>"
             "<p>The Doctoral Consortium is chaired by Prof. Mayank Kumar, Chairperson, CSITM. Applications for the "
             "limited available seats opened on 25 July 2026.</p>"
             "<p>InCIS 2027 itself is held on 12–14 March 2027 at the Department of Management Studies, IIT Madras, "
             "in collaboration with the AIS India Chapter.</p>",
        links=_more(IIMB + "/node/757")),
    _ev("student-innovation-and-product-summit-2026", "Student Innovation & Product Summit 2026", "Summit",
        "2026-07-30", venue="IIM Bangalore campus",
        desc="21 student teams pitched products at IIM Bangalore's Student Innovation & Product Summit 2026.",
        body="<p>Finalists from across India presented software innovations in AI, digital trust, and technology "
             "for social impact before an industry jury. Twenty-one student teams pitched their products.</p>",
        links=_more(IIMB + "/node/2990")),
    _ev("navigating-indias-new-cyber-reality", "Navigating India's new cyber reality in the age of AI-driven "
        "threats", "Panel discussion", "2026-07-14",
        desc="Speakers called for embedding trust, security, and cyber resilience into India's digital future.",
        body="<p>CSITM hosted a panel discussion on navigating India's new cyber reality in the age of AI-driven "
             "threats. Speakers called for embedding trust, security, and cyber resilience into India's digital "
             "future.</p>",
        links=_more(IIMB + "/node/12751")),
    _ev("scholarship-in-the-ai-age", "Scholarship in the AI Age", "Workshop", "2026-01-22", "2026-01-23",
        venue="With the AIS India Chapter",
        desc="A two-day workshop by CSITM at IIMB and the AIS India Chapter, opened by a keynote from Prof. Rahul "
             "De'.",
        body="<p>CSITM at IIMB and the AIS India Chapter inaugurated a two-day workshop on 'Scholarship in the AI "
             "Age'. The inaugural keynote address was delivered by Prof. Rahul De' on 'Beyond the Script: "
             "Performativity, GenAI, and the Shifting Stage of Scholarship'.</p>"
             "<p>Workshop co-chairs: Prof. Sujeet K. Sharma (President, AIS India Chapter) and Prof. Mayank Kumar "
             "(Chairperson, CSITM).</p>",
        links=_more(IIMB + "/node/14538")),
    _ev("future-of-consulting-in-the-age-of-ai", "Future of Consulting in the Age of AI", "Talk",
        "2025-12-02", venue="Speaker: Dr. Bhaskar Ghosh",
        desc="Problem solving with human creativity coupled with machine efficiency is the key: Dr. Bhaskar "
             "Ghosh.",
        body="<p>Hosted by CSITM, the session on 'Future of Consulting in the Age of AI' explored what it takes for "
             "businesses and professionals to thrive by becoming AI-augmented problem solvers and strategic "
             "leaders.</p>",
        links=_more(IIMB + "/node/14461")),
    _ev("the-work-we-keep", "The Work We Keep: What Will Still Be Human in a Future Led by AI and Machines",
        "Panel discussion", "2025-09-18",
        desc="\"AI can support, but not replicate, the human dimension\": thought leaders during a discussion "
             "hosted by CSITM.",
        body="<p>Global experts suggested that ethical responsibility and human values must guide AI adoption, "
             "during the session on 'The Work We Keep: What Will Still Be Human in a Future Led by AI and "
             "Machines'.</p>",
        links=_more(IIMB + "/node/14372")),
    _ev("ai-crypto-and-social-algorithm-in-the-future-of-finance",
        "AI, Crypto & Social Algorithm in the Future of Finance", "Panel discussion", "2025-08-20",
        desc="Eminent finance experts from the Federal Reserve Bank of Philadelphia, Cambridge University and "
             "Indiana University.",
        body="<p>CSITM hosted a panel on AI, Crypto &amp; Social Algorithm in the Future of Finance. The discussion "
             "gathered eminent finance experts from the Federal Reserve Bank of Philadelphia, Cambridge University "
             "and Indiana University.</p>",
        links=_more(IIMB + "/node/14255")),
    _ev("book-launch-ai-for-managers", "Book launch: 'AI for Managers' by Prof. Rahul De'", "Book launch",
        "2025-05-24", desc="CSITM hosted the book launch for Prof. Rahul De's latest work, 'AI for Managers'.",
        body="<p>CSITM hosted the book launch for Prof. Rahul De's latest work, 'AI for Managers'.</p>",
        links=_more(IIMB + "/node/14022")),
    _ev("7th-india-software-product-management-summit", "7th India Software Product Management Summit",
        "Summit", "2025-02-28", "2025-03-01", venue="IIM Bangalore · with " + SPM,
        desc="Theme: 'Software Product Management Excellence at Scale'. Over 350 participants from academia and "
             "industry.",
        body="<p>Seventh edition with ISPMA, on the theme 'Software Product Management Excellence at Scale'. "
             "Information Systems experts sparked discussion on the transformative impact of digitization.</p>"
             "<h3>Organisers</h3>" + _ul([
                 "Summit Chair: Prof. S. Sadagopan",
                 "Co-Chair: Mr. Venkatesh Mahadevan (Fellow, British Computer Society)",
                 "Academic Track Program Chair: Prof. Merlin Nandy (IIM Sambalpur)",
                 "Industry Track Chair: Ms. Subhashini Dhandapani (IIMB alumna)",
             ]) +
             "<h3>Highlights</h3>"
             "<p>Over 350 participants from academia and industry. Keynotes by Dr. S. Somanath (Former ISRO "
             "Chairman), Wg. Cdr. Rakesh Sharma (Astronaut), Dr. A. Velumani (Founder, Thyrocare) and Mr. Sudhanshu "
             "Mani (creator of Vande Bharat). In his keynote, Dr. Somanath described software as the silent power "
             "behind India's space success. The summit also featured panel discussions, fireside chats, a student "
             "case competition and the Excellence Awards ceremony.</p>",
        links=[{"label": "Summit report on IIMB", "url": IIMB + "/node/13890"},
               {"label": "Dr. S. Somanath's keynote", "url": IIMB + "/node/13891"}]),
    _ev("ecological-consequences-of-digital-proliferation",
        "Understanding (unintended?) environmental consequences of digital and IS technology proliferation",
        "Webinar", "2024-10-01", precision="month", venue="Online",
        desc="A panel on CO2 emissions, resource consumption, e-waste and pollution from digital technologies.",
        body="<p>The webinar explored CO2 emissions, resource consumption, e-waste and pollution from digital "
             "technologies, with historical shifts, current trends and emerging patterns.</p>"
             "<h3>Panel</h3>" + _ul([
                 "Dr. Vivek (IIMB alumnus, independent researcher)",
                 "Dr. Uttam Doraswami (founder and director, Elxion Pvt. Ltd.)",
                 "Prof. Jyoti Bhat (IIMB alumna, Adjunct Professor, IIM Bangalore)",
                 "Mr. Krish Vijayraghavan (Ramboll, USA)",
                 "Ms. Keerthi Dsouza (LGS Assurance Pvt. Ltd.)",
             ]),
        links=[{"label": "Webinar summary (PDF)",
                "url": IIMB + "/sites/default/files/inline-files/ecological-consequences-digital.pdf"},
               {"label": "Read more on IIMB", "url": IIMB + "/node/13916"}]),

    # ---------------- conferences and summits ----------------
    _ev("state-of-the-map-asia-2018", "State of the Map Asia 2018", "Conference", "2018-11-17", "2018-11-18",
        venue="IIM Bangalore · with the Centre for Public Policy (CPP) and SOTMAC",
        desc="Two-day conference on mobilizing, sustaining and growing more inclusive open mapping communities. "
             "Over 300 participants.",
        body="<p>A two-day conference hosted by CSITM, the Centre for Public Policy (CPP) of IIM Bangalore and "
             "SOTMAC (State of the Map Asia 2018 Committee).</p>"
             "<p>Presentations, panel discussions and workshops about mobilizing, sustaining and growing more "
             "inclusive open mapping communities. SOTM Asia has been the annual conference of OpenStreetMap "
             "communities since 2015 (Jakarta 2015, Manila 2016, Kathmandu 2017). It brought together participants "
             "from around Asia to discuss challenges, learn, and initiate study and research on mapping.</p>"
             "<p>Over 300 participants; good press coverage.</p>"),
    _ev("spm-summit-2019", "Software Product Management Summit 2019", "Summit", "2019-02-14", "2019-02-15",
        venue="With " + SPM,
        desc="The first event of its kind in India. Over 150 product management professionals, aspirants and "
             "students.",
        body="<p>A two-day event with ISPMA, the first of its kind in India.</p>"
             "<p>Over 150 product management professionals, aspirants and students attended. An opportunity for SPM "
             "professionals to connect, network and celebrate excellence, with workshops, panel discussions, "
             "keynotes and a student showcase. International participants; good press coverage.</p>",
        links=[{"label": "ISPMA", "url": "https://ispma.org"}]),
    _ev("spm-summit-2020", "Software Product Management Summit 2020", "Summit", "2020-01-17", "2020-01-18",
        venue="With " + SPM,
        desc="Second edition. Over 200 product management professionals, academicians, aspirants and students.",
        body="<p>Second edition, with ISPMA.</p>"
             "<p>Over 200 product management professionals, academicians, aspirants and students. Academic and "
             "industry tracks with paper presentations, student showcase, workshops, keynotes and panel "
             "discussions. New additions: research and practice paper presentations, student presentations, mentor "
             "interactions, interviews and practitioner conversations.</p>"),
    _ev("spm-summit-india-2021", "Software Product Management Summit India 2021", "Summit", "2021-03-19",
        "2021-03-20", venue="Virtual · with " + SPM,
        desc="Third edition, themed 'The Product Management Renaissance: 2021 & Beyond'. Over 250 participants.",
        body="<p>Third edition with ISPMA, on the theme 'The Product Management Renaissance: 2021 &amp; "
             "Beyond'.</p>"
             "<p>A collaborative virtual conference by IIMB and ISPMA with three tracks (Academic / Research, "
             "Industry, Workshops) and over 250 participants. The research track, introduced this year, drew "
             "submissions from around the world, and the best papers received awards. There was also a student "
             "showcase, and the Jury announced the SPM Excellence Awards.</p>"),
    _ev("spm-summit-india-2022", "Software Product Management Summit India 2022", "Summit", "2022-01-21",
        "2022-01-22", venue="Virtual · with " + SPM,
        desc="Fourth edition, themed 'Building safe, secure and smart digital products & platforms'. Over 250 "
             "participants.",
        body="<p>Fourth edition with ISPMA, on the theme 'Building safe, secure and smart digital products &amp; "
             "platforms'. Academic / Research track, Industry track and workshops; SPM Excellence Awards. Virtual "
             "mode; over 250 participants.</p>" + _ul([
                 "Summit co-chairs: Prof. S. Sadagopan (Ex-Director, IIIT Bangalore) and Haragopal Mangipudi "
                 "(Adjunct Faculty, IIMB)",
                 "Academic Track co-chairs: Dr. Laxmi Gunupudi (Adjunct Faculty, IIMB) and Prof. Shankhadeep "
                 "Banerjee (Faculty, IIMB and Chairperson, CSITM)",
             ])),
    _ev("is-curriculum-and-pedagogy-practicum", "IS Curriculum & Pedagogy Practicum", "Workshop",
        "2022-08-26", "2022-08-27", venue="IIM Bangalore campus · with the AIS India Chapter (INAIS)",
        desc="A two-day workshop for early career and prospective IS academics to design and develop "
             "graduate-level courses. Over 30 young faculty took part.",
        body="<p>A two-day on-campus workshop for early career and prospective information systems academics to "
             "interact, conceptualize, design and develop graduate-level courses, held with the Association for "
             "Information Systems – India Chapter (INAIS).</p>" + _ul([
                 "Workshop chairs: Prof. Shankhadeep Banerjee (CSITM, IIMB) and Prof. Sujeet Kumar Sharma "
                 "(Secretary, AIS India Chapter, IIM Trichy)",
                 "Facilitators from IITs and IIMs: Prof. Rahul De', Prof. Raghav H. Rao, Prof. Jang B. Singh, "
                 "Prof. Priya Seetharaman, Prof. Sujeet K. Sharma and Prof. Sumeet Gupta",
             ]) + "<p>Over 30 young faculty from across India benefited.</p>"),
    _ev("spm-summit-india-2023", "Software Product Management Summit India 2023", "Summit", "2023-03-02",
        "2023-03-04", venue="IIM Bangalore campus · with " + SPM,
        desc="Fifth edition, themed 'Bridging New Frontiers and Opportunities – Product Management as a "
             "Catalyst'. Over 300 participants.",
        body="<p>Fifth edition with ISPMA, on the theme 'Bridging New Frontiers and Opportunities – Product "
             "Management as a Catalyst'. Pre-conference workshops on 2 March; summit on 3–4 March with over 300 "
             "participants.</p>" + _ul([
                 "Summit Chair: Prof. S. Sadagopan",
                 "Academic Track Program Chair: Prof. Spurthy Dharanikota (IS Area, IIMB)",
                 "Industry Track Chair: Mr. Muthu Ranganathan (Oracle)",
                 "Jury Chair for Excellence Awards: Mr. Hans-Bernd Kittlaus (Chairman, ISPMA)",
                 "Inaugural keynote: Dr. Ajai Chowdhry (Co-Founder, HCL)",
             ]) + "<p>Awards were presented for the best academic papers and industry best practices.</p>"),
    _ev("spm-summit-india-2024", "Software Product Management Summit India 2024", "Summit", "2024-02-15",
        "2024-02-17", venue="IIM Bangalore · with " + SPM,
        desc="Sixth edition, themed 'Product AI: Navigating The Future of Product Management'. Over 350 "
             "participants; the ISPMA University Chapter at IIM Bangalore was unveiled.",
        body="<p>Sixth edition with ISPMA, on the theme 'Product AI: Navigating The Future of Product "
             "Management'. Over 350 participants took part in panel discussions, presentations, a fireside chat, "
             "academic paper presentations and the Excellence Awards.</p>" + _ul([
                 "Conference Chair: Prof. S. Sadagopan",
                 "Academic Track Program Chair: Prof. Spurthy Dharanikota",
             ]) +
             "<p>The ISPMA University Chapter at IIM Bangalore was unveiled by Prof. Rishikesha T. Krishnan "
             "(Director, IIMB), Prof. S. Sadagopan, Hans-Bernd Kittlaus, Prof. Haragopal Mangipudi (Global Board "
             "member, ISPMA), Prof. Shankhadeep Banerjee and Prof. Spurthy Dharanikota.</p>"
             "<p>The Student Case Competition saw presentations from students of UC Berkeley, IIM Sambalpur and IIM "
             "Bangalore.</p>"),
    _ev("insig-2024", "inSIG 2024 (India School of Internet Governance)", "Conference", "2024-09-30",
        "2024-10-01", precision="month", venue="Jointly hosted by the ISOC India Bengaluru Chapter and CSITM",
        desc="Four days of keynotes, workshops, panel discussions and fireside chats on Internet Governance and "
             "Digital Policy.",
        body="<p>Jointly hosted by the ISOC India Bengaluru Chapter and CSITM. Day 0 (30 September 2024) was the "
             "Youth Internet Governance Forum (YIGF).</p>"
             "<p>Over four days, keynotes, workshops, panel discussions and fireside chats engaged young "
             "professionals from around the world on Internet Governance and Digital Policy, equipping participants "
             "to contribute to national and global Internet Governance processes. Students from IIMB and other "
             "institutes were selected through a fellowship program.</p>"),

    # ---------------- 1. technology and society ----------------
    _ev("conference-on-internet-governance-indias-perspective", "Conference on Internet Governance: India's "
        "Perspective", "Conference", "2016-01-01", precision="month", venue="With IEEE",
        desc="Brought together stakeholders from industry, academia and NGOs to discuss internet governance from "
             "India's perspective.",
        body="<p>Conducted with IEEE to bring together stakeholders from industry, academia and NGOs to discuss "
             "internet governance from India's perspective.</p>"
             "<p>Outcome: fostered a multi-stakeholder discussion and carried it forward to IEEE ETAP (Experts in "
             "Technology and Policy).</p>"),
    _ev("workshop-edtech-startups-and-education-reform", "Workshop on Impact of Education Technology Startups "
        "on Education Reform in India", "Workshop", "2016-01-01", precision="month",
        desc="A participative workshop on the impact edtech startups can have on the reform goals set by RTE, Niti "
             "Aayog and other government initiatives.",
        body="<p>A participative workshop assessing the impact edtech startups can have on the reform goals set by "
             "RTE, Niti Aayog and other government initiatives.</p>"),
    _ev("roundtable-on-information-technology-in-healthcare", "Roundtable on Information Technology in "
        "Healthcare", "Roundtable", "2019-04-27", venue="Future of Tech series · with SFLC.in",
        desc="First event in the 'Future of Tech' series: a closed-door, invite-only roundtable with healthcare "
             "experts.",
        body="<p>The first event in the 'Future of Tech' series with Software Freedom Law Centre (SFLC.in). "
             "Participants came from the healthcare industry (established companies and startups); the roundtable "
             "was closed-door and invite-only with chosen experts.</p>"
             "<p>Outcome: a report was generated and circulated, with outcomes to benefit policy making.</p>"),
    _ev("roundtable-on-ethics-by-design-in-ai-systems", "Roundtable on ensuring Ethics by Design in AI Systems",
        "Roundtable", "2019-07-20", venue="Future of Tech series · with SFLC.in",
        desc="Second event in the 'Future of Tech' series, with participants from industry, academia, IT, "
             "students and lawyers.",
        body="<p>The second event in the 'Future of Tech' series, in the same closed-door format. Participants came "
             "from varied industries, academia, IT, students and lawyers.</p>"
             "<p>Outcome: a report was generated and circulated to benefit policy making.</p>"),
    _ev("roundtable-on-ai-in-fintech", "Roundtable on The Advent of AI in Fintech – Privacy, Security and "
        "Governance", "Roundtable", "2019-10-19", venue="Future of Tech series · with SFLC.in",
        desc="Third event in the 'Future of Tech' series, with participants from fintech, large IT companies, "
             "banking, academia, students and lawyers.",
        body="<p>The third event in the 'Future of Tech' series. Participants came from fintech (startups and "
             "established companies), large IT companies, banking, academia, students and lawyers.</p>"
             "<p>Outcome: a report was generated and circulated to benefit policy making.</p>"),
    _ev("webinar-on-contact-tracing-apps", "Webinar on Contact Tracing apps", "Webinar", "2020-06-03",
        venue="Online · Future of Tech series · with SFLC.in",
        desc="Prof. Rahul De' interviewed legal experts on the design, implementation and effectiveness of "
             "contact tracing apps.",
        body="<p>Prof. Rahul De' interviewed legal experts on the design, implementation and effectiveness of "
             "contact tracing apps.</p>"
             "<p>Outcome: of value to PhD students and faculty at IIMB and other institutes, especially FPM students "
             "working on risk and healthcare (privacy and ethics). A captioned video was widely "
             "disseminated.</p>"),
    _ev("roundtable-on-internet-shutdowns", "Roundtable on Internet Shutdowns", "Roundtable", "2020-11-11",
        venue="Technology and Society series · with SFLC.in",
        desc="A panel of eminent lawmakers, social activists, academics and lawyers, moderated by Prof. Neena "
             "Pandey (IIM Visakhapatnam).",
        body="<p>A panel of eminent lawmakers, social activists, academics and lawyers, moderated by Prof. Neena "
             "Pandey (IIM Visakhapatnam), in the 'Technology and Society' series with SFLC.in.</p>"
             "<p>Outcome: helps stakeholders highlight key points at the right forum and guide authorities "
             "globally.</p>"),
    _ev("roundtable-encryption-debate-in-india", "Roundtable on 'Encryption Debate in India: The Road Ahead'",
        "Roundtable", "2021-01-21", venue="Technology and Society series · with SFLC.in",
        desc="A panel of lawmakers, bureaucrats, researchers, social activists, academics and lawyers.",
        body="<p>A panel of lawmakers, bureaucrats, researchers, social activists, academics and lawyers, moderated "
             "by Prof. Anil Suraj (IIMB) and Mishi Choudhary (Managing Partner, Mishi Choudhary &amp; Associates "
             "LLP), in the 'Technology and Society' series with SFLC.in.</p>"
             "<p>Outcome: helps stakeholders highlight key points at the right forum and guide authorities "
             "globally.</p>"),

    # ---------------- 2. training young professionals ----------------
    _ev("workshop-on-ux-design", "User Experience (UX) Design: Fundamental Principles and Practical "
        "Applications", "Workshop", "2024-07-01", precision="month", venue="IIM Bangalore campus",
        desc="A workshop led by UX industry veteran Mr. Arun Iyer to upskill professionals in design.",
        body="<p>CSITM took up the initiative to coach and upskill professionals in Digital Transformation, Product "
             "Management and Design skills. The workshop was led by Mr. Arun Iyer, an industry veteran in UX and "
             "design, on the IIMB campus.</p>"
             "<p>It covered core UX principles through interactive sessions on design thinking, real-world examples "
             "of poor and effective design, and practical exercises on research methods, evaluation techniques and "
             "best practices. Participants included entry-level and mid-career professionals and students. The "
             "workshop was well received, and CSITM plans more such workshops.</p>"),

    # ---------------- 3. research writing ----------------
    _ev("theory-development-and-writing-empirical-papers", "Theory Development and Writing Empirical Papers "
        "for Top-Tier Journals", "Workshop", "2025-01-01", precision="month",
        venue="With Prof. Viswanath Venkatesh (Virginia Tech)",
        desc="A two-day workshop with Prof. Viswanath Venkatesh on theory development and crafting research "
             "papers.",
        body="<p>Conducted by CSITM, R&amp;P and the Office of the Dean Faculty of IIM Bangalore, with Prof. "
             "Viswanath Venkatesh (Eminent Scholar and Verizon Chair, Virginia Tech – Pamplin College of "
             "Business).</p>"
             "<p>Day 1: lectures on theory development and crafting the front-end of research papers. Day 2: "
             "hands-on exercises, group discussions and detailed feedback. Participant feedback was "
             "excellent.</p>"),

    # ---------------- 4. inputs to lawmakers ----------------
    _ev("workshop-on-privacy-and-data-protection", "Workshop on Privacy & Data Protection in the Digital "
        "Economy", "Workshop", "2016-08-01", precision="month", venue="With SFLC.in",
        desc="Held with SFLC.in; led to a joint research project on cybersecurity policies.",
        body="<p>Held with SFLC.in.</p><p>Outcome: a research project (CSITM &amp; SFLC.in) on cybersecurity "
             "policies was launched.</p>"),
    _ev("roundtable-building-an-india-data-protection-framework", "Roundtable on 'Building an India Data "
        "Protection Framework – Next Steps'", "Roundtable", "2018-02-01", precision="month",
        venue="With SFLC.in and Ananta Aspen Centre",
        desc="Over 60 lawyers, industry veterans, start-up CEOs and academicians took part.",
        body="<p>A joint event with SFLC.in and Ananta Aspen Centre.</p>"
             "<p>Over 60 lawyers, industry veterans, start-up CEOs and academicians participated. Declarations "
             "covered informed consent and onus, awareness on \"copyleft\" and soliciting consent from willing "
             "individuals, and \"Localization of Data\".</p>"),
    _ev("data-governance-network-roundtable", "Participation in Data Governance Network Roundtable",
        "Roundtable", "2018-08-01", precision="month", venue="Organised by IDFC Institute, Bangalore",
        desc="IDFC Institute's roundtable on establishing a network on privacy and data protection. IIMB is now "
             "part of the network.",
        body="<p>IDFC Institute organized a roundtable in Bangalore on establishing a network on privacy and data "
             "protection.</p>"
             "<p>Outcome: IIMB is now part of the network. The contributions of Prof. Rahul De' were considered "
             "highly valuable.</p>"),
    _ev("roundtable-on-data-protection-2018", "Participation in Roundtable on Data Protection", "Roundtable",
        "2018-09-01", precision="month", venue="Organised by SFLC.in, Bangalore",
        desc="IIMB contributed to the comments submitted to the ministry on the draft Personal Data Protection "
             "Bill, 2018.",
        body="<p>Following the Justice B.N. Srikrishna report and the draft \"Personal Data Protection Bill, "
             "2018\", the Ministry called for comments, and SFLC.in organised a roundtable in Bangalore.</p>"
             "<p>Outcome: IIMB contributed to the comments submitted to the ministry; its role as an academic and "
             "research institution was considered of high importance.</p>"),

    # ---------------- 5. other contemporary topics ----------------
    _ev("agile-software-development-at-scale", "Workshop on Agile Software Development at Scale: Exploring the "
        "Management Frontier", "Workshop", "2016-07-01", precision="month",
        desc="Experiences with practicing agile at scale, including 'Distributed Agile project management: A "
             "myth?'",
        body="<p>Experiences with practicing agile at scale, including \"Distributed Agile project management: A "
             "myth?\". The workshop helped exchange knowledge and best practices.</p>"),
    _ev("panel-on-changing-business-model-of-it-companies", "Panel discussion on the changing business model "
        "of IT companies", "Panel discussion", "2016-08-01", precision="month",
        desc="How IT companies sustain growth and react to changes in technology and customer expectations.",
        body="<p>How IT companies sustain growth and react to changes in technology and customer "
             "expectations.</p>"
             "<p>Outcome: a research project on the changing nature of alliances and partnerships was "
             "launched.</p>"),
    _ev("workshop-on-artificial-intelligence-2017", "Workshop on Artificial Intelligence: The opportunity and "
        "challenges", "Workshop", "2017-02-01", precision="month",
        desc="Experts discussed the current state of AI, its opportunities and challenges.",
        body="<p>Experts discussed the current state of AI, its opportunities and challenges.</p>"),
    _ev("seminar-on-iot-and-smart-cities", "Seminar on IoT and Smart Cities", "Seminar", "2017-03-01",
        precision="month", desc="Eminent speakers on IoT and Smart Cities; proceedings launched as a KITE video.",
        body="<p>Eminent speakers on IoT and Smart Cities. The proceedings were launched as a KITE video.</p>"),
    _ev("panel-discussion-on-blockchain", "Panel discussion on Blockchain", "Panel discussion", "2018-01-19",
        desc="With professionals from Wipro and successful start-ups.",
        body="<p>With professionals from Wipro and successful start-ups. The discussion helped students understand "
             "blockchain as an \"enabling\" technology.</p>"),
    _ev("lecture-by-kaliya-young", "Lecture by Kaliya Young", "Talk", "2019-03-05",
        desc="Kaliya Young, known as \"Identity Woman\", on domains of identity and decentralized identity "
             "technology standards.",
        body="<p>Kaliya Young, known as \"Identity Woman\", is an adjunct professor at Merritt College studying "
             "Aadhaar. Domains of Identity and Decentralized Identity technology standards were discussed.</p>"),
    _ev("panel-discussion-on-ai-and-governance", "Ethics in AI Talk Series: A Conversation on Information "
        "Regulation, Artificial Intelligence, and Governance", "Panel discussion", "2021-07-08",
        venue="Online · with the Centre for Law and Policy Research (CLPR)",
        desc="Prof. Rahul De' presented the AI and Ethics project with his doctoral student Sai Dattathrani.",
        body="<p>CSITM and the Centre for Law and Policy Research (CLPR) hosted the webinar 'Ethics in AI Talk "
             "Series: A Conversation on Information Regulation, Artificial Intelligence, and Governance'.</p>"
             "<p>Prof. Rahul De' (IS Area) presented the AI and Ethics project with his doctoral student Sai "
             "Dattathrani. Other panellists: Prof. Sudhir Krishnaswamy (CLPR), Santhosh (Secretary to the Govt of "
             "Tamil Nadu) and Emilie Pradichit (Manushya Foundation, Thailand).</p>"),
    _ev("is-seminar-eco-driving", "Encouraging Eco-Driving with Post-Trip Visualized Storytelling: An "
        "Experiment Combining Eye-Tracking and a Driving Simulator", "Seminar", "2023-03-07",
        venue="Hybrid · Speaker: Prof. Ben Choi (Nanyang Technological University)",
        desc="IS research seminar by Prof. Ben Choi, Nanyang Technological University, Singapore.",
        body="<p>IS research seminar by Prof. Ben Choi (Nanyang Technological University, Singapore). Hybrid "
             "event.</p>"),
    _ev("is-seminar-digital-citizen-science", "Mitigating Information Quality Tensions in Digital Citizen "
        "Science: An Action Design Research Approach", "Seminar", "2023-08-03",
        venue="Hybrid · Speaker: Prof. Sandeep Mysore Seshadrinath (UNSW Business School)",
        desc="Design principles for Digital Citizen Science Platforms, formulated with an environmental "
             "non-profit.",
        body="<p>IS research seminar by Prof. Sandeep Mysore Seshadrinath (UNSW Business School, Sydney). Design "
             "principles for Digital Citizen Science Platforms were formulated with an environmental non-profit. "
             "Hybrid event.</p>"),
    _ev("seminar-the-consciousness-code", "The Consciousness Code: Deciphering AI's potential for "
        "Self-Awareness", "Seminar", "2023-08-25", venue="Speaker: Mr. Suresh Ramaswamy",
        desc="Explored whether consciousness can arise from neural networks.",
        body="<p>Speaker: Mr. Suresh Ramaswamy, author of 'Just Be: Transform Your Life and Live as Infinity'. The "
             "seminar explored whether consciousness can arise from neural networks.</p>"),
    _ev("seminar-anticoagulant-prescription-telemedicine", "Anticoagulant Prescription Patterns in "
        "Telemedicine vs. In-Person Visits for Atrial Fibrillation: Evidence from a US Teaching Hospital System",
        "Seminar", "2023-12-07", venue="Hybrid · Speaker: Dr. Rahul Telang (Carnegie Mellon University)",
        desc="Seminar by Dr. Rahul Telang, Heinz College, Carnegie Mellon University.",
        body="<p>Speaker: Dr. Rahul Telang (Heinz College, Carnegie Mellon University). Hybrid event.</p>"),
    _ev("is-seminar-cognitive-chasms", "Cognitive Chasms: A Grounded Theory of GenAI Adoption", "Seminar",
        "2024-12-01", precision="month", venue="Hybrid · Speaker: Dr. Tathagat Varma",
        desc="Dr. Tathagat Varma proposed the Theory of Cognitive Chasms.",
        body="<p>IS research seminar by Dr. Tathagat Varma (C-level software executive and entrepreneur), held "
             "on campus in hybrid mode. He proposed the Theory of Cognitive Chasms; the seminar was very well "
             "received.</p>"),

    # ---------------- 6. research support ----------------
    _ev("joint-workshop-on-research-paper-development", "Joint Workshop on Research Paper Development",
        "Workshop", "2020-03-01", precision="month", venue="Virtual · with IIIT Bangalore",
        desc="For PhD students, leading up to ICIS 2020, with papers reviewed by an international community of "
             "scholars.",
        body="<p>Held by CSITM (IIMB) and IIIT Bangalore for PhD students, leading up to ICIS 2020. Papers were "
             "reviewed by an international community of scholars. Virtual.</p>"),
    _ev("is-seminar-technology-in-low-resource-settings", "Technology in Low-resource Settings: Lessons "
        "Learnt", "Seminar", "2022-07-01", precision="month",
        venue="Hybrid · Speaker: Dr. Vivek Seshadri (Microsoft Research India)",
        desc="Dr. Vivek Seshadri of Microsoft Research India described \"Karya\".",
        body="<p>IS research seminar by Dr. Vivek Seshadri (Microsoft Research India), who described \"Karya\". "
             "Hybrid; 15+ in person and 50+ online.</p>"),
    _ev("seminar-follow-your-heart-or-listen-to-users", "Follow Your Heart or Listen to Users? The Case of "
        "Mobile App Design", "Seminar", "2022-11-01", precision="month",
        venue="Hybrid · Speaker: Prof. Aditya Karanam (National University of Singapore)",
        desc="User reviews as a source of ideas for new features, with a deep learning model to extract "
             "suggested features.",
        body="<p>Research seminar by Prof. Aditya Karanam (National University of Singapore). The study looked at "
             "user reviews as a source of ideas for new features and proposed a deep learning model to extract "
             "suggested features. Hybrid.</p>"),
    _ev("seminar-cryptocurrency-price-determinants", "Cryptocurrency Price Determinants and Price Efficiency",
        "Seminar", "2023-01-01", precision="month",
        venue="Hybrid · Speaker: Prof. Praveen Pathak (University of Florida)",
        desc="Hosted jointly by R&P, CSITM and the Centre for Capital Markets and Risk Management.",
        body="<p>Hosted jointly by R&amp;P, CSITM and the Centre for Capital Markets and Risk Management. Speaker: "
             "Prof. Praveen Pathak (University of Florida). Hybrid; nearly 80 attendees.</p>"),
    _ev("is-seminar-responsible-news-dissemination", "Responsible News Dissemination and Echo Chambers: Impact "
        "of Personality Type and Ideology on Echo-Chamber Driven Misinformation", "Seminar", "2023-12-14",
        venue="Hybrid · Speaker: Dr. Ashish Kumar Jha (Trinity College Dublin)",
        desc="IS research seminar by Dr. Ashish Kumar Jha, Trinity College Dublin.",
        body="<p>IS research seminar by Dr. Ashish Kumar Jha (Trinity College Dublin). Hybrid.</p>"),
    _ev("seminar-conducting-impactful-research", "Thoughts on conducting and disseminating impactful research",
        "Seminar", "2023-12-18", venue="Hybrid · Speaker: Prof. Maung K. Sein (Kristiania University College)",
        desc="On Design Science Research (DSR) and Action Design Research (ADR).",
        body="<p>Research seminar by Prof. Maung K. Sein (Kristiania University College, Norway) on Design Science "
             "Research (DSR) and Action Design Research (ADR). Hybrid.</p>"),
    _ev("seminar-delaying-informed-consent", "Delaying Informed Consent: An Empirical Investigation of Mobile "
        "Apps' Upgrade Decisions", "Seminar", "2024-02-29", venue="Hybrid · Speaker: Dr. Raveesh Mayya (NYU Stern)",
        desc="Research seminar by Dr. Raveesh Mayya, NYU Stern.",
        body="<p>Research seminar by Dr. Raveesh Mayya (NYU Stern). Hybrid.</p>"),
    _ev("panel-digital-dialects", "Digital Dialects: Large Language Models and Societal Linguistic Evolution",
        "Panel discussion", "2024-03-21",
        desc="Panel with Dr. Abhishek Borah (INSEAD), Dr. Josephine Lukito (UT Austin) and Dr. Koustuv Saha "
             "(UIUC).",
        body="<p>Panel: Dr. Abhishek Borah (INSEAD); Dr. Josephine ('Jo') Lukito (UT Austin); Dr. Koustuv Saha "
             "(UIUC). Moderator: Shivam Srivastava (Research Associate, IIMB).</p>"),
    _ev("panel-promises-and-perils-of-ai", "Promises & Perils of AI: Mitigating Bias, Exploring Opportunities "
        "and Achieving Fairness", "Panel discussion", "2024-04-30",
        venue="With the Mizuho India Japan Study Centre (MIJSC)",
        desc="Panel with researchers from Minnesota, Columbia, UPenn and USC.",
        body="<p>Held by CSITM and the Mizuho India Japan Study Centre (MIJSC).</p>"
             "<p>Panel: Dr. Jaideep Srivastava (University of Minnesota); Dr. Vishal Misra (Columbia); Dr. Sharath "
             "Chandra (UPenn); Dr. Nikhil Malik (USC). Moderator: Mr. Saideep Ratnam (COO, MIJSC).</p>"),
    _ev("panel-research-and-election-strategies", "Shaping Research and Election Strategies through AI and Data "
        "Analytics", "Panel discussion", "2024-08-01", precision="month",
        desc="Panel with researchers from UT Austin, Carnegie Mellon and NUS.",
        body="<p>Panel: Dr. Christopher Wlezien (UT Austin); Dr. Ananya Sen (Carnegie Mellon, Heinz College); Dr. "
             "Connor T. Jerzak (UT Austin); Dr. Kokil Jaidka (NUS). Moderator: Shivam Srivastava.</p>"),
    _ev("panel-the-invisible-hand-of-ai", "The Invisible Hand of AI: Reshaping Online Search, Advertising, "
        "Market Research, and Consumer Behaviour", "Panel discussion", "2025-02-01", precision="month",
        desc="Panel with researchers from Carnegie Mellon, Columbia, Chicago Booth and Stanford GSB.",
        body="<p>Panel: Dr. Minkyung Kim (Carnegie Mellon, Tepper); Dr. George Zhida Gui (Columbia); Dr. Giovanni "
             "Compiani (Chicago Booth); Dr. Samuel Goldberg (Stanford GSB). Moderator: Shivam Srivastava.</p>"),
    _ev("panel-ai-and-ml-in-digital-platforms", "Using AI and ML to Address Challenges in Digital Platforms: "
        "Insights from India and Worldwide", "Panel discussion", "2025-03-01", precision="month",
        desc="Panel with researchers from Dartmouth, Wisconsin, Columbia and HEC Paris.",
        body="<p>Panel: Dr. Sharmistha Sikdar (Tuck, Dartmouth); Dr. Yi Liu (Wisconsin); Dr. Dante Donati "
             "(Columbia); Dr. Klaus Miller (HEC Paris). Moderator: Shivam Srivastava.</p>"),
    _ev("panel-the-semantics-of-meaning", "The Semantics of Meaning: Exploring NLP's Capacity to Interpret "
        "Nuances Across Emotional, Cultural, and Economic Contexts", "Panel discussion", "2025-05-01",
        precision="month",
        desc="Panel with researchers from Microsoft Research India, Carnegie Mellon, Wisconsin and Dartmouth.",
        body="<p>Panel: Dr. Sunayana Sitaram (Microsoft Research India); Dr. Nupoor Ranade (Carnegie Mellon); Dr. "
             "Ishita Chakraborty (Wisconsin); Dr. Nikhil Singh (Dartmouth). Moderator: Shivam Srivastava.</p>"),

    # ---------------- Prof. H. Raghav Rao ----------------
    _ev("raghav-rao-beyond-cybersecurity", "Beyond Cybersecurity – Behavioural Approaches to Information "
        "Assurance", "Seminar", "2022-07-18", "2022-07-19",
        venue="Hybrid · Speaker: Prof. H. Raghav Rao (University of Texas at San Antonio)",
        desc="A two-day hybrid seminar by Prof. H. Raghav Rao, including a session on publishing in top journals.",
        body="<p>A two-day hybrid seminar by Prof. H. Raghav Rao (AT&amp;T Distinguished Chair in Infrastructure "
             "Assurance and Security, University of Texas at San Antonio):</p>" + _ul([
                 "Beyond Cybersecurity – Behavioural Approaches to Information Assurance",
                 "Preparing for Publishing in Top Journals – Some Thoughts focussed on young researchers",
             ])),
    _ev("raghav-rao-behavioral-infosec-research", "Behavioral Infosec Research – From Trust to Inclusion",
        "Seminar", "2023-06-30", venue="Hybrid · Speaker: Prof. H. Raghav Rao (University of Texas at San Antonio)",
        desc="Hybrid seminar by Prof. H. Raghav Rao.",
        body="<p>Hybrid seminar by Prof. H. Raghav Rao (AT&amp;T Distinguished Chair in Infrastructure Assurance "
             "and Security, University of Texas at San Antonio).</p>"),
    _ev("raghav-rao-social-media-emergency-management", "Social Media Communication by Emergency Management "
        "Authorities During Three Natural Disasters: Did It Matter to The Public?", "Seminar", "2024-06-21",
        venue="Speaker: Prof. H. Raghav Rao (University of Texas at San Antonio)",
        desc="IS Research Seminar on Hurricane Florence, Hurricane Nicole and Texas Winter Storm Uri, plus a "
             "session on academic writing.",
        body="<p>IS Research Seminar by Prof. H. Raghav Rao, covering emergency management communication during "
             "Hurricane Florence, Hurricane Nicole and Texas Winter Storm Uri, followed by a session on 'Academic "
             "Writing and Research Impact'.</p>"),

    # ---------------- Top IS Publications from India ----------------
    _ev("top-is-publications-from-india-1", "Top IS Publications from India: Why do people use mobile payment "
        "technologies?", "Webinar", "2021-09-01", precision="month",
        venue="Online · Speaker: Prof. Abhipsa Pal (IIM Kozhikode)",
        desc="1st webinar in the series: Prof. Abhipsa Pal on her Research Policy (FT50) paper.",
        body="<p>The first webinar in the 'Top IS Publications from India' series. Prof. Abhipsa Pal (IIM "
             "Kozhikode; IIMB alumna) presented \"Why do people use mobile payment technologies and why would they "
             "continue? An examination and implications from India\" (Research Policy, FT50), and shared her "
             "publication journey and tips for success.</p>"),
    _ev("top-is-publications-from-india-2", "Top IS Publications from India: Temporal Effects of Repeated "
        "Recognition", "Webinar", "2021-11-01", precision="month",
        venue="Online · Speaker: Prof. Samadrita Bhattacharyya (IIM Udaipur)",
        desc="2nd webinar in the series: Prof. Samadrita Bhattacharyya on her JMIS (FT50) paper.",
        body="<p>The second webinar in the series. Prof. Samadrita Bhattacharyya (IIM Udaipur) presented "
             "\"Temporal Effects of Repeated Recognition and Lack of Recognition on Online Community "
             "Contributions\" (Journal of Management Information Systems, FT50).</p>"),
    _ev("top-is-publications-from-india-3", "Top IS Publications from India: Improving the governance of "
        "information technology", "Webinar", "2022-06-01", precision="month",
        venue="Online · Speaker: Prof. Neena Pandey (IIM Visakhapatnam)",
        desc="3rd webinar in the series: Prof. Neena Pandey on her Journal of Information Technology paper.",
        body="<p>The third webinar in the series. Prof. Neena Pandey (IIM Visakhapatnam; IIMB alumna) presented "
             "\"Improving the governance of information technology: Insights from the history of Internet "
             "governance\" (Journal of Information Technology).</p>"),

    # ---------------- Tech & Us ----------------
    _ev("tech-and-us-reluctant-technophiles", "Tech & Us: Reluctant Technophiles: India's Complicated "
        "Relationship with Technology", "Book talk", "2022-02-01", precision="month",
        venue="Online · Speaker: Prof. Rakesh Kumar (University of Illinois)",
        desc="Book-talk with Prof. Rakesh Kumar, whose book was named one of GQ's best Indian non-fiction books of "
             "2021.",
        body="<p>Speaker: Prof. Rakesh Kumar (Professor of Computer Engineering, University of Illinois). The book "
             "was named one of GQ's \"best Indian non-fiction books of 2021\". The talk discussed its key themes, "
             "attitudes towards technology, challenges and focus areas.</p>"),
]

# ---------------- Rendezvous with Information System Researchers (2020) ----------------
_RENDEZVOUS = [
    ("Theory Building", "Prof. Andrew Burton-Jones", "University of Queensland", "2020-06-16"),
    ("Retroduction in the Critical Realist approach", "Prof. Chrisanthi Avgerou", "LSE", "2020-06-23"),
    ("Qualitative Comparative Analysis", "Prof. M N Ravishankar", "Loughborough University", "2020-06-30"),
    ("Heterogenous Data", "Prof. Sudha Ram", "University of Arizona", "2020-07-07"),
    ("Econometric Modelling", "Prof. Anjana Susarla", "Michigan State University", "2020-07-14"),
    ("Publishing in top IS journals", "Prof. Shirish C. Srivastava", "HEC Paris", "2020-07-21"),
    ("Experimental Methods in IS Research", "Prof. Ryan Wright", "University of Virginia", "2020-07-28"),
    ("Survey-based Empirical Research", "Prof. Tejaswini Herath", "Brock University", "2020-08-04"),
    ("Design Science Research", "Prof. Thomas Widjaja", "University of Passau", "2020-08-11"),
    ("Ethnography in IS Research", "Prof. Janaki Srinivasan", "IIIT Bangalore", "2020-08-18"),
    ("Agent-Based Simulation in IS research", "Prof. Balaji Padmanabhan", "University of South Florida",
     "2020-08-27"),
]
for _n, (_topic, _who, _org, _d) in enumerate(_RENDEZVOUS, 1):
    EVENTS.append(_ev(f"rendezvous-with-is-researchers-{_n}", f"Rendezvous with IS Researchers: {_topic}",
                      "Webinar", _d, venue=f"Online · with INAIS · Speaker: {_who} ({_org})",
                      desc=f"Research-method webinar {_n} of 12, with {_who}, {_org}.",
                      body=f"<p>Webinar {_n} of 12 in the series 'Rendezvous with Information System Researchers', "
                           f"held by CSITM and the India Chapter of the Association for Information Systems "
                           f"(INAIS).</p><p>Topic: {_topic}. Speaker: {_who}, {_org}.</p>"))
EVENTS.append(_ev("rendezvous-with-is-researchers-12", "Rendezvous with IS Researchers: Who are we doing "
                  "research for, and the Future of IS research", "Webinar", "2020-09-02",
                  venue="Online · with INAIS · Panel: Prof. Robert Davison and Prof. Richard Watson",
                  desc="Closing panel of the 12-webinar series, with Prof. Robert Davison (City University of Hong "
                       "Kong) and Prof. Richard Watson (University of Georgia).",
                  body="<p>The closing panel of the series 'Rendezvous with Information System Researchers', held by "
                       "CSITM and INAIS. Panellists: Prof. Robert Davison (City University of Hong Kong) and Prof. "
                       "Richard Watson (University of Georgia).</p>"))

# ---------------- Being Future Ready: masterclass series ----------------
_MASTERCLASS = [
    ("Design & Systems Thinking for Digital Transformation",
     "Dr. Sumit Chowdhury", "global thought leader / CXO, Asset Performance Management", "2022-10-20",
     "Design thinking plus systems thinking as tools for digital transformation."),
    ("Architecting population scale solutions",
     "Dr. Pramod Varma", "Chief Architect of Aadhaar and India Stack layers", "2022-11-17",
     "India Stack (identity, payments, credentialing data) enabled leapfrogging in social welfare and financial "
     "inclusion."),
    ("New and Emerging Technologies in Governance",
     "Mr. R. Chandrashekhar", "Chairman, Centre for The Digital Future; former Chairman, Telecom Commission",
     "2023-01-12", "How to use emerging technologies in government: resources, scope and RFPs."),
    ("India Stack and Open Networks – why they matter!",
     "Mr. Sharad Sharma", "Co-founder, iSPIRT Foundation", "2023-02-16",
     "Open Networks, DPI as the \"3rd Wave of Public Infrastructure\", and public-tech / private innovation."),
    ("Doing Transformational projects in Government",
     "Mr. Nandan Nilekani", "Co-Founder and Chairman of Infosys, EkStep; Co-Chair, G20 Task Force on DPI",
     "2023-03-30",
     "Defining a vision, building a team, getting approval and consensus, and dealing with detractors and "
     "political changes."),
    ("Implementing large e-gov projects and learnings from Bhoomi / Kutumba",
     "Mr. Rajeev Chawla", "Strategic Advisor and Chief Knowledge Officer, Ministry of Agriculture; Addl. Chief "
     "Secretary e-Governance, Karnataka", "2023-04-27",
     "Bhoomi / Kutumba, a dynamic self-updating registry of about 1.75 crore families and 5.5 crore citizens of "
     "Karnataka."),
    ("Generative AI for digital transformation in the government",
     "Mr. Eshwar Belani", "Partner, SAI Group / Symphony AI", "2023-06-01",
     "Practical applications of generative AI and language models in governance."),
    ("Enhancing Citizen Access: The Imperative of Digital Platforms and Online Services",
     "Prof. S. Sadagopan", "Chairman BoG, IIITDM-Kancheepuram; former Director, IIITB", "2023-06-15",
     "The evolution of digital platforms and e-governance: banking, taxation, land registry, railway "
     "reservations and CoWIN."),
    ("Navigating Cybersecurity Challenges in the Era of Digital Transformation",
     "Dr. Gulshan Rai", "Distinguished Fellow, ORF; former CISO, PMO", "2023-07-20",
     "Cybersecurity, national cyber-law policy and internet governance."),
    ("Application of Generative AI for making government future ready",
     "Mr. Saurabh Kumar Karn", "Lead Scientist, OpenNyAI; co-creator of Jugalbandi.ai", "2023-08-31",
     "Practical applications of generative AI and language models in governance."),
    ("Being Ready for the Future of E-commerce",
     "Mr. T. Koshy", "MD & CEO, ONDC; IIMB alumnus", "2023-10-19",
     "Democratising digital commerce through ONDC and digital public infrastructure."),
    ("Being ready for the future of healthcare",
     "Mr. J. Satyanarayana", "Chief Advisor, C4IR, World Economic Forum; former Chairman, UIDAI", "2023-11-30",
     "The global healthcare landscape, the National Digital Health Blueprint, and emerging technologies in "
     "healthcare and cancer care."),
    ("How can innovations in Digital Transformation flow across boundaries?",
     "Mr. Shankar Maruwada", "CEO and Co-Founder, EkStep", "2024-01-18",
     "Barriers to innovation and people-centric use cases."),
    ("Making Intelligent Use of Intelligent Technology",
     "Prof. Soumitra Dutta", "Peter Moores Dean, Saïd Business School, University of Oxford", "2024-02-08",
     "The impacts of AI, especially in large emerging countries such as India."),
]
for _n, (_topic, _who, _role, _d, _take) in enumerate(_MASTERCLASS, 1):
    EVENTS.append(_ev(f"being-future-ready-masterclass-{_n}", f"Being Future Ready #{_n}: {_topic}",
                      "Masterclass", _d, venue=f"Online · Speaker: {_who}",
                      desc=f"Masterclass {_n} of the 'Being Future Ready' series for GoI and State government "
                           f"policymakers, with {_who}.",
                      body="<p>Part of the masterclass webinar series 'Being Future Ready' for Government of India "
                           "and State government policymakers, run by CSITM with the Wadhwani Institute of "
                           "Technology and Policy (WITP) and Karmayogi Bharat / Digital India. The webinars were "
                           "also live streamed.</p>"
                           f"<p>Speaker: {_who.replace('&', '&amp;')} ({_role.replace('&', '&amp;')}).</p>"
                           f"<h3>Key takeaway</h3><p>{_take}</p>",
                      links=[{"label": "Wadhwani Institute of Technology and Policy",
                              "url": "https://witp.wfglobal.org"}]))

# The 8th summit was already in the site's default content; this fills in its details.
SPM8_UPDATE = {
    "description": "Theme: 'Building a Product Nation: Agile, AI-Driven and Accountable'.",
    "body": "<p>The Centre for Software and IT Management at IIMB co-hosted the 8th India Software Product "
            "Management Summit with ISPMA on 20–22 February 2026. Subject matter experts gathered for "
            "deliberations on the theme 'Building a Product Nation: Agile, AI-Driven and Accountable'.</p>"
            "<p>The Student Case Competition saw presentations from students of UC Berkeley, IIM Sambalpur, Hari "
            "Shankar Singhania School of Business (HSB) and IIM Bangalore.</p>",
    "links": [{"label": "Summit report on IIMB", "url": IIMB + "/8th-india-software-product-management-summit-2026"}],
}

# =====================================================================
# Research items
# =====================================================================
def _r(slug, title, category, authors="", year="", summary="", body="", links=None, month=""):
    date, precision = "", "day"
    if year:
        date, precision = (f"{year}-{month}-01", "month") if month else (f"{year}-01-01", "year")
    return {"id": _id("r:" + slug), "slug": slug, "title": title, "category": category, "date": date,
            "date_precision": precision, "authors": authors, "summary": summary, "body": body, "image": "",
            "images": [], "links": links or [], "featured": False}


def _cite(text: str) -> str:
    return f"<h3>Citation</h3><p>{text}</p>"


RESEARCH = [
    # ---------------- study / consultation reports ----------------
    _r("user-level-security-issues-in-mobile-payments", "User-Level Security Issues in Mobile Payments",
       "Report", "Abhipsa Pal, Sai Dattathrani and R. De'", "2017",
       "A report on user issues and the risks associated with Indian mobile phone-based payment systems.",
       _cite("Pal, Abhipsa, Dattathrani, Sai and De', R. 'User-Level Security Issues in Mobile Payments', 2017.") +
       "<p>Related project: " + _a("/research/security-in-mobile-payments", "Security in Mobile Payments: A Report "
                                   "on User Issues") + ".</p>"),
    _r("open-source-vendor-evaluation-framework", "Open-source vendor evaluation framework", "Report",
       "Sai Dattathrani and R. De'", "2016",
       "A framework for the evaluation of open-source vendors in India.",
       _cite("Dattathrani, Sai and De', R. 'Open-source vendor evaluation framework', 2016.") +
       "<p>Related project: " + _a("/research/research-on-open-source-vendor-evaluation",
                                   "Research on open-source vendor evaluation") + ".</p>"),
    _r("market-research-consultation-report-agricultural-supply-chain", "Market Research Consultation Report "
       "for Agricultural Supply Chain Performance Monitoring Tool", "Report", "Sai Dattathrani", "2016",
       "A final report on tool recommendation along with market outlook.",
       _cite("Dattathrani, Sai. 'Market Research Consultation Report for Agricultural Supply Chain Performance "
             "Monitoring Tool', 2016.") +
       "<p>Related project: " + _a("/research/agricultural-supply-chain-performance-monitoring-tool",
                                   "Market research for an Agricultural Supply Chain Performance Monitoring Tool")
       + ".</p>"),

    # ---------------- research papers ----------------
    _r("open-source-reuse-and-strategic-imperatives", "Open-Source Reuse and Strategic Imperatives",
       "Publication", "R.A. Rao and R. De'", "2013",
       "Book chapter in 'Finding Source Code on the Web for Remix and Reuse' (Springer).",
       _cite("Rao, R.A. and De', R. 'Open-Source Reuse and Strategic Imperatives', in Sim, S.E. and "
             "Gallardo-Valencia, R.E. (eds) Finding Source Code on the Web for Remix and Reuse, Springer, "
             "pp. 187-204, 2013.")),
    _r("importance-of-development-context-in-ict4d-projects", "Importance of development context in ICT4D "
       "projects: A study of computerization of land records in India", "Publication", "Prakash and De", "2007",
       "Published in Information Technology & People (Emerald Insight), vol 20, issue 3.",
       _cite("Prakash and De (2007) 'Importance of development context in ICT4D projects: A study of "
             "computerization of land records in India', Emerald Insight / Information Technology &amp; People, "
             "vol 20, issue 3.")),
    _r("software-for-manufacturing-cell-formation", "Software for manufacturing cell formation: Issues and "
       "Experiences", "Publication", "B. Mahadevan and G. Srinivasan", "2003",
       "Presented at the GT/CM World Symposium, Columbus, OH, July 2003.",
       _cite("Mahadevan, B. and Srinivasan, G. (2003). 'Software for manufacturing cell formation: Issues and "
             "Experiences', GT/CM World Symposium, July 28-30, 2003, Columbus, OH.")),
    _r("creating-organizational-culture-for-knowledge-management", "Creating Organizational Culture for "
       "Knowledge Management", "Publication", "Prof. N.M. Agrawal", "2001", "Published in IIMB Review.",
       _cite("Prof. N.M. Agrawal (2001) - Creating Organizational Culture for Knowledge Management, IIMB "
             "Review.")),
    _r("developing-human-capital-indian-it-industry", "Developing Human Capital for Sustaining Growth of Indian "
       "IT Industry", "Publication", "Prof. N.M. Agrawal and Prof. M.R. Rao", "2002", "AHRD Conference Book.",
       _cite("Prof. N.M. Agrawal and Prof. M.R. Rao (2002) - Developing Human Capital for Sustaining Growth of "
             "Indian IT Industry, AHRD Conference Book.")),
    _r("human-resource-issues-indian-software-industry", "Human resource issues: challenges and strategies in "
       "the Indian software industry", "Publication", "Prof. N.M. Agrawal and Mohan Thite", "2003",
       "Published in the International Journal of Human Resource Management and Development.",
       _cite("Prof. N.M. Agrawal and Mohan Thite (2003) - Human resource issues: challenges and strategies in the "
             "Indian software industry, International Journal of Human Resource Management and Development.")),
    _r("soft-skills-in-software-project-leaders", "Nature and Importance of Soft Skills in Software Project "
       "Leaders", "Publication", "Prof. N.M. Agrawal and Prof. Mohan Thite", "2006",
       "Published in Asia Pacific Management Review 11(2).",
       _cite("Prof. N.M. Agrawal and Prof. Mohan Thite (2006) - Nature and Importance of Soft Skills in Software "
             "Project Leaders, Asia Pacific Management Review (2006) 11(2), 405-413.")),
    _r("managing-growth-hrm-challenges-indian-software-industry", "Managing growth: Human resource management "
       "challenges facing the Indian software industry", "Publication",
       "Prof. N.M. Agrawal, Prof. Naresh Khatri and Prof. R. Srinivasan", "2011",
       "Published in the Journal of World Business, Volume 47, Issue 2.",
       _cite("Prof. N.M. Agrawal, Prof. Naresh Khatri and Prof. R. Srinivasan (2011) - Managing growth: Human "
             "resource management challenges facing the Indian software industry, Journal of World Business, "
             "Volume 47, Issue 2, April 2012, Pages 159-166.")),
    _r("strategy-next-phase-of-growth-indian-it-industry", "Strategy to usher in the next phase of growth in the "
       "Indian IT industry", "Publication", "Prof. N.M. Agrawal, Rajesh Pandit and Divya Menon", "2012",
       "Published in IIMB Management Review, Volume 24, Issue 3.",
       _cite("Prof. N.M. Agrawal, Rajesh Pandit and Divya Menon (2012) - Strategy to usher in the next phase of "
             "growth in the Indian IT industry, IIMB Management Review, Volume 24, Issue 3, September 2012, Pages "
             "164-179.")),
    _r("education-and-employability-indian-it-ites", "Education and Employability: Learning from the Indian "
       "IT/ITES Industry", "Publication", "Prof. N.M. Agrawal, Prof. M.R. Rao and Sudheesh Venkatesh", "2014",
       "Book chapter in a book published by Cologne University, Germany.",
       _cite("Prof. N.M. Agrawal, Prof. M.R. Rao and Sudheesh Venkatesh (2014) - Education and Employability: "
             "Learning from the Indian IT/ITES Industry, Book Chapter in the book published by Cologne University, "
             "Germany.")),
    _r("career-decisions-of-married-indian-it-female-expatriates", "Career decisions of married Indian IT "
       "female expatriates", "Publication", "Prof. N.M. Agrawal, Prof. Dhara Shah and Prof. Mirriam Moeller",
       "2020", "Published in the Journal of Global Mobility, Vol. 7 No. 4.",
       _cite("Prof. N.M. Agrawal, Prof. Dhara Shah and Prof. Mirriam Moeller (2020) - Career decisions of married "
             "Indian IT female expatriates, Journal of Global Mobility, Vol. 7 No. 4, 2019, Pages 395-418.")),
    _r("idea-co-creation-on-social-media-platforms", "Idea Co-creation on Social Media Platforms: Towards a "
       "Theory of Social Ideation", "Publication",
       "Prof. N.M. Agrawal, Pratyush Bharati, Kui Du and Abhijit Chaudhury", "2021",
       "Published in The Data Base for Advances in Information Systems.",
       _cite("Prof. N.M. Agrawal, Pratyush Bharati, Kui Du, Abhijit Chaudhury (2021) - Idea Co-creation on Social "
             "Media Platforms: Towards a Theory of Social Ideation, The Data Base for Advances in Information "
             "Systems.")),

    # ---------------- completed research projects ----------------
    _r("openworld", "Openworld: open-source e-learning environments", "Project", "Prof. Shankar Venkatagiri",
       summary="A study of open-source e-learning environments that can be integrated to enhance the learning "
               "portal at IIMB and make it replicable.",
       body="<p>Openworld is a study of open-source e-learning environments that can be integrated to enhance the "
            "learning portal at IIMB and make it replicable.</p>"),
    _r("boundary-spanners-and-client-vendor-relationships", "Boundary Spanners and Client Vendor Relationships "
       "in IT Outsourcing: A Social Capital Perspective", "Project", "Prof. Raghunath",
       summary="Client-vendor relationships in IT outsourcing, seen from a social capital perspective.",
       body="<p>A completed CSITM research project by Prof. Raghunath on boundary spanners and client-vendor "
            "relationships in IT outsourcing, from a social capital perspective.</p>"),
    _r("social-media-big-data-and-innovation", "Social Media, Big Data and Innovation", "Project",
       "Prof. Raghunath", summary="A completed CSITM research project on social media, big data and innovation.",
       body="<p>A completed CSITM research project by Prof. Raghunath on social media, big data and "
            "innovation.</p>"),
    _r("business-models-and-strategies-for-cloud-computing", "Business Models and Strategies for Cloud "
       "Computing", "Project", "Prof. Raghunath",
       summary="A completed CSITM research project on business models and strategies for cloud computing.",
       body="<p>A completed CSITM research project by Prof. Raghunath on business models and strategies for cloud "
            "computing.</p>"),
    _r("agricultural-supply-chain-performance-monitoring-tool", "Market research for an Agricultural Supply "
       "Chain Performance Monitoring Tool", "Project", "Sai Dattathrani", "2016", month="09",
       summary="A final report on tool recommendation along with market outlook was submitted in September 2016.",
       body="<p>Market research consultation for an Agricultural Supply Chain Performance Monitoring Tool. A final "
            "report on tool recommendation along with market outlook was submitted in September 2016.</p>"
            "<p>Report: " + _a("/research/market-research-consultation-report-agricultural-supply-chain",
                               "Market Research Consultation Report") + ".</p>"),
    _r("research-on-open-source-vendor-evaluation", "Research on open-source vendor evaluation", "Project",
       "Completed in 2016–17",
       summary="Research to create a framework for the evaluation of open-source vendors in India.",
       body="<p>Research on open-source vendor evaluation to create a framework for evaluation of open-source "
            "vendors in India (completed in 2016-17).</p>"
            "<p>Report: " + _a("/research/open-source-vendor-evaluation-framework",
                               "Open-source vendor evaluation framework") + ".</p>"),
    _r("security-in-mobile-payments", "Security in Mobile Payments: A Report on User Issues", "Project",
       "Completed in 2016–17",
       summary="Focused on risks associated with Indian mobile phone-based payment systems.",
       body="<p>Security in Mobile Payments: A Report on User Issues, focusing on risks associated with Indian "
            "mobile phone-based payment systems (completed in 2016-17).</p>"
            "<p>Report: " + _a("/research/user-level-security-issues-in-mobile-payments",
                               "User-Level Security Issues in Mobile Payments") + ".</p>"),
    _r("changing-nature-of-alliances-and-partnerships", "Changing nature of Alliances and Partnerships with "
       "the changing IT business models", "Project", "Completed in 2016–17",
       summary="Launched after CSITM's 2016 panel discussion on the changing business model of IT companies.",
       body="<p>A study of the changing nature of alliances and partnerships with the changing IT business models "
            "(completed in 2016-17).</p>"
            "<p>The project was launched following CSITM's "
            + _a("/events/panel-on-changing-business-model-of-it-companies",
                 "panel discussion on the changing business model of IT companies") + " in August 2016.</p>"),

    # ---------------- working papers ----------------
    _r("determinants-of-management-control-software-industry", "Determinants of Management Control at "
       "Responsibility Centre Level: Software Industry as a Case", "Working paper", "Ramesh G and L S Murty",
       "2011", "IIMB working paper.",
       _cite("Ramesh G; L S Murty (2011) Working paper of IIMB titled 'Determinants of Management Control at "
             "Responsibility Centre Level: Software Industry as a Case'.")),
    _r("offshore-outsourcing-of-high-tech-jobs", "Offshore Outsourcing of High Tech Jobs: The View from India",
       "Working paper", "D. V. R. Seshadri and James A. Narus", "2004", "Working paper.",
       _cite("D. V. R. Seshadri, James A. Narus (2004), 'Offshore Outsourcing of High Tech Jobs: The View from "
             "India'.")),
    _r("managing-knowledge-workers-benchmarking-indian-it", "Managing Knowledge Workers: Benchmarking Indian IT "
       "Organization", "Working paper", "Prof. N.M. Agrawal", "1998", "Working paper.",
       _cite("Prof. N.M. Agrawal (1998) - Managing Knowledge Workers: Benchmarking Indian IT Organization.")),
]

"""Deney 2 için sentetik CV'ler ve beceri etiketleri.

Her CV tek bir hedef role yazıldı. `etiket` sözlüğü, o rolün ESCO zorunlu
öğelerinden CV'de KANITI OLANLARI ve kanıtın nasıl ifade edildiğini verir:
  acik     : ESCO'nun tercih edilen adı ya da alternatif adlarından biri metinde aynen geçiyor
  esanlam  : farklı bir terimle ya da somut bir araç/teknoloji adıyla anılıyor
  dolayli  : beceri adı geçmeden, yapılan iş anlatılarak kanıtlanıyor
Sözlükte olmayan öğeler EKSİK sayılır (beceri açığı).

Kişiler, kurumlar dışındaki her şey kurgusaldır; gerçek kişi bilgisi yoktur.
Etiketler CV yazılırken belirlendi; ekip tarafından gözden geçirilmelidir.
"""

CVLER = [
    # ------------------------------------------------------------ yazılım geliştirici
    {"id": "SD1", "rol": "software developer", "kume": "gelistirme", "metin": """
Junior Software Developer. B.Sc. in Computer Engineering, 2026.
Software intern at an accounting software company (Jun-Sep 2025): fixed reported bugs in the invoicing module and added regression tests for each fix. Wrote Java services for the accounting backend; every change went through Git pull requests and code review. Turned the product team's requirement documents into sprint tasks with acceptance criteria.
Project, library management app: built a quick clickable mockup in Figma to show the flow to classmates, then implemented it with Spring Boot. Applied the repository and factory patterns to keep the code testable. Wrote a README and an API reference so other students could run it.
Tools: Java, Python, IntelliJ IDEA, Git, JUnit, Spring Boot, PostgreSQL.""",
     "etiket": {"debug software": "esanlam", "computer programming": "esanlam",
                "tools for software configuration management": "esanlam",
                "interpret technical requirements": "dolayli", "develop software prototype": "esanlam",
                "use software design patterns": "esanlam", "provide technical documentation": "esanlam",
                "integrated development environment software": "esanlam", "use software libraries": "dolayli"}},

    {"id": "SD2", "rol": "software developer", "kume": "test", "metin": """
Software developer with two years of part-time experience while studying Software Engineering.
Backend developer at a logistics startup: designed REST services in C# and .NET, used Visual Studio with its debugger to step through failing requests, and reduced timeout errors by 40%. Led a four-person team for a warehouse tracking feature: planned milestones, tracked the budget of hours and reported progress to the CTO weekly.
Wrote scripts that move customer records from the old MySQL schema to the new PostgreSQL schema automatically on every release.
Met with warehouse managers to understand what they needed from the tracking screen and wrote those needs down as user stories.
Comfortable with Git, Docker, NuGet packages, and drawing UML diagrams in StarUML.""",
     "etiket": {"computer programming": "esanlam", "ICT debugging tools": "esanlam", "debug software": "dolayli",
                "project management": "dolayli", "develop automated migration methods": "dolayli",
                "identify customer requirements": "dolayli", "tools for software configuration management": "esanlam",
                "use software libraries": "esanlam", "utilise computer-aided software engineering tools": "esanlam",
                "integrated development environment software": "esanlam"}},

    {"id": "SD3", "rol": "software developer", "kume": "test", "metin": """
Recent graduate in Computer Science looking for a software developer role.
Research assistant in the university's embedded systems lab: carried out scientific research on energy-efficient scheduling, ran controlled experiments and co-authored a workshop paper.
Capstone project: drew flowcharts of the scheduling algorithm before coding it in C++, used an IDE (CLion) for development and the GDB debugger to trace memory errors.
Prepared technical documentation for the lab's sensor library and kept it under version control.
Courses: software engineering principles, operating systems, algorithms.
Languages: C, C++, Python. Tools: CLion, GDB, Valgrind, Git, LaTeX.""",
     "etiket": {"perform scientific research": "acik", "create flowchart diagram": "esanlam",
                "computer programming": "esanlam", "integrated development environment software": "acik",
                "ICT debugging tools": "esanlam", "debug software": "dolayli",
                "provide technical documentation": "acik",
                "tools for software configuration management": "esanlam",
                "engineering principles": "acik"}},

    {"id": "SD4", "rol": "software developer", "kume": "test", "metin": """
Full-stack developer, 1 year of experience.
Developer at a digital agency: analysed software specifications from clients and flagged missing non-functional requirements such as response time and security before work started. Defined technical requirements for two mobile apps and estimated the work.
Built prototypes in React Native to test ideas with users before committing to the full build.
Used design patterns like observer and MVVM across the codebase. Daily work in VS Code with Git, npm libraries and Jira.
Debugged production crashes with Sentry and Chrome DevTools.""",
     "etiket": {"analyse software specifications": "acik", "define technical requirements": "acik",
                "develop software prototype": "esanlam", "use software design patterns": "esanlam",
                "integrated development environment software": "esanlam",
                "tools for software configuration management": "esanlam", "use software libraries": "esanlam",
                "debug software": "esanlam", "ICT debugging tools": "esanlam", "computer programming": "dolayli"}},

    {"id": "SD5", "rol": "software developer", "kume": "test", "metin": """
Mechatronics graduate switching to software development.
Design engineer at an automotive supplier (2 years): prepared technical drawings of brackets and housings in SolidWorks and AutoCAD, followed the company's stage-gate engineering processes from concept to production, and managed an engineering project to redesign a cooling part, coordinating suppliers and the test lab.
Taught myself Python in the last year: wrote small automation scripts for test data and a Flask web app for tracking parts.
Strong background in mechanical engineering principles, tolerances and materials.""",
     "etiket": {"technical drawings": "acik", "use technical drawing software": "esanlam",
                "engineering processes": "acik", "manage engineering project": "acik",
                "computer programming": "dolayli", "engineering principles": "acik",
                "use software libraries": "esanlam"}},

    # ------------------------------------------------------------ web geliştirici
    {"id": "WD1", "rol": "web developer", "kume": "gelistirme", "metin": """
Front-end web developer, junior.
Freelance projects for three small businesses: built responsive websites with HTML, CSS and JavaScript from Figma designs provided by a designer. Used Tailwind and React. Kept code on GitHub.
Added a short survey to a bakery's ordering site and changed the checkout flow based on what customers said.
Wrote a setup guide for each client so they could update their own content.
Editor: VS Code. Comfortable with Chrome DevTools for fixing layout and script errors.""",
     "etiket": {"use markup languages": "esanlam", "style sheet languages": "acik", "web programming": "esanlam",
                "implement front-end website design": "dolayli", "use software libraries": "esanlam",
                "tools for software configuration management": "esanlam",
                "collect customer feedback on applications": "dolayli", "provide technical documentation": "esanlam",
                "integrated development environment software": "esanlam", "ICT debugging tools": "esanlam",
                "debug software": "dolayli", "computer programming": "esanlam"}},

    {"id": "WD2", "rol": "web developer", "kume": "test", "metin": """
Web developer (2 years) focused on accessible websites.
Implemented front-end website design for a university portal, following W3C standards and WCAG 2.1 so screen readers work on every page.
Wrote semantic HTML and SCSS, plus TypeScript components in Angular.
Translated the requirement concepts from the registrar's office into wireframes and visual mock-ups before development.
Took part in planning the portal's news section: who writes, who approves, and how articles are published and archived.
Tools: WebStorm, Git, npm.""",
     "etiket": {"implement front-end website design": "acik", "World Wide Web Consortium standards": "acik",
                "use markup languages": "esanlam", "style sheet languages": "esanlam", "web programming": "esanlam",
                "computer programming": "esanlam", "translate requirement concepts into visual design": "esanlam",
                "content development processes": "dolayli", "integrated development environment software": "esanlam",
                "tools for software configuration management": "esanlam", "use software libraries": "esanlam"}},

    {"id": "WD3", "rol": "web developer", "kume": "test", "metin": """
Computer Engineering student, 4th year, looking for a web developer internship.
Course project: an online quiz platform using PHP, MySQL and plain HTML forms. I found and fixed several bugs where scores were saved twice.
Hackathon: our team built a working prototype of a carpooling site in 24 hours; I did the Bootstrap-based interface.
I enjoy reading API documentation and RFCs to understand how things work.
Basic knowledge of Linux and Git.""",
     "etiket": {"web programming": "esanlam", "computer programming": "esanlam", "use markup languages": "esanlam",
                "debug software": "esanlam", "develop software prototype": "esanlam", "use software libraries": "esanlam",
                "interpret technical texts": "dolayli", "tools for software configuration management": "esanlam"}},

    {"id": "WD4", "rol": "web developer", "kume": "test", "metin": """
Senior-leaning web developer with 3 years in e-commerce.
Analysed software specifications for a new checkout and estimated effort for each story. Applied design patterns such as MVC and dependency injection in a Laravel codebase.
Collected customer feedback on applications through in-app ratings and session recordings, and prioritised fixes with the product owner.
Created flowchart diagrams of the payment flow for the compliance team.
Wrote technical documentation for our internal component library.
Stack: PHP, Laravel, Vue, Sass, MySQL, PhpStorm, Xdebug, GitLab.""",
     "etiket": {"analyse software specifications": "acik", "use software design patterns": "esanlam",
                "collect customer feedback on applications": "acik", "create flowchart diagram": "acik",
                "provide technical documentation": "esanlam", "web programming": "esanlam",
                "computer programming": "esanlam", "style sheet languages": "esanlam", "use software libraries": "esanlam",
                "integrated development environment software": "esanlam", "ICT debugging tools": "esanlam",
                "tools for software configuration management": "esanlam"}},

    {"id": "WD5", "rol": "web developer", "kume": "test", "metin": """
Graphic designer moving into web development.
Five years designing brand identities, posters and social media visuals in Adobe Illustrator and Photoshop.
Managed the content calendar for a magazine: commissioned writers, edited drafts and scheduled publication.
Completed an online course on building websites; made a personal portfolio site and published it with GitHub Pages.
Interested in user research and turning client briefs into clear visual concepts.""",
     "etiket": {"content development processes": "dolayli",
                "translate requirement concepts into visual design": "dolayli",
                "tools for software configuration management": "esanlam"}},

    # ------------------------------------------------------------ veri analisti
    {"id": "DA1", "rol": "data analyst", "kume": "gelistirme", "metin": """
Junior data analyst. B.Sc. in Industrial Engineering.
Intern at a retail chain: wrote SQL queries to pull weekly sales, cleaned missing and duplicate rows in Python with pandas, and built Power BI dashboards for store managers.
Ran a regression analysis to see which promotions increased basket size and presented the results with charts.
Checked incoming supplier files against rules for valid product codes and dates and reported errors back.
Coursework: statistics, probability, operations research.""",
     "etiket": {"query languages": "esanlam", "perform data cleansing": "dolayli", "business intelligence": "esanlam",
                "visual presentation techniques": "dolayli", "apply statistical analysis techniques": "dolayli",
                "statistics": "acik", "implement data quality processes": "dolayli",
                "execute analytical mathematical calculations": "dolayli", "interpret current data": "dolayli"}},

    {"id": "DA2", "rol": "data analyst", "kume": "test", "metin": """
Data analyst with 2 years of experience in a bank.
Performed data cleansing and normalised data from five branch systems into one customer table.
Defined data quality criteria with the risk team (completeness, timeliness, consistency) and set up automated checks that run every night.
Applied statistical analysis techniques such as hypothesis testing and logistic regression to churn data.
Handled confidential customer information under strict access rules and the national data protection law.
Tools: SQL Server, Python, Tableau, Excel.""",
     "etiket": {"perform data cleansing": "acik", "normalise data": "acik", "integrate ICT data": "dolayli",
                "define data quality criteria": "acik", "implement data quality processes": "dolayli",
                "establish data processes": "dolayli", "apply statistical analysis techniques": "acik",
                "statistics": "acik", "information confidentiality": "dolayli", "query languages": "esanlam",
                "visual presentation techniques": "esanlam", "business intelligence": "esanlam"}},

    {"id": "DA3", "rol": "data analyst", "kume": "test", "metin": """
Recent Statistics graduate.
Thesis: mined customer reviews from an online store, used text mining to extract product features and complaints, and grouped them into topics.
Worked with large clickstream logs on a Spark cluster in a summer school project.
Comfortable designing relational tables and drawing entity-relationship diagrams.
Skills: R, Python, scikit-learn, SQL, ggplot2, LaTeX.""",
     "etiket": {"perform data mining": "esanlam", "data mining": "esanlam", "unstructured data": "dolayli",
                "information extraction": "dolayli", "information categorisation": "dolayli", "analyse big data": "dolayli",
                "data models": "dolayli", "statistics": "acik", "query languages": "esanlam",
                "visual presentation techniques": "esanlam"}},

    {"id": "DA4", "rol": "data analyst", "kume": "test", "metin": """
Business analyst moving into data analysis.
Three years in a telecom company preparing monthly business intelligence reports for the sales director.
Designed the survey used to measure customer satisfaction, collected the responses and selected representative samples by region.
Managed the reporting data from collection to archiving and wrote documentation of every report's sources and definitions.
Presented findings with dashboards and infographics.
Tools: Excel, Qlik Sense, SQL basics.""",
     "etiket": {"business intelligence": "acik", "collect ICT data": "dolayli", "handle data samples": "dolayli",
                "manage data": "dolayli", "documentation types": "dolayli", "visual presentation techniques": "esanlam",
                "query languages": "esanlam", "interpret current data": "dolayli"}},

    {"id": "DA5", "rol": "data analyst", "kume": "test", "metin": """
Data analyst at a research institute (1 year).
Built SPARQL queries over the institute's linked open data and maintained the RDF vocabulary that describes datasets.
Organised datasets into a clear folder and metadata structure so researchers can find variables quickly.
Integrated survey data with administrative records using common identifiers.
Did the descriptive statistics and charts for two published reports.
Tools: Python, Apache Jena, SQL, matplotlib.""",
     "etiket": {"resource description framework query language": "acik", "query languages": "esanlam",
                "information structure": "dolayli", "integrate ICT data": "dolayli", "statistics": "acik",
                "visual presentation techniques": "esanlam", "data models": "dolayli"}},

    # ------------------------------------------------------------ sistem yöneticisi
    {"id": "SA1", "rol": "ICT system administrator", "kume": "gelistirme", "metin": """
IT support and system administration, 2 years.
Help desk at a university: answered staff tickets about email, VPN and printers, and wrote how-to guides for common problems.
Set up and maintained 40 Linux and Windows servers, applied patches every month and monitored them with Zabbix.
Configured nightly backups with Veeam and tested restores each quarter.
Wrote Bash and PowerShell scripts to create user accounts automatically.""",
     "etiket": {"support ICT system users": "dolayli", "provide technical documentation": "esanlam",
                "administer ICT system": "dolayli", "maintain ICT system": "dolayli",
                "manage changes in ICT system": "dolayli", "monitor system performance": "esanlam",
                "perform backups": "esanlam", "implement ICT recovery system": "dolayli",
                "ICT system programming": "acik"}},

    {"id": "SA2", "rol": "ICT system administrator", "kume": "test", "metin": """
System administrator at a manufacturing company (3 years).
Administered the ICT system for 300 users: Active Directory, file servers, VMware hosts and the network.
Built a disaster recovery plan and a secondary site; we restored the ERP within 2 hours during a real outage.
Troubleshot server and network problems, from failing disks to DNS errors.
Managed system security with firewalls, endpoint protection and regular access reviews.
Enforced the acceptable use policy and password rules for staff.""",
     "etiket": {"administer ICT system": "acik", "ICT infrastructure": "dolayli", "implement ICT recovery system": "acik",
                "solve ICT system problems": "esanlam", "hardware components": "dolayli",
                "manage system security": "acik", "apply ICT system usage policies": "dolayli",
                "apply system organisational policies": "dolayli", "organisational policies": "dolayli"}},

    {"id": "SA3", "rol": "ICT system administrator", "kume": "test", "metin": """
Computer Technology graduate looking for a junior sysadmin role.
Assembled and upgraded PCs and servers in the campus lab: installed CPUs, RAM, RAID controllers and power supplies.
Migrated the lab's old file share to a new NAS without losing data.
Planned test cases for the new lab image and checked each machine before the semester started.
Read vendor manuals and RFCs when configuring network equipment.
Home lab: Proxmox, pfSense, Ansible playbooks.""",
     "etiket": {"hardware components": "dolayli", "integrate system components": "dolayli",
                "migrate existing data": "dolayli", "manage system testing": "dolayli",
                "interpret technical texts": "dolayli", "ICT system programming": "esanlam",
                "ICT infrastructure": "dolayli"}},

    {"id": "SA4", "rol": "ICT system administrator", "kume": "test", "metin": """
IT specialist (2 years) in a hospital.
Gathered ICT system user requirements from clinical departments before rolling out a new appointment system and wrote the rollout documentation.
Managed changes in the ICT system through a change advisory board and kept the change log.
Performed backups of the patient record database and verified them weekly.
Supported users at the service desk and trained nurses on the new system.
Followed quality assurance methodologies based on ISO 9001 audits.""",
     "etiket": {"ICT system user requirements": "acik", "provide technical documentation": "esanlam",
                "manage changes in ICT system": "acik", "perform backups": "acik", "support ICT system users": "dolayli",
                "quality assurance methodologies": "acik"}},

    {"id": "SA5", "rol": "ICT system administrator", "kume": "test", "metin": """
Software developer interested in moving to operations.
Wrote Python and Go services and the deployment scripts that ship them to Kubernetes.
Watched dashboards in Grafana and Prometheus to catch slow endpoints and memory leaks.
Used open-source libraries and packaged our shared code as an internal library.
Fixed incidents on call, finding the root cause in logs and metrics.""",
     "etiket": {"ICT system programming": "acik", "monitor system performance": "dolayli",
                "software components libraries": "esanlam", "solve ICT system problems": "dolayli"}},
]

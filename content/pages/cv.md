---
aliases:
- /portfolio/cv
- /resume
author: joshuapsteele
categories: productivity
description: My curriculum vitae (CV) and resume
guid: https://joshuapsteele.com/?page_id=4007
showToc: true
title: CV
url: /cv/
---

_(For a brief profile of what I'm like and what makes me tick as a worker, [read this self-assessment](/what-color-is-my-parachute-the-flower-petal-exercise/). You can also view my profile on [LinkedIn](https://www.linkedin.com/in/joshuapsteele/).)_

* * *

## SUMMARY

Software engineer working on authorization and identity at Proofpoint, currently acting tech lead for a fine-grained authorization platform built on OpenFGA. Before software I spent about a decade in ministry, editing and teaching, which is where I learned to explain complicated things to the people who have to live with them.

* * *

## EXPERIENCE

### Software Engineer III - Proofpoint

- July 2025 - Present (Remote)
- Acting technical lead (since July 2026) for an enterprise fine-grained authorization platform built on OpenFGA, which is replacing a legacy coarse-grained authorization system across several product lines. I run standups, sprint planning, retros and demos, own the product-migration work, and report status and risk to engineering leadership.

AUTHORIZATION PLATFORM

- Built the shadow-comparison layer behind a shadow-then-cutover migration that moved a production product onto the new authorization service with no customer impact and about 5× lower latency than the legacy system.
- Built the core of a transactional-outbox relay (partition claiming across pods, heartbeats, Kinesis publishing) that keeps authorization data in sync with OpenFGA in real time.
- Implemented AuthZEN-aligned authorization endpoints (evaluation, subject and resource search) with circuit breaking and standard error mapping, and built part of a legacy-compatible API layer so product teams could migrate without rewriting their integrations.
- Designed and built "authorization model as code": versioned OpenFGA models shipped through CI/CD (Jenkins, Harness) with end-to-end validation.
- Traced long-standing data discrepancies between the legacy and new systems to two separate causes, then extended a teammate's Go reconciliation tool into a tiered, auditable fix with rollback and product-owner sign-off at each tier.

RELIABILITY & OPERATIONS

- Built much of the team's observability: OpenTelemetry tracing, structured JSON logging with trace correlation, standard Grafana dashboards, alert clean-up and runbooks.
- Contributed a structured JSON log format to the company's shared Java service framework, now available to every service built on it.
- Traced intermittent production errors to Kubernetes nodes being terminated before load-balancer draining, and worked with the platform team on the fix.
- Productionized a large Cassandra-to-Postgres backfill with encryption at rest and audit logging, and got it through security review.

LEADERSHIP & COMMUNICATION

- Co-presented the platform with a senior engineering director at a company-wide technical summit (2025); present quarterly updates at org all-hands meetings.
- Turn complex data-fix impact into decisions product owners can make (users affected, by customer tier).
- Mentor a junior engineer every two weeks on moving from frontend to backend work, career growth and day-to-day workflow.
- Built AI-assisted (Claude Code) workflows that automate recurring team work: daily production and staging health checks, sprint retro and planning data, and status reports.
- In 2026: about 190 pull requests merged across 20+ repositories and about 200 code reviews for teammates.

**Technologies:** Java 17, Go, PostgreSQL, Cassandra, OpenFGA, AuthZEN, AWS (Kinesis, Lambda, S3, KMS, IAM, RDS), Kubernetes/EKS, Terraform, Harness, Jenkins, OpenTelemetry, Grafana/Prometheus.

### Software Engineer II - Proofpoint

- February 2023 - July 2025

- Helped design and build a SCIM-based user provisioning integration from planning through early access and general availability. Wrote Python and bash test scripts and improved logging for development and customer support.
- Resolved customer issues during early access and took point on a production bug.
- Filled in as scrum master / technical project manager between project managers: ran standups, a retro and a release.
- Worked with the VP of Engineering to evaluate AI coding assistants and present the findings to engineering leadership.
- Taught "How to Use GitHub Copilot" to 200+ engineers in the company's pilot program.
- Onboarded and mentored new developers, and helped other teams through framework and Java upgrades I'd already done on my own team.
- Picked up a second language to ship changes in another team's codebase; completed AWS Solutions Architect Associate coursework and built a serverless prototype.
- Promoted to Software Engineer III.

### Software Engineer I - Proofpoint

- January 2022 - February 2023

- Helped finish a major user provisioning project, including debugging and migrating customers to the new system.
- Helped plan, build, debug and launch an integration with a third-party identity provider.
- Worked on the early planning and design of a SCIM-based provisioning project.
- Presented "The Fundamentals of Software Testing" to engineering colleagues.
- Promoted to Software Engineer II after 13 months.

### WordPress Developer (Contract) - New Wave Creative

- July 2021 - January 2022 (Remote)
- Designed websites and landing pages to client specifications
- Configured WordPress plugins and page builders
- Chose color schemes and typography, and wrote marketing copy

### Managing Editor - [Anglican Compass](https://anglicancompass.com/)

- August 2018 - September 2021
- Grew monthly users from 10K to over 30K (300% growth)
- Grew email list from 2K to 10K subscribers (500% growth)
- Edited guest posts for over 100 authors
- Managed the publication and/or promotion of 6 books
- Responsibilities included: project management; research; writing; editing; copyediting; proofreading; content marketing; email marketing; social media marketing; web design (WordPress, HTML, CSS, Squarespace); book publication; book marketing.

### Pastor/Clergy (Anglican Priest)

- [Church of the Savior](https://friendsofthesavior.org/) (Wheaton, IL); November 2019 - July 2021
- Diocese: [Churches for the Sake of Others (C4SO)](https://www.c4so.org/)
- Areas of ministry as a Deacon (see below) and then as a Priest included:
  - preaching (public speaking, teaching),
  - teaching,
  - presiding at Holy Communion,
  - providing pastoral care,
  - leading musical worship,
  - volunteering in student ministry,
  - facilitating small group ministry,
  - facilitating men's ministry,
  - designing and managing church website,
  - and managing the rollout and use of our church management software.

_(Note: [to read/listen to my sermons, go here](/sermons/).)_

### Pastor/Clergy (Anglican Deacon)

- [Church of the Savior](https://friendsofthesavior.org/) (Wheaton, IL); June 2017 - November 2019
- [St. Peter’s Anglican Church](http://stpetersbhm.org/) (Birmingham, AL); October 2016 - June 2017

### Teaching / Research Assistant (Ph.D. Student)

- [Wheaton College Graduate School](https://www.wheaton.edu/graduate-school/) (Wheaton, IL)
- For [Marc Cortez](https://www.wheaton.edu/academics/faculty/marc-cortez/), Ph.D., Professor of Theology; August 2017 - July 2019
- For [Gregory Lee](https://www.wheaton.edu/academics/faculty/gregory-lee/), Ph.D., Associate Professor of Theology and Urban Studies; August 2019 - June 2020
- Responsibilities included:
  - Research
  - Grading
  - Teaching
  - Copyediting
  - Proofreading
  - Indexing

### Church Website Manager

- [Church of the Savior](https://friendsofthesavior.org/) (Wheaton, IL)
- Website: [friendsofthesavior.org](http://friendsofthesavior.org)
- June 2017 - October 2019
- Responsibilities included:
  - Redesign church website
  - Transition old church website to Squarespace
  - Manage and constantly improve church website
  - Implement new sermons podcast
  - Manage sermon archive

### Youth Pastor/Minister

- [St. Peter’s Anglican Church](https://www.stpetersbhm.org/) (Birmingham, AL)
- October 2013 - December 2016
- Responsibilities included:
  - Discipleship of middle school and high school youth
  - Regular teaching and preaching
  - Planning and implementation of weekly meetings, special events, and service projects
  - Serving regularly as a Deacon during services of Holy Communion
  - Pulpit supply preaching
  - Coordinating and optimizing Leadership Development Internships

### Other Positions

- **Freelance Contractor**; DepositAccounts.com; February 2017 - June 2017
- **Student Library Aide**; Beeson Divinity School (Birmingham, AL); August 2014 - July 2016
- **Student Media Center Worker**; Beeson Divinity School (Birmingham, AL); June 2013 - December 2013
- **Student Grader / Teaching Assistant**; Cedarville University (Cedarville, OH); August 2012 - May 2013
- **Resident Assistant**; Cedarville University (Cedarville, OH); August 2011 - May 2012

* * *

## EDUCATION

### Java Development Boot Camp; Tech Elevator

- August 2021 - December 2021 (Pittsburgh, PA)
- 14-week intensive full-stack Java boot camp for developing web applications
- Object-Oriented Programming: Java
- Web Application Development: HTML, CSS, JavaScript, Spring Boot, Vue.js
- Database Programming: JDBC, Table Design, SQL, PostgreSQL, E/R diagrams
- Development Tools and Techniques: Agile, Unit Testing (JUnit), Integration Testing, Unix Command Line navigation, Git, IntelliJ IDEA
- MONEY TRANSFER CAPSTONE: RESTful API and CLI program that allows users to register, login, check balance, send/request money, and approve/reject requests. Used Java, Spring Boot, JDBC, PostgreSQL, and E/R diagrams in IntelliJ, DbVisualizer, and Postman.
- VENDING MACHINE CAPSTONE: Employed Java, JUnit testing, and file I/O to develop a CLI vending machine that displays inventory, accepts money, dispenses items, calculates change, tracking every transaction as well as total sales.

### M.A. in Theological Studies - [Wheaton College Graduate School](http://www.wheaton.edu/Graduate-School); Wheaton, IL

- Class of 2022 (December)
- Unfinished ABD (All but dissertation) Ph.D. in Biblical & Theological Studies
- Supervisor: Marc Cortez, Ph.D.

_(Note: [to read some of my academic essays, go here](/essays/).)_

### M.Div. - [Beeson Divinity School](http://www.beesondivinity.com/); Birmingham, AL

- Class of 2016 (December)
- Certificate of Anglican Studies - [Beeson Institute of Anglican Studies](http://www.beesondivinity.com/the-institute-of-anglican-studies)
- Cumulative GPA: 4.00

### B.A. - [Cedarville University](https://www.cedarville.edu/); Cedarville, OH

- Class of 2013
- Double Major: Pre-seminary Bible & Spanish
- Cumulative GPA: 4.00

* * *

## HONORS & AWARDS

### Beeson Divinity School

- 2017 - History & Doctrine Award 2016-17
- 2016 - [Guide One Foundation Scholarship](https://web.archive.org/web/20170726084431/https://www.guideone.com/giving-back/guideone-foundation/scholarship/) ($2,500)
- 2013-16 - [Dean’s Scholarship](http://beesondivinity.com/scholarships) ($10,000/yr.)

### Cedarville University

- 2013 - Faculty Scholarship Award (Cumulative 4.0 GPA)
- 2013 - The Oxford University Press Award: Preseminary Bible (Highest GPA in Program)
- 2013 - [The Daniel Award](https://web.archive.org/web/20130102055403/http://www.cedarville.edu:80/financialaid/Daniel+Award) ($5,000)
- 2012 - [Dr. Donald Tyler Scholarship](https://web.archive.org/web/20130102054824/http://www.cedarville.edu:80/financialaid/Dr.+Donald+Tyler+Scholarship) ($1,250)
- 2011 - [Alumni Honors Scholarship](https://web.archive.org/web/20130102060014/http://www.cedarville.edu:80/financialaid/Alumni+Honors+Scholarship): School of Biblical and Theological Studies ($1,000)
- 2009-2013 - Cedarville Scholar (75% Tuition; $70,000)
- 2009-2013 - Dean’s Academic Scholarship (Remainder of Tuition, Room and Board; $28,000)

### Other

- 2009 - [National Merit Scholar](http://www.nationalmerit.org/) Finalist
- 2009 - [Cincinnatus Presidential Scholarship](http://financialaid.uc.edu/sfao/cincinnatus.html) Recipient (Declined)
- 2008 - ACT Perfect Score (36)

* * *

## CONFERENCE PRESENTATIONS

### [The Guilt of Karl Barth: Strengths and Weaknesses of Barth’s _Römerbrief_ Reading of Romans 9:30–10:21](/the-guilt-of-karl-barth-strengths-and-weaknesses-of-barths-romerbrief-reading-of-romans-9301021/)

- [2019 Barth Graduate Student Colloquium](http://barth.ptsem.edu/event/2019-barth-graduate-student-colloquium)
- The Center for Barth Studies; Princeton Theological Seminary (Princeton, NJ)
- August 14–16, 2019

### [Disunity as Ecclesiological Impossibility: A Barthian Analogy](/wp-content/uploads/2016/12/DISUNITY_AS_ECCLESIOLOGICAL_IMPOSSIBILIT-1.pdf)

- Regional ETS Southeast
- Lithonia, GA: 2015

### [Reconciliation and the Lack Thereof: Atonement, Ecclesiology, and the Unity of God](/wp-content/uploads/2016/12/Reconciliation_and_the_Lack_Thereof_Aton-1.pdf)

- Regional ETS Southeast
- Birmingham, AL: 2014

{{< callout "note" >}}
This `/cv` page is just one of [my many "slash pages."](/slashes)

**More About Me:** [About](/about) • [My Story](/my-story) • [What I'm Doing Now](/now) • [Essays](/essays) • [Sermons](/sermons) • [Philosophy of Ministry](/philosophy-of-ministry)
{{< /callout >}}

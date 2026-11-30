# U.S. Accessibility Law: What an Audit Can and Cannot Say

**Snapshot: 29 November 2026.** Law and deadlines change. Verify the current text and dates before
relying on this in a report. This is orientation for an audit, **not legal advice**.

## The short version

| Regime | Who | Technical standard | Status |
|---|---|---|---|
| ADA Title II | State and local governments, their contractors, Amtrak, commuter authorities | **WCAG 2.1 Level AA** (28 CFR 35.200) | Final rule; compliance dates extended in 2026 |
| ADA Title III | Businesses and nonprofits open to the public ("public accommodations") | No fixed technical rule; DOJ says the ADA applies; WCAG 2.1 AA is the de facto benchmark | Enforcement and private litigation |
| Section 508 | Federal agencies (and their ICT) | **WCAG 2.0 Level AA** via the Revised 508 Standards | In force since 2018 |
| State law | Varies | Often WCAG 2.1 AA or 2.2 AA | Check the state |
| EU / UK / Canada | Context only | EN 301 549 / WCAG 2.1 AA; UK PSBAR; ACA/AODA | Not U.S. law |

## Beyond the technical standard

Meeting WCAG is the technical core, not the whole ADA obligation. A defensible program also has:

- a public accessibility statement naming the standard, the scope, the date, and a contact
  channel for barriers;
- a way to request an alternative format or auxiliary aid, with a response process;
- reasonable modifications for people who still cannot use the site;
- documented exceptions (archived, preexisting, third-party, password-protected, undue burden)
  with dates and owners, not verbal assumptions;
- procurement language requiring conformance and evidence from vendors;
- a remediation log and a re-test cadence.

An audit that only lists WCAG failures is incomplete for a Title II entity. Say which of these
exist and which do not, without turning the audit into a legal opinion.

## ADA Title II: the web rule

**Authority:** 42 U.S.C. §§ 12131–12134; 28 CFR Part 35, especially §§ 35.200–35.207.

**What it requires:** Web content and mobile apps that a public entity provides or makes available
must conform to **WCAG 2.1 Level AA**, with limited exceptions and defenses.

**Who is covered:** State and local governments, including agencies, departments, public schools,
community colleges, public universities, courts, elections offices, public hospitals, parks,
libraries, transit agencies, special purpose districts, Amtrak, and commuter authorities. It also
covers contractors and vendors that provide or operate web content or apps on the entity's behalf.
A vendor-built site is not a shield.

**Compliance dates (as extended):**

| Entity size | Date |
|---|---|
| Population 50,000 or more | **April 26, 2027** |
| Population under 50,000 | **April 26, 2028** |
| Special district governments | **April 26, 2028** |

The original dates were April 24, 2026 and April 26, 2027. The Department of Justice published an
Interim Final Rule on **April 20, 2026** extending them. As of this snapshot, no entity is past its
extended date, but the larger entities are within months. Confirm the current date before writing
"overdue" or "not yet due."

**Exceptions (limited; read the rule):**

1. **Archived web content** — created before the compliance date (or reproduces pre-date physical
   media), kept only for reference/research/recordkeeping, in a special archive area, and unchanged
   since archiving. All four conditions.
2. **Preexisting conventional electronic documents** — Word/PowerPoint/PDF/spreadsheet files
   available before the compliance date. The exception does **not** apply to documents still used to
   apply for, access, or participate in a service, program, or activity.
3. **Third-party content** posted by members of the public, not under contract/licensing
   arrangement with the entity. Content the entity posts, or a contractor posts for it, is covered.
4. **Individualized documents that are password-protected** — about a specific person, property,
   or account, and secured. The surrounding website is still covered.
5. **Preexisting social media posts** made before the compliance date.

**Defenses:** undue burden and fundamental alteration (28 CFR 35.204); conforming alternate
versions only in limited technical/legal-limitation circumstances (35.202); and a narrow
"minimal impact on access" defense (35.205). Do not treat any of these as a general excuse; they
are fact-specific and documented.

**What the rule does not replace:** effective communication, reasonable modifications, and equal
opportunity. Content can be excepted from WCAG and still require an accessible alternative on
request.

**Practical audit rule:** test WCAG 2.2 AA (current best practice), then add **4.1.1 Parsing**,
because 2.1 AA still requires it and 2.2 removed it. Report the 2.1 AA result separately for a
Title II entity.

## ADA Title III: businesses open to the public

**Authority:** 42 U.S.C. §§ 12181–12189; 28 CFR Part 36, especially §§ 36.201 and 36.303.

**What it requires:** Full and equal enjoyment of goods, services, facilities, privileges,
advantages, and accommodations. Auxiliary aids and services must be provided where necessary for
effective communication.

**Is there a web rule?** No. DOJ has consistently said since 1996 that the ADA applies to web
content, and its March 18, 2022 guidance says businesses have flexibility in how they comply but
must comply. DOJ has brought enforcement actions (for example Rite Aid's vaccine portal, H&R
Block, Peapod, Teachers Test Prep). Private plaintiffs sue under Title III, and courts have
generally looked to WCAG as a benchmark, though outcomes are fact-specific and have varied by
circuit. There is no statutory deadline and no safe harbor.

**What an audit should say:** the barriers found, the journeys they block, and that legal exposure
is fact-specific. Do not issue a legal verdict. Recommend counsel.

## Section 508

**Authority:** 29 U.S.C. § 794d; 36 CFR Part 1194 (Revised 508 Standards, effective 2018).

**What it requires:** ICT developed, procured, maintained, or used by federal agencies must be
accessible. For web content and non-web software, the standards incorporate **WCAG 2.0 Level AA**
(E205.4, E207.2), with a few exceptions for non-web documents and software (for example 2.4.1,
2.4.5, 3.2.3, 3.2.4). Section 508 also has functional performance criteria and support-documentation
requirements.

**Scope note:** Section 508 is a federal-agency obligation, not a general rule for every private
website. A site can still be covered through a federal contract, funding, or state law. Do not
apply 508 to a private business without a basis.

## State and local law

A non-exhaustive list to check:

- **California:** Unruh Civil Rights Act (Civil Code § 51) applies to businesses; web cases are
  common. Government Code § 11135 covers state-funded programs. Damages and injunctive relief are
  possible.
- **New York:** State Human Rights Law and local human rights laws; web accessibility cases have
  been brought against businesses.
- **Colorado:** HB21-1110 requires state and local government websites to meet WCAG 2.1 AA, with
  compliance dates and a complaint process.
- **Illinois:** Information Technology Accessibility Act for state agencies.
- **Massachusetts:** web accessibility standards for state agencies and contractors.
- Other states have procurement, education, or human-rights provisions. Search the current statute
  before asserting one.

## International context (not ADA)

- **EU:** European Accessibility Act (Directive (EU) 2019/882) applies from **28 June 2025** to
  many consumer-facing products and services; EN 301 549 is the harmonized standard and references
  WCAG 2.1 AA. Member-state enforcement varies.
- **UK:** Public Sector Bodies (Websites and Mobile Applications) Accessibility Regulations 2018;
  WCAG 2.1 AA at the time of writing, with monitoring guidance updated over time.
- **Canada:** Accessible Canada Act and the Accessible Canada Regulations; Ontario's AODA uses
  WCAG 2.0 AA.
- **Australia:** Disability Discrimination Act 1992; WCAG is used in practice.

Mention these only as context. They do not determine U.S. compliance.

## How to phrase risk in a report

Use factual, dated, sourced language:

> **Title II (public entity, population ≥50,000).** The rule at 28 CFR 35.200 requires web content
> to conform to WCAG 2.1 AA. The compliance date is April 26, 2027 (extended by the April 20, 2026
> Interim Final Rule). This evaluation found confirmed A/AA failures on [n] of [m] sampled pages,
> including [blockers]. The evaluated content does not currently meet the technical standard.
> Whether a particular exception or defense applies is a legal question for counsel.

> **Title III (business).** This evaluation found [n] confirmed A/AA failures affecting [journeys].
> DOJ takes the position that Title III applies to web content, and courts have looked to WCAG as a
> benchmark. Whether these barriers amount to discrimination is fact-specific; this is not a legal
> conclusion.

> **Section 508 (federal agency).** Public-facing electronic content must conform to WCAG 2.0 AA
> under E205.4. The failures below are gaps against that standard.

Avoid:

- "ADA compliant" / "ADA certified" / "100% accessible."
- "Legally compliant" unless counsel has made that determination.
- "WCAG compliant" for a whole site based on a sample.
- "The overlay makes the site compliant."
- "No automated errors, so the site is accessible."

## What this skill does not do

- It does not provide legal advice or a legal opinion.
- It does not certify conformance or issue a VPAT/ACR. Findings can inform one.
- It does not audit native mobile apps, kiosks, email templates, or documents unless the scope says
  so and the right tools are used.
- It does not guarantee that a sample represents the whole site.

## Sources

- ADA.gov, "Fact Sheet: New Rule on the Accessibility of Web Content and Mobile Apps Provided by
  State and Local Governments" (updated with the April 20, 2026 Interim Final Rule):
  <https://www.ada.gov/resources/2024-03-08-web-rule/>
- ADA.gov, "Guidance on Web Accessibility and the ADA" (March 18, 2022):
  <https://www.ada.gov/resources/web-guidance/>
- 28 CFR Part 35, especially §§ 35.200–35.207:
  <https://www.ecfr.gov/current/title-28/chapter-I/part-35>
- U.S. Access Board, Revised 508 Standards and 255 Guidelines:
  <https://www.access-board.gov/ict/>
- W3C, WCAG 2.2 Recommendation (12 December 2024): <https://www.w3.org/TR/WCAG22/>
- W3C, WCAG-EM 2.0 Group Note (23 July 2026): <https://www.w3.org/TR/wcag-em-2/>

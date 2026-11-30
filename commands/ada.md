---
description: Audit a website for ADA/WCAG accessibility compliance
---

Load the `ada-compliance` skill with the `skill` tool before doing anything else, then follow its
workflow exactly.

Target and scope from the user:

$ARGUMENTS

If the target is empty, ask for the URL (and whether the site is a public entity, a business, or a
federal agency). If a URL is given, proceed as a standard audit: state assumptions instead of
blocking, select the sample, run the skill's static scripts, and do the manual checks the skill
requires.

Do not claim "ADA compliant." Use the skill's four verdict labels, require evidence for every
finding, and state the coverage limits. If tools or access are missing, say what could not be
tested.

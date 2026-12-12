# COPPA and kids-privacy checklist

Draft checklist, not a privacy policy and not legal advice. Nothing here is published. Use it only if the channel becomes an app or a site that collects information. A print book with no website does not need this notice yet.

Milo is aimed at ages 4–6. A product directed at children under 13 is in COPPA territory as soon as it collects personal information, and app-store kids rules are stricter than a generic app even when the app collects nothing.

## What the repo does today

- No accounts, no login, no payments, no analytics, no ads, no third-party SDK.
- No privacy policy, because there is no app and no site.
- Sign in with Apple and account deletion are not required while there is no account.

## If it becomes an app, answer these before writing code

- [ ] What personal information is collected? If the answer is none, keep it none. Do not add an SDK that collects anyway (analytics, crash reporters, ads, social login).
- [ ] Is any information collected from the child, the parent, or the device (including advertising IDs)?
- [ ] Who is the operator named in the policy (the person or company)?
- [ ] Is a parent-facing privacy policy written, dated, and linked from the store listing and inside the app before any collection?
- [ ] If personal information is collected, how does a parent give verifiable consent before collection, and how do they review or delete it?
- [ ] Are behavioral ads and third-party tracking off?
- [ ] What is kept, for how long, and where? How does a parent delete it?
- [ ] Does the store listing use the kids category (Apple kids, Google Designed for Families), and do the screenshots and links match the "we collect nothing" claim?
- [ ] Are permission prompts limited to what the app actually uses? A coloring app does not need contacts, camera, or location unless a feature truly requires them.
- [ ] If accounts are added later, Sign in with Apple and in-app account deletion become store requirements. They are not required while there is no account.

## Do not do these as part of this checklist

- Do not publish a policy, a terms page, or a store listing from this draft.
- Do not add an app shell, a bundle id, or an SDK in order to "be ready."
- Do not collect an email list "for launch" before the policy and the consent path exist.

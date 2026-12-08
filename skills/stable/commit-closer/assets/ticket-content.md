# Ticket content template

Up to three blocks, each printed in its own copyable block so it can be pasted into a different field of
the tracker. Headings follow the ticket's language (see `SKILL.md` Language Policy). Skip a block only
where this file says to.

```markdown
## Description
{corrected: the description the user pasted, with structure, grammar, and clarity fixed — or new:
an optional title plus the problem and the expected result, when the user asks for one}

## Development evidence
{what was built, grouped by concern — one bullet per logical change}

## How to test
{three to six numbered steps, each with what to do and the result that confirms it}
```

## Rules per block

**Description**
- Corrected, when the user pasted one: never add scope the original did not have, and never drop a
  requirement because the change skipped it — say what is pending in the closing attention bullets.
  Keep the author's intent and register. Add a `Correction notes:` line only when a change was
  material (a contradiction resolved, an ambiguity decided).
- New, when the user asks for a description and pasted none: an optional one-line title, then two to
  four sentences with the problem and the expected result, taken from the conversation and the diff.
  Describe the need, not the implementation.
- Skip the block when the user neither pasted nor asked for a description.

**Development evidence**
- Grouped by concern, never by file or by commit. Several commits become one bullet per logical
  change, not a commit log.
- Less technical than the PR: the reader may be a PM or a tester. No file paths, no function names.
- Say in one line that the evidence comes from the diff when there is no other source (spec, ticket,
  conversation).

**How to test**
- Steps, not concepts: each one is something a person does, with its expected result.
- Key paths only. Include preconditions that aren't obvious: device or platform, role, flag, data.
- Never "check that it works." At most four steps when the user asked for simple text.

## Example

```markdown
## Description
Guest checkout
Customers without an account drop out of checkout when asked to register before paying. They should
be able to pay as guests and register afterwards.

## Development evidence
- Guests can finish checkout without creating an account.
- The order confirmation email offers to register afterwards.

## How to test
1. Log out, add an item, and go to checkout — the payment step opens without asking to log in.
2. Pay as a guest — the order is created and the confirmation email arrives.
3. Open the email's register link — the sign-up form opens with the email already filled in.
```

Notice what's absent: no Status table, no completion verdict, no file list. Whether the ticket is done
is the user's call, not something this skill reports.

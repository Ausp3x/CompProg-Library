# Sweep Ledgers

A sweep is a search through the whole library, such as for missing operations or for two that do the same. This folder keeps what each sweep found and how it was carried out. Open a list to see whether something was already found or decided. For the rules behind a sweep, read [09-sources.md](../09-sources.md).

## The Lists

The user's binding decisions stand under Recorded Decisions in the first three.

| File | What It Holds | Who Uses It |
|---|---|---|
| [duplicates.md](duplicates.md) | Wrappers and second implementations that `/duplicate-sweep` found | `/package` and `@reviewer` |
| [omissions.md](omissions.md) | Missing operations that `/omission-sweep` found | `/omission-sweep apply` |
| [process.md](process.md) | Ideas for the rules, found between two reviews of the rules | `/reflect` |
| [backlog.md](backlog.md) | Candidate operations that no contest catalog asks for exactly (`09-sources.md`, Scope Matching) | `grab --find`, which searches it |
| [index-reread.tsv](index-reread.tsv) | One verdict for each entry of nine catalog indexes | its document below |

## The Documents

| Document | What It Describes |
|---|---|
| [00-scope-research.md](Docs/00-scope-research.md) | The research behind the backlog (restructure R3, SUP38) |
| [00-scope-statements.md](Docs/00-scope-statements.md) | Its appendix: the sources filed behind the operations that R3 kept or added |
| [00-topics.md](Docs/00-topics.md) | How the inventories were grouped into topics with tiers (restructure R4, SUP39) |
| [00-omission-sweep.md](Docs/00-omission-sweep.md) | The omission sweep of 2026-11-08 (SUP23) |
| [00-duplicate-rereview.md](Docs/00-duplicate-rereview.md) | The second look at duplicates and omissions of 2026-11-10 (SUP26) |
| [00-operation-renames.md](Docs/00-operation-renames.md) | The renamed operations of 2026-11-10 (SUP27) |
| [00-catalog-survey.md](Docs/00-catalog-survey.md) | The survey of 2026-11-27 behind the list of catalogs, and what became of its candidates |
| [00-profile-libraries.md](Docs/00-profile-libraries.md) | The scan of 2026-12-25 of the libraries that Library Checker users link |
| [00-profile-library-ideas.md](Docs/00-profile-library-ideas.md) | The implementations in those libraries that are worth a look |
| [00-index-reread.md](Docs/00-index-reread.md) | The full read of nine catalog indexes of 2026-12-22 (RE05) |

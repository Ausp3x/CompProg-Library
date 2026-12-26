# Sweep Ledgers

A sweep is a large search with one goal, such as finding missing operations or two operations that do the same. This folder keeps what each sweep found and how it was carried out. Open a list to see whether something was already found or decided. The rules for missing operations are in [09-sources.md](../09-sources.md). Those for duplicates are in [03-cpp.md](../03-cpp.md) (One API per Operation).

A name with a slash, such as `/reflect`, is a command of Claude Code, the AI assistant that works on this library. A package is a unit of planned work.

## The Lists

The maintainer's binding decisions stand under Recorded Decisions in the first three.

| File | What It Holds | Who Uses It |
|---|---|---|
| [duplicates.md](duplicates.md) | Wrappers and second implementations that `/duplicate-sweep` found | `/package`, which carries out a package, and the reviewing assistant `@reviewer` |
| [omissions.md](omissions.md) | Missing operations that `/omission-sweep` found | `/omission-sweep apply` |
| [process.md](process.md) | Ideas for the rules, found between two reviews of the rules | `/reflect`, which reviews the rules |
| [backlog.md](backlog.md) | Ideas for operations that no contest site or library asks for exactly (`09-sources.md`, Scope Matching) | `grab --find`, the library's search command; `/omission-sweep`; the agent `@researcher` |
| [index-reread.tsv](index-reread.tsv) | What was decided about each entry in the indexes of nine contest sites and libraries | nobody regularly; [00-index-reread.md](Docs/00-index-reread.md) explains it |

## The Documents

| Document | What It Describes |
|---|---|
| [00-scope-research.md](Docs/00-scope-research.md) | The research that decided what went to the backlog |
| [00-scope-statements.md](Docs/00-scope-statements.md) | Its appendix: the saved sources of the operations that it kept or added |
| [00-topics.md](Docs/00-topics.md) | How the lists of operations in each folder were sorted by topic and difficulty |
| [00-omission-sweep.md](Docs/00-omission-sweep.md) | The sweep for missing operations in the folders `02` to `07` |
| [00-duplicate-rereview.md](Docs/00-duplicate-rereview.md) | A second look at duplicates and at operations left out |
| [00-operation-renames.md](Docs/00-operation-renames.md) | The operations that got new names |
| [00-catalog-survey.md](Docs/00-catalog-survey.md) | The survey of contest sites and libraries, and what became of the operations it found |
| [00-profile-libraries.md](Docs/00-profile-libraries.md) | The scan of the libraries that users of the judge Library Checker link on their profiles there |
| [00-profile-library-ideas.md](Docs/00-profile-library-ideas.md) | The implementations in those libraries that are worth a look |
| [00-index-reread.md](Docs/00-index-reread.md) | The full read of the indexes of nine contest sites and libraries |

# Library Checker Profile Libraries 2026-12-25

## Overview

Library Checker is a judge for algorithm code. Its users can link their own code library on their profile. This survey looked for algorithms that our library lacks in the libraries of the users who solved the most problems. It says which profiles and libraries were read, which of them became sources, and what they gave. Read it when you want to know why such a library counts as a source or does not. Clever ways of writing an algorithm stand in [00-profile-library-ideas.md](00-profile-library-ideas.md).

**Terms:**

- **Source key:** the short name of a source, such as `CSES`. The list of all keys stands in [09-sources.md](../../09-sources.md) (Source Keys).
- **Tracked library:** a library that had a source key before this survey.
- **Lead:** a library that can point to an operation but cannot justify it alone.
- **First AI sign:** the earliest date on which a library shows that an AI helped to write it.
- **Adopt, ask, backlog:** what became of a candidate. It is added, the user decides, or it waits.

## Contracts

### Scope

- **Request:** the user asked on 2026-12-25 for the libraries that Library Checker users link on their profiles, as further sources for operations that wait in the backlog, limited to the top submitters.
- **Content:** this record says which profiles and libraries were read, which became sources and what they gave.
- **Application:** the operations were applied the same day (History), and noteworthy implementations are in [00-profile-library-ideas.md](00-profile-library-ideas.md).

### How It Was Done

- **Profiles:** the 253 profiles with the most solved problems: the top 250 and everyone tied with the last of them, at 50 solved.
- **Libraries:** 95 of them link a library: 14 already tracked by a source key, 74 not tracked, 5 no longer online, 1 that is only a judge's front page, and 1 link to a library another profile also links.
- **Comparison:** every untracked library was cloned and its files were matched by name against the inventories, the folder notes, the backlog and the omissions ledger.
- **Reading:** reviewers then read the files whose names matched nothing, and those that matched a backlog entry. Operations were judged by `09-sources.md` (Scope Matching).
- **Evidence:** a library counts for an operation only where its file was read, and each row links that file at the commit read. A judge problem counts only where its statement was read; those links are in the row's Sources.
- **Saved Files:** the files and statements behind every `adopt` and `ask` row are saved in `95-Resources/14-Web Pages/087-library_checker_profiles-cited_files_and_statements.zip`.
- **New Keys:** a library got a source key when a row needs it as a source. The others are listed below and got none.
- **AI-Assisted Libraries:** the rule came out of this scan and is in `09-sources.md` (Scope Matching; user decisions 2026-12-25). An AI-assisted library is a lead: it can point to an operation, but a judge problem or another library has to ask for it.
- **Before the First Sign:** what an AI-assisted library held before its first AI sign counts if the library had been public for a year by then.
- **Checked Versions:** for each row that rests on such a version, the version was checked to hold the operation; the year was counted from the date GitHub gives for the repository.

## Results

### What Did the Libraries Give? (2026-12-25)

338 candidate operations: 188 to adopt, 12 to ask the user, 138 for the backlog.

| Folder | Adopt | Ask | Backlog |
|---|---|---|---|
| 02-Data Structures | 33 | 2 | 17 |
| 03-Geometry | 32 | 0 | 24 |
| 04-Graphs | 40 | 3 | 20 |
| 05-Mathematics | 26 | 1 | 32 |
| 06-Miscellaneous | 39 | 5 | 24 |
| 07-Strings | 18 | 1 | 21 |

- **Adopt:** 81 rest on a library without an AI sign, 96 on a judge problem, and 11 on what an AI-assisted library held before its first sign.
- **Ask:** 12 had a question of their own; the user adopted all of them ([omissions.md](../omissions.md), Recorded Decisions, 2026-12-25).
- **Backlog:** 119 are only in AI-assisted libraries, 5 only in a project contributor's library, 13 match an existing row or entry only in part, and 1 is another form of an operation a row has.
- **Asked in Part:** 29 of these operations are wider than what the problem asks. The asked part is adopted, and the rest is in the backlog as an entry of its own. The table counts each operation once.
- **Returned from the Backlog:** 22 of the operations to adopt are in the backlog today and return from it.

### Which Libraries Were Read? (2026-12-25)

- **Rank:** it is the profile's place by solved problems.
- **First AI Sign:** a key with a first AI sign counts only for what the library held before that date.
- **Findings:** they are adopt/ask/backlog; one operation counts for every library that has it.
- **Tracked Libraries:** they were not read again.
- **Not Online:** on 2026-12-25: [github.com/isaunoya/libra](https://github.com/isaunoya/libra), [github.com/37kt/cprs](https://github.com/37kt/cprs), [github.com/Aeren1564/Algorithms](https://github.com/Aeren1564/Algorithms), [dustin-miao.github.io/library](https://dustin-miao.github.io/library), [jh05013.github.io/ps-snippets](https://jh05013.github.io/ps-snippets/).

| Rank | Library | Commit | Verdict | First AI sign | Findings |
|---|---|---|---|---|---|
| 3 | [tko919/library](https://tko919.github.io/library/) | — | tracked as TKO | — | — |
| 4 | [husqqq/hushuqi-algorithm-template](https://github.com/husqqq/hushuqi-algorithm-template) | 6d37cc7 | no key: AI-assisted, a lead | 2026-10-14 (Claude commits) | 10/0/31 |
| 5 | [NachiaVivias/cp-library](https://nachiavivias.github.io/cp-library/) | — | tracked as NACHIA | — | — |
| 6 | [reinsirk/sirkit-cpp-library](https://github.com/reinsirk/sirkit-cpp-library) | a97b9b7 | no key: AI-assisted, a lead | 2026-11-26 (its creation; readme) | 85/1/41 |
| 10 | [SSerxhs/SSerxhs-ICPC-library](https://github.com/SSerxhs/SSerxhs-ICPC-library) | 4ef733e | new key SSERXHS | 2026-05-25 (comments "by codex") | 2/0/0 |
| 15 | [shiomusubi496/library](https://github.com/shiomusubi496/library) | c95e5a7 | no key: nothing found that the library or a catalog lacks | — | — |
| 16 | [soryuusi0219/compro](https://github.com/soryuusi0219/compro) | 697b255 | no key: AI-assisted, a lead | 2026-10-21 (AGENTS.md) | 0/0/4 |
| 17 | [toyuzuko/cplib](https://github.com/toyuzuko/cplib) | aa3f183 | no key: AI-assisted, a lead | 2026-12-17 (AGENTS.md) | 13/0/22 |
| 21 | [mattblferrer/competitive-programming](https://github.com/mattblferrer/competitive-programming) | 6a4256b | no key: a project contributor's library | — | 0/0/5 |
| 22 | [to-omer/competitive-library](https://to-omer.github.io/competitive-library/competitive/) | — | tracked as TOOMER | — | — |
| 23 | [miscalculation53/library](https://miscalculation53.github.io/library/) | 01a8b18 | new key MISCALC | 2026-08-09 (a folder of AI-written tests) | 11/1/9 |
| 24 | [cp-algorithms/cp-algorithms-aux](https://cp-algorithms.github.io/cp-algorithms-aux/) | — | tracked as CPAUX | — | — |
| 25 | [Haar-you/kyopro-lib-rust](https://github.com/Haar-you/kyopro-lib-rust) | 131a10e | new key HAAR | — | 1/0/0 |
| 26 | [NyaanNyaan/library](https://nyaannyaan.github.io/library/) | — | tracked as NYA | — | — |
| 28 | [suisen-cp/cp-library-cpp](https://suisen-cp.github.io/cp-library-cpp/) | — | tracked as SUI | — | — |
| 30 | [Misuki743/competitive-programming-templates](https://misuki743.github.io/competitive-programming-templates/) | d96e320 | new key MISUKI | — | 2/0/0 |
| 33 | [kemuniku/cplib](https://github.com/kemuniku/cplib) | fc8f17f | new key KEMUNIKU | 2026-03-22 (Copilot instructions; the readme says part is AI) | 3/0/10 |
| 36 | [anqooqie/proconlib](https://github.com/anqooqie/proconlib) | — | tracked as ANQOOQIE | — | — |
| 45 | [amiast/cpp-utility](https://github.com/amiast/cpp-utility) | d4e5091 | new key AMIAST | — | 2/0/0 |
| 46 | [kuhaku-space/algo](https://kuhaku-space.github.io/algo/) | c74e8aa | no key: AI-assisted, a lead | 2026-06-13 (Claude commits) | 1/0/1 |
| 49 | [hitonanode/cplib-cpp](https://hitonanode.github.io/cplib-cpp/) | — | tracked as HIT | — | — |
| 51 | [sotanishy/cp-library-cpp](https://sotanishy.github.io/cp-library-cpp/) | 1175ff8 | no key: each finding is also in a library with a key | — | 1/0/0 |
| 53 | [ebi-fly13/Library](https://github.com/ebi-fly13/Library) | 5be4e81 | no key: nothing found that the library or a catalog lacks | — | — |
| 55 | [wery0/CP-library](https://github.com/wery0/CP-library) | 9f81524 | new key WERY | — | 23/5/1 |
| 56 | [jzcrq/template-Markdown-SCNU-CReatiQ](https://github.com/jzcrq/template-Markdown-SCNU-CReatiQ) | d07f6f4 | no key: nothing found that the library or a catalog lacks | — | — |
| 57 | [ei1333/library](https://ei1333.github.io/library/) | — | tracked as EI | — | — |
| 58 | [kk2a/library](https://github.com/kk2a/library) | a7cc7e8 | no key: AI-assisted, a lead | 2026-09-07 (Codex commits) | — |
| 59 | [Kazun1998/library_for_python](https://kazun1998.github.io/library_for_python/) | e57f66b | new key KAZUN | — | 6/1/0 |
| 60 | [lmorinn/library](https://lmorinn.github.io/library/) | 77ef2d4 | no key: nothing found that the library or a catalog lacks | — | — |
| 64 | [MtSaka/library](https://mtsaka.github.io/library/) | 3368718 | no key: nothing found that the library or a catalog lacks | — | — |
| 65 | [qandori/cp-library](https://qandori.github.io/cp-library/) | 8c2a0e6 | no key: AI-assisted, a lead | 2026-10-16 (AGENTS.md) | 4/0/18 |
| 68 | [jaaguptamme/data-structures](https://github.com/jaaguptamme/data-structures) | 9f2a059 | new key JAAGUP | — | 2/0/0 |
| 72 | [drken1215/algorithm](https://github.com/drken1215/algorithm/tree/master) | — | tracked as DRKEN | — | — |
| 73 | [Forestedf/spl](https://github.com/Forestedf/spl) | 0cff5f2 | no key: nothing found that the library or a catalog lacks | — | — |
| 75 | [OmeletWithoutEgg/ckiseki](https://omeletwithoutegg.github.io/ckiseki/) | fe9bac8 | new key CKISEKI | — | 3/0/0 |
| 77 | [FFTotoro/iaoi-library](https://github.com/FFTotoro/iaoi-library) | 915b46f | no key: nothing found that the library or a catalog lacks | — | — |
| 82 | [urectanc/cp-library](https://github.com/urectanc/cp-library) | 072f4e8 | no key: AI-assisted, a lead | 2026-05-01 (`.codex` in `.gitignore`) | — |
| 85 | [kzrnm/Kzrnm.Competitive](https://github.com/kzrnm/Kzrnm.Competitive) | 73e393a | no key: nothing found that the library or a catalog lacks | — | — |
| 90 | [zawa-tin/cp-documentation](https://github.com/zawa-tin/cp-documentation) | 6c8f2d7 | new key ZAWATIN | 2026-10-13 (AGENTS.md in `.gitignore`; three documents marked AI-made) | 3/0/1 |
| 91 | [kmcshane123/Chromatic_Polynomial](https://github.com/kmcshane123/Chromatic_Polynomial/tree/main) | 54dbf97 | no key: nothing found that the library or a catalog lacks | — | — |
| 92 | [titan-23/Library_py](https://titan-23.github.io/Library_py/) | — | tracked as TITAN | — | — |
| 94 | [dnx04/algo](https://github.com/dnx04/algo) | 114e91e | new key DNX | 2026-12-23 (one Claude commit) | 1/0/0 |
| 95 | [hly1204/library](https://hly1204.github.io/library/) | 254db8f | new key HLY | — | 3/0/0 |
| 97 | [Tomo271828/TomoLibrary](https://github.com/Tomo271828/TomoLibrary/tree/main) | 7dee47c | no key: nothing found that the library or a catalog lacks | — | — |
| 101 | [imsuck/library](https://imsuck.github.io/library) | 86a494a | no key: each finding is also in a library with a key | — | 1/0/0 |
| 105 | [hotman78/cpplib](https://github.com/hotman78/cpplib) | d866ba3 | new key HOTMAN | — | 1/1/0 |
| 108 | [Honam0905/CP-library](https://honam0905.github.io/CP-library/) | 3e43789 | no key: nothing found that the library or a catalog lacks | — | — |
| 109 | [shakayami/ACL-for-python](https://github.com/shakayami/ACL-for-python) | c67685a | no key: AI-assisted, a lead | 2025-06-12 (Claude commits) | — |
| 111 | [emthrm/cp-library](https://emthrm.github.io/library/) | — | tracked as EMTHRM | — | — |
| 113 | [noya2ruler/noya2_Library](https://noya2ruler.github.io/noya2_Library/) | 91736c7 | new key NOYA | — | 2/0/0 |
| 114 | [tayu0110/tayu-procon](https://github.com/tayu0110/tayu-procon/tree/master) | 5171830 | no key: nothing found that the library or a catalog lacks | — | — |
| 116 | [DivineJK/MyCppLib4Cp](https://github.com/DivineJK/MyCppLib4Cp/tree/main) | b12c5f2 | no key: each finding is also in a library with a key | — | 1/0/0 |
| 117 | [Fu-L/cp-library](https://fu-l.github.io/cp-library/) | 3808ed9 | no key: nothing found that the library or a catalog lacks | — | — |
| 118 | [sakikuroe/algorithms-and-data-structures-rs](https://github.com/sakikuroe/algorithms-and-data-structures-rs) | c6400e1 | new key SAKIKUROE | — | 1/0/0 |
| 119 | [yokoyama-midori/library](https://yokoyama-midori.github.io/library) | 927ebe7 | no key: nothing found that the library or a catalog lacks | — | — |
| 130 | [Golovanov399/pe](https://github.com/Golovanov399/pe) | 31aa04f | no key: nothing found that the library or a catalog lacks | — | — |
| 135 | [wesley-a-leung/Resources](https://github.com/wesley-a-leung/Resources/) | dfb32dd | new key WLEUNG | — | 18/0/0 |
| 136 | [xindubawukong/cf_template](https://github.com/xindubawukong/cf_template) | 91ae077 | no key: AI-assisted, a lead | 2026-04-21 (AGENTS.md) | — |
| 144 | [ngthanhtrung23/ACM_Notebook_new](https://ngthanhtrung23.github.io/ACM_Notebook_new/) | — | tracked as TRUNG | — | — |
| 146 | [gabriel88766/C-CPP-AlgorithmsAndContests](https://github.com/gabriel88766/C-CPP-AlgorithmsAndContests/tree/master/YOSUPO) | 6c3dc2b | no key: nothing found that the library or a catalog lacks | — | — |
| 151 | [brunodccarvalho/competitive](https://github.com/brunodccarvalho/competitive/) | 98617c1 | new key BRUNOVSKY | — | 13/3/0 |
| 163 | [kobejean/cp-library](https://kobejean.github.io/cp-library/) | 3f95062 | no key: AI-assisted, a lead | 2025-07-08 (CLAUDE.md) | — |
| 164 | [mackerel38/competitive-library](https://mackerel38.github.io/competitive-library/) | f5d230c | no key: AI-assisted, a lead | 2026-05-26 (AGENTS.md) | 0/0/1 |
| 165 | [strangerxxxx/kyopro](https://github.com/strangerxxxx/kyopro) | 17c6ccb | no key: each finding is also in a library with a key | — | 1/0/0 |
| 166 | [ahsoltan/kactl2](https://github.com/ahsoltan/kactl2) | e6e4b9b | no key: nothing found that the library or a catalog lacks | — | — |
| 167 | [robinyqc/yosupo-sol](https://github.com/robinyqc/yosupo-sol) | 24cd22f | no key: only a partial match | — | 0/0/1 |
| 168 | [toyboot4e/toy-lib](https://github.com/toyboot4e/toy-lib) | 4b540cf | no key: AI-assisted, a lead | 2026-10-31 (Claude commits) | — |
| 169 | [alpha0314alpha/kyopuro](https://github.com/alpha0314alpha/kyopuro) | faf1c2e | no key: nothing found that the library or a catalog lacks | — | — |
| 177 | [g-ogaki/competitive-programming-python-library](https://github.com/g-ogaki/compro_python_library) | d4f42fe | no key: nothing found that the library or a catalog lacks | — | — |
| 178 | [tatsumr/kyopro](https://github.com/tatsumr/kyopro) | 4e74eb5 | no key: nothing found that the library or a catalog lacks | — | — |
| 179 | [tomii9273/competitive_programming](https://github.com/tomii9273/competitive_programming) | d91a81b | no key: nothing found that the library or a catalog lacks | — | — |
| 182 | [SSRS-cp/cp_library](https://ssrs-cp.github.io/cp_library/) | 16e89ee | no key: each finding is also in a library with a key | — | 2/0/0 |
| 183 | [AC2-K/Library](https://github.com/AC2-K/library) | 85d7392 | no key: nothing found that the library or a catalog lacks | — | — |
| 184 | [dr0gsk0l/library](https://github.com/dr0gsk0l/library) | 967769a | new key DROGSKOL | — | 1/0/1 |
| 188 | [potato167/po167_library](https://potato167.github.io/po167_library/) | b16641a | new key POTATO | — | 1/0/0 |
| 195 | [ningenMe/compro-library](https://ningenme.github.io/compro-library/) | 691786e | no key: nothing found that the library or a catalog lacks | — | — |
| 196 | [celiopassos/competitive-programming](https://github.com/celiopassos/competitive-programming) | 9e1166f | no key: nothing found that the library or a catalog lacks | — | — |
| 212 | [Ebishu-0309/cp-library](https://ebishu-0309.github.io/cp-library/) | 7a11d44 | no key: nothing found that the library or a catalog lacks | — | — |
| 213 | [KodamaD/proconlib](https://kodamad.github.io/proconlib/) | 4f9e8a3 | no key: nothing found that the library or a catalog lacks | — | — |
| 216 | [smkyb/library](https://smkyb.github.io/library) | 5bb3a29 | no key: nothing found that the library or a catalog lacks | — | — |
| 219 | [HyunjaeLee/Algorithms](https://github.com/HyunjaeLee/Algorithms) | e8238f1 | new key HYUNJAE | — | 0/1/0 |
| 221 | [joseph-amirth/cp-library](https://github.com/joseph-amirth/cp-library) | 331cc6d | no key: nothing found that the library or a catalog lacks | — | — |
| 224 | [MatsuTaku/matsutaku-library](https://github.com/MatsuTaku/matsutaku-library) | 6693cd7 | new key MATSUTAKU | — | 6/0/1 |
| 234 | [pt13762104/cp-library](https://github.com/pt13762104/cp-library) | 16fbd99 | no key: nothing found that the library or a catalog lacks | — | — |
| 239 | [UScuber/Algorithm-Library](https://uscuber.github.io/Algorithm-Library/) | de52f7c | no key: nothing found that the library or a catalog lacks | — | — |
| 240 | [ShahjalalShohag/code-library](https://github.com/ShahjalalShohag/code-library) | — | tracked as SHOHAG | — | — |
| 248 | [cai-lw/competitive-programming](https://github.com/cai-lw/competitive-programming) | 757a89e | no key: nothing found that the library or a catalog lacks | — | — |
| 249 | [firiexp/library](https://firiexp.github.io/library/) | c2ed521 | new key FIRIEXP | 2026-11-03 (AGENTS.md) | 4/0/5 |

### Which Libraries Are Written with AI? (2026-12-25)

- **Untracked Libraries:** 19 of the 74 untracked libraries carry a sign that AI writes at least part of them: a text or comment that says so, a commit naming an AI co-author, or instruction files for coding agents.
- **Search:** each library's file names, readme and last 100 commits were searched. In the libraries that a row cites, every file was also searched for the names of AI tools, and the first sign was traced back past those 100 commits.
- **Tracked Libraries:** 8 of the 48 tracked GitHub libraries carry a sign too:

| Key | First sign | Marked commits of the last 100 |
|---|---|---|
| ANQOOQIE | 2026-02-09 (CLAUDE.md) | 75 |
| CPAUX | 2026-06-12 (a Copilot commit; AGENTS.md 2026-10-16) | 30 |
| ECN | 2026-07-24 (AGENTS.md) | 0 |
| EI | 2026-08-04 (AGENTS.md) | 0 |
| HIT | 2026-03-01 (`.claude`) | 0 |
| PYRIVAL | 2026-03-10 (commits) | 4 |
| UFMG | 2026-12-20 (one commit) | 1 |
| YOSUPO | 2025-06-13 (CLAUDE.md) | 1 |

- **Effect:** the date of each stands in its Source Keys row. All eight had been public for more than two years before it, so what they held then still counts, and anything newer is a lead.
- **Existing Operations:** the rule applies from 2026-12-25 on (`01-principles.md`, Rule Freeze): whether an operation already in the inventories rests only on something newer was not examined.

## Feature-to-Test Map

The survey has no tester.

## Sources

| Source | Use |
|---|---|
| `95-Resources/14-Web Pages/087-library_checker_profiles-cited_files_and_statements.zip` | The files and statements behind every `adopt` and `ask` row |
| The untracked libraries under Results, each at the commit named there | The operations found |

## Limits and Handoffs

- **Absence:** it was checked against names in the inventories, notes and ledgers, not against code. A few candidates may exist under a name no row uses, which the owning package sees when it starts (user decision 2026-12-26).
- **Correctness:** a library's correctness was not tested. Each adopted operation still needs its own research, proof and tests (user decision 2026-12-26).
- **Unopened Problems:** a problem that a row's Purpose or Reason mentions without a link under Sources was not opened (user decision 2026-12-26).
- **Tracked Libraries:** the tracked libraries were searched for instruction files at their root and for marked commits, not file by file (user decision 2026-12-26).
- **Older Commits:** a commit older than a library's last 100 can hold an earlier sign where no row cites the library, and for the tracked libraries (user decision 2026-12-26).

## History

- 2026-12-25: scan at the user's request; 23 source keys added, 338 rows left in [omissions.md](../omissions.md) for `/omission-sweep apply`.
- 2026-12-25: applied: 200 operations in 112 inventory rows, 166 entries or leads in [backlog.md](../backlog.md), one omission in the Graphs notes. Contracts and links are in each folder's `Docs/00-sources.md`, Fetched 2026-12-25.
- 2026-12-25: independent check of the apply: no operation lost; `ImplicitKaryTree` (Graphs row 007) rewritten to what BOJ 11812, ATCODER abc321_e and WERY ask, `randomPrime` returned to `08-Python/027-randomized.py`, and the stale `missing:` lists of header documents replaced by links to their rows.
- 2026-12-26: written in the shape of Other Documents (SUP53).

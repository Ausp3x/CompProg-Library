# Research and Provenance

Read this to look for missing operations, trace a source, or use others' code. A source list is a search plan, not a record of reading (`01-principles.md`, Evidence).

## Completeness Sweep

- **Task:** for a family, compare the inventory row against each catalog below.
  - Add every public operation a contest catalog asks for exactly (Scope Matching) that fits the family, and every algorithm `01-principles.md` (Priority) admits for its profile.
  - Record each source consulted in the folder's `Docs/00-sources.md` with a precise URL and the date.
- **References:** the reference keys below (Kind `reference` in Source Keys) inform algorithms, bounds, and correctness only. An operation only they show goes to the [backlog](<23-Sweep Ledgers/backlog.md>), never into a row, but for mirror forms (Scope Matching).

| Area | Catalogs (Source Keys) |
|---|---|
| All | LC, CPA, ACL, KACTL, OI, CSES, BOJ, LOJ, ITMO, EMAXX, WIKI (List of algorithms, List of data structures), DADS, TAOCP, CLRS, EOA, ALGOWIKI |
| Judges and curricula | AOJ, ATCODER, CODECHEF, CP4, LEETCODE, NOIPH, PE, ROSETTA, USACO, VNOI, QOJ, SPOJ, YUKI, CMU750 |
| Japanese libraries | NYA, MAS, EI, SUI, HIT, TKO, NOSHI, BEET, NACHIA, HOS, KOPRICKY, DRKEN, ANQOOQIE, TOOMER, RSK, KAZUN, MATSUTAKU, MISCALC, ZAWATIN, NOYA, KEMUNIKU, HOTMAN, AMIAST, SAKIKUROE, POTATO, FIRIEXP, DROGSKOL, HAAR |
| Other libraries | KOO, ECN, VERN, PYRIVAL, SHOHAG, BENQ, UFMG, TRUNG, SPAGHETTI, OLDYAN, ENDLESS, JHUI, CPAUX, DACIN, INDY, ITMOTB, TITAN, THEALGO, WERY, WLEUNG, BRUNOVSKY, HLY, SSERXHS, CKISEKI, MISUKI, JAAGUP, DNX, HYUNJAE |
| Arithmetic and algebra | GMP, FLINT, NTL, MCA, PARI, PRIMECOUNT, VZG, ARNDT, HAC, GAP, CRANDALL |
| Geometry | CGAL, SHEWCHUK, BOOST (Geometry), GEOS, DEBERG, OROURKE, HDCG |
| Graphs and structures | NX, OGDF, DYNAMIC, LEMON, IGRAPH, SAGE, SDSL, MIT6851, CS166, NAVARRO, MEHTASAHNI, AMO, SKIENA, SCHRIJVER |
| Strings | LECROQ, RUNS, RINDEX, SDSL, GUSFIELD, JEWELS |
| Performance | ALG, PYPY, HACKERS, ARNDT, saved *Optimizing C++*, *Microarchitecture*, *Instruction tables* |

- **Catalogs:** a source is one when it names operations itself (a tag or template-problem list, a library index, a table of contents) and a sample of it held a contest operation that neither the library nor another catalog had.
- **Books:** one whose table of contents alone is free is swept by it. Its body is asked of the user where an operation needs it.
- **Surveys:** the [2026-11-27 survey](<23-Sweep Ledgers/Docs/00-catalog-survey.md>) records every source weighed, its verdict, and when its candidates were applied (user decisions 2026-11-27, 2026-11-28; [omissions.md](<23-Sweep Ledgers/omissions.md>), Recorded Decisions). The [2026-12-25 scan of Library Checker profiles](<23-Sweep Ledgers/Docs/00-profile-libraries.md>) added 23 libraries.
- **Saved Files:** saved PDFs are indexed in [95-Resources](../95-Resources/00-index.md). A source that cannot be opened is asked of the user (`01-principles.md`, Evidence).
- **Legacy:** `OLD` and `97-Legacy` are behavioral references, never specifications.
- **Excluded:** `ProgVar.pdf` and `frankenstein.pdf` (2026-09-27; `10-decisions.md`, Foundations, Excluded Notebooks).

## Scope Matching

Whether a contest catalog asks for an operation is judged alike by every sweep, `@researcher` pass, and package. The rules are the R3 research rulings and the user's fix and sort calls of 2026-12-15, written here by user decision 2026-12-15 (research record: [00-scope-research.md](<23-Sweep Ledgers/Docs/00-scope-research.md>)).

- **Exact:** a problem of a contest judge, or an entry of a contest wiki, book, library, or notebook, counts only for exactly what it asks: the same inputs, outputs, and domain. So a 3D hull problem is no source for the d-dimensional hull (user decision 2026-12-11).
  - A precise template title (Library Checker, Luogu 模板, yukicoder and AtCoder named templates) counts from the title.
  - Any other find counts once its statement or library file is read.
- **I/O Match Only:** a source that asks the same inputs, outputs, and domain without the row's distinctive property counts, recorded as `I/O match only` with the property it lacks. Such a property is a space bound or succinct encoding, a named algorithm's time bound, or a deterministic, word-RAM, or second implementation of an operation another row has. The operation stays planned, and the package implementing it keeps it only for a Priority reason (`01-principles.md`; user decision 2026-12-15).
- **Instances Count:** a source counts in these three cases:
  - its query has the row's operation as a parameter instance: a prefix of a range query, the point form of a range update, or top-k as a rank range;
  - it fixes endpoints or a parameter the row's text does not state;
  - it asks only an aggregate of the operation's output (a count or total of what it returns).

  A row that states a parameter's range falls under Special Cases below (user decision 2026-12-18).
- **Mirror Forms Need None:** the mirror form of an operation its header already has joins the row without a source (`01-principles.md`, Completeness; user decision 2026-12-24).
- **Supersets Do Not:** a source asking a superset (more update or query kinds than the row) is no source for the row. Its lead is recorded as `superset` in the backlog for the omission sweeps.
- **Special Cases:** a source asking only a special case is no source for the general operation.
  - An operation returning what the asked one does plus a witness or reconstruction (the items of a knapsack, the path, the matching, the elements instead of their count) stays planned, also when it widens the domain too (user decision 2026-12-12). A row returning a witness where sources ask only the value is the capable form of that value.
  - A pure generalization goes to the backlog, and the asked case joins the row where the library lacks it. Such are any dimension, field degree, or parameter range for a fixed one; a dynamic, online, persistent, or weighted form of a static, offline, or unweighted one; an extra update kind; or the whole table or every answer where one value or one answer is asked.
  - One neither kind fits stays planned, and its package settles it (user decision 2026-12-15).
- **AI-Assisted Libraries:** a library, notebook, wiki, or blog shows that AI writes it when its text says so, a commit names an AI co-author, or it holds instruction files for coding agents, also ones only its `.gitignore` names. One such sign is enough (user decisions 2026-12-25).
  - What its last version before the first sign held counts as a source if it had been public for at least a year by then.
  - Everything else in it is only a lead until a contest judge's problem or a source that counts asks for exactly it, and goes to the backlog as an `unclear lead`.
  - The date of the first sign stands in the source's row under Source Keys. Libraries without a key are listed in `00-profile-libraries.md`.
- **Contributors' Own Libraries:** an operation found only in the library of a contributor to this project is a lead in the same way (user decision 2026-12-25).
- **Blogs and Snippets:** a post under a contest key (QIITA, HATENA, ZHIHU, CSDN, CNBLOGS) counts when it implements the operation for contest use. A general article is an unconfirmed lead. A web-search result snippet is never a read statement: a verdict resting on one is an unconfirmed lead, and such a lead goes to the backlog with every route tried (Judge Access, Fallback Order and Copies).

## Source Keys

- **Use:** a row without an evidence link names the sources of its operations in its Status cell by these keys, each optionally followed by a parenthesized detail (`KACTL (SolveLinearBinary)`). `03-consistency.py` rejects any other key.
- **Meaning:** a key records where the operations were compared, never correctness evidence or adopted code. A folder's `Docs/00-sources.md` records what it read under each key, and a new source gets its key here first.
- **Kind:** each key is a contest catalog (a judge's problems, a contest library or notebook, a contest wiki) or a reference (any other library, textbook, paper, or encyclopedia), as its Kind column says (`01-principles.md`, Completeness; user decision 2026-12-11).
- **Planned Rows:** each names at least one contest key or a `legacy:` path, which `03-consistency.py` checks. A candidate only references show, or that a contest source asks only in part (Scope Matching), waits in the backlog, which `grab --find` searches, until a contest source asks for exactly it.
- **Review:** it compares these keys against [clist.by's resources](https://clist.by/resources/), the Libraries section of the [Codeforces catalog](https://codeforces.com/catalog), [awesome-competitive-programming](https://github.com/lnishan/awesome-competitive-programming), and the [USACO Guide's olympiads page](https://usaco.guide/general/olympiads). Every entry without a key is added or listed as left out with a reason, and the review's impact table (`01-principles.md`, Scope Discipline) names the lists compared (user decision 2026-12-11).

| Key | Kind | Source |
|---|---|---|
| A2OJ | contest | [A2OJ ladders and categories](https://a2oj.netlify.app/) as mirrored after a2oj.com closed (rating ladders 11–21, Div. 2 A–E ladders, about 47 topic categories linking CF, SPOJ, UVa, Timus and Live Archive); also [a2oj-clientside](https://earthshakira.github.io/a2oj-clientside/server/Ladders.html) |
| ACL | contest | [AtCoder Library](https://github.com/atcoder/ac-library) |
| ACLPY | contest | [ac-library-python](https://github.com/not522/ac-library-python) |
| ACMP | contest | [acmp.ru](https://acmp.ru/index.asp?main=tasks) Russian school problems |
| ACMU | contest | [acmu.ru](https://acmu.ru/) Yugra olympiad archive |
| ACWING | contest | [AcWing](https://www.acwing.com/problem/) problems, template problems and 进阶指南 exercises (statements need a login) |
| ALG | reference | [Algorithmica](https://en.algorithmica.org/) |
| ALGOIS | contest | [archive.algo.is](https://archive.algo.is/) statement mirror (camps, Google, ICPC, IOI, Open Cup) and the [T-414-ÁFLV course](https://algo.is/competitive-programming-course/) (12 lectures with Kattis problems) |
| ALGOLEAGUE | contest | [AlgoLeague](https://algoleague.com/) problems (rendered in the browser, 2026-12-11) |
| ALGOSPOT | contest | [Algospot](https://algospot.com/judge/problem/list/) Korean judge |
| ALGOTESTER | contest | [Algotester](https://algotester.com/en/ArchiveProblem) Ukrainian problem archive (rows rendered in the browser, 2026-12-11) |
| ALGOWIKI | reference | [MIT Algorithm Wiki](https://algorithm-wiki.org/families), problem families |
| AMIAST | contest | [amiast cpp-utility](https://github.com/amiast/cpp-utility) |
| AMO | reference | Ahuja, Magnanti, Orlin, *Network Flows: Theory, Algorithms, and Applications* (1993) |
| ANQOOQIE | contest | [anqooqie proconlib](https://github.com/anqooqie/proconlib) (first AI sign 2026-02-09) |
| ANTBOOK | contest | Akiba, Iwata, Kitagawa, *プログラミングコンテストチャレンジブック* (挑战程序设计竞赛, the Ant book) (not online: its table of contents, or a copy placed in `95-Resources/00-Inbox/`) |
| AOJ | contest | [Aizu Online Judge](https://onlinejudge.u-aizu.ac.jp/courses/list) courses (ALDS1, DSL, GRL, CGL, NTL, DPL) |
| ARNDT | reference | Arndt, [*Matters Computational*](https://www.jjj.de/fxt/) (fxtbook) |
| AST94 | reference | Aggarwal, Schieber, Tokuyama, minimum-weight k-link paths with the concave Monge property, DCG (1994) |
| ATCODER | contest | [AtCoder](https://atcoder.jp/) problems and editorials (EDPC, TDPC, Typical 90), indexed by [AtCoder Problems](https://kenkoooo.com/atcoder/) |
| AUDIT | reference | Candidate list supplied with the Graphs rewrite task of 2026-10-06 (`04-Graphs/Docs/00-sources.md`) |
| BCW | contest | [BCW codebook](https://github.com/chmnchiang/bcw_codebook) (National Taiwan University ICPC team) |
| BEECROWD | contest | [beecrowd](https://judge.beecrowd.com/) (formerly URI) problems |
| BEET | contest | [beet-aizu library](https://beet-aizu.github.io/library/) |
| BENDER02 | reference | Bender, Cole, Demaine, Farach-Colton, Zito, order maintenance, ESA 2002 |
| BENQ | contest | [Benq cp-notebook](https://github.com/bqi343/cp-notebook) |
| BFC04 | reference | Bender, Farach-Colton, The Level Ancestor Problem simplified, TCS (2004) |
| BKPR21 | reference | Belazzougui, Kosolobov, Puglisi, Raman, Weighted Ancestors in Suffix Trees Revisited, CPM 2021 |
| BOJ | contest | [Baekjoon Online Judge tags](https://www.acmicpc.net/problem/tags) (the solved.ac taxonomy) |
| BOOST | reference | [Boost C++ Libraries documentation](https://www.boost.org/doc/libs/) (Graph, Math, Geometry) |
| BPR17 | reference | Barbay, Pérez-Lantero, Rojas-Ledesma, depth distribution in high dimensions, arXiv 1705.10022 |
| BRUNOVSKY | contest | [brunodccarvalho (brunovsky) competitive](https://github.com/brunodccarvalho/competitive) |
| BSU | contest | [acm.bsu.by](https://acm.bsu.by/) Belarusian State University judge (problems need a login, 2026-12-11) |
| BZOJ | contest | The historical Chinese OI archive BZOJ, on the [Hydro mirror](https://hydro.ac/d/bzoj/) and [DarkBZOJ](https://darkbzoj.cc/) |
| CALICO | contest | [CALICO](https://calico.cs.berkeley.edu/problems/) Berkeley contest problems with tests and solutions |
| CAMPS | contest | Training camps, Petrozavodsk first: [zimpha's contest index](https://codeforces.com/blog/zimpha) and [Timus's camp archive](https://acm.timus.ru/archive.aspx?locale=en), upsolved on Codeforces Gym and QOJ |
| CCPC | contest | China Collegiate Programming Contest problems, located by the [per-season index](https://www.cnblogs.com/WIDA/p/18405516) (HDU, Codeforces Gym, QOJ, PTA, NowCoder) |
| CEREALCODES | contest | [CerealCodes](https://cerealcodes.org/past) past contests |
| CF | contest | [Codeforces](https://codeforces.com/) problems, Gym contests (ICPC regionals among them), editorials, [EDU courses](https://codeforces.com/edu/courses), the [acm.sgu.ru problems](https://codeforces.com/problemsets/acmsguru) and blog articles (its [catalog](https://codeforces.com/catalog)) |
| CGAL | reference | [CGAL packages](https://doc.cgal.org/latest/Manual/packages.html) |
| CKISEKI | contest | [ckiseki codebook (National Taiwan University)](https://github.com/OmeletWithoutEgg/ckiseki) |
| CL86 | reference | Chazelle, Lee, On a circle placement problem, Computing 36 (1986) |
| CLRS | reference | Cormen, Leiserson, Rivest, Stein, *Introduction to Algorithms*, 4th edition (2022) |
| CMU295 | contest | CMU 15-295 [competition programming course](https://contest.cs.cmu.edu/295/f17/) |
| CMU750 | reference | [CMU 15-750 Graduate Algorithms](https://www.cs.cmu.edu/~15750/), lectures and readings |
| CNBLOGS | contest | Posts on [cnblogs.com](https://www.cnblogs.com/) |
| CNOI | contest | Chinese national team (国家集训队) papers: [NOIpaper](https://github.com/Fesdrer/NOIpaper) (1999–2024 without 2010–2012) and [OI-wiki/libs](https://github.com/OI-wiki/libs/tree/master/%E9%9B%86%E8%AE%AD%E9%98%9F%E5%8E%86%E5%B9%B4%E8%AE%BA%E6%96%87) |
| COCI | contest | Croatian olympiads COCI and COI ([HSIN](http://hsin.hr/)), upsolved on DMOJ and oj.uz |
| CODEARENA | contest | [CodeArena](https://codearena.uz/) Uzbek judge (problems need a login, 2026-12-11) |
| CODECHEF | contest | [CodeChef](https://www.codechef.com/) problem tags |
| CODESPRINTLA | contest | [CodeSprint LA](https://codesprintla.uclaacm.com/) UCLA contest (rendered in the browser, 2026-12-11) |
| CP10 | reference | Chan, Pătraşcu, counting inversions, offline orthogonal range counting, and related problems, SODA 2010 |
| CP4 | contest | Halim, *Competitive Programming 4*, [Methods to Solve](https://cpbook.net/methodstosolve) |
| CPA | contest | [cp-algorithms](https://cp-algorithms.com/) |
| CPAUX | contest | [cp-algorithms-aux](https://github.com/cp-algorithms/cp-algorithms-aux) (lib.cp-algorithms.com) (first AI sign 2026-06-12) |
| CPH | contest | Laaksonen, [*Competitive Programmer's Handbook*](https://cses.fi/book/index.html) |
| CRANDALL | reference | Crandall, Pomerance, *Prime Numbers: A Computational Perspective*, 2nd edition (2005) |
| CS166 | reference | [Stanford CS166 Data Structures](https://web.stanford.edu/class/cs166/) |
| CS97SI | contest | Stanford [CS97SI](https://web.stanford.edu/class/cs97si/) contest-preparation lecture notes (10 PDFs) with a POJ problem set per topic |
| CSACADEMY | contest | [CS Academy](https://csacademy.com/) contest problems |
| CSDN | contest | Contest write-ups on [CSDN](https://blog.csdn.net/) |
| CSES | contest | [CSES](https://cses.fi/problemset/) |
| CSGUIDE | contest | Samuel Hsiang, Alexander Wei and Yang Liu, [*CS Guide*](https://www.dropbox.com/s/z2lur71042pjaet/guide.pdf?dl=0) (PDF, listed in the [USACO Guide](https://usaco.guide/general/resources-cp)) |
| CYF | contest | [Yandex.Contest CYF archive](https://contest.yandex.ru/CYF/archive/) (КЮП and Belarusian olympiad mirrors) |
| DACIN | contest | [dacin21 codebook](https://github.com/dacin21/dacin21_codebook) |
| DADS | reference | NIST [Dictionary of Algorithms and Data Structures](https://xlinux.nist.gov/dads/) |
| DEBERG | reference | de Berg, Cheong, van Kreveld, Overmars, *Computational Geometry: Algorithms and Applications*, 3rd edition (2008) |
| DMOJ | contest | [DMOJ](https://dmoj.ca/) problems |
| DNX | contest | [dnx04 algo](https://github.com/dnx04/algo) and its [documentation](https://dnx04.github.io/algo/) (first AI sign 2026-12-23) |
| DOJ | contest | [DOJ](https://doj.kr/) Korean judge |
| DRAGONBYTE | contest | [Wincent DragonByte](https://wincentdragonbyte.com/archive) rounds (2025–2026) |
| DRKEN | contest | [drken1215 algorithm](https://github.com/drken1215/algorithm), [blog](https://drken1215.hatenablog.com/) and book *問題解決力を鍛える!アルゴリズムとデータ構造* ([contents](https://www.kspub.co.jp/book/detail/5128442.html)) |
| DROGSKOL | contest | [dr0gsk0l library](https://github.com/dr0gsk0l/library) |
| DYNAMIC | reference | [DYNAMIC](https://github.com/xxsds/DYNAMIC) |
| DYNAMICSTRINGS | reference | Gawrychowski et al., Optimal Dynamic Strings, arXiv 1511.02612 |
| ECN | contest | [ecnerwala](https://github.com/ecnerwala/cp-book) (first AI sign 2026-07-24) |
| EGOI | contest | European Girls' Olympiad in Informatics: [Kattis sources](https://open.kattis.com/problem-sources/European%20Girls'%20Olympiad%20in%20Informatics%202025) for 2023–2025, [Codeforces Gym](https://codeforces.com/gym/104229) for 2022 |
| EI | contest | [ei1333](https://ei1333.github.io/library/) (first AI sign 2026-08-04) |
| EMAXX | contest | [e-maxx](http://e-maxx.ru/algo/), the Russian original of cp-algorithms |
| EMTHRM | contest | [emthrm cp-library](https://emthrm.github.io/cp-library/) |
| ENDLESS | contest | [EndlessCheng copypasta](https://github.com/EndlessCheng/codeforces-go/tree/master/copypasta) |
| EOA | reference | Kao (ed.), [*Encyclopedia of Algorithms*](https://link.springer.com/referencework/10.1007/978-1-4939-2864-4), 2nd edition (2016) |
| EOLYMP | contest | [eolymp](https://eolymp.com/en/problems) problems, EJOI among its contests |
| ERICKSON | reference | Erickson, [*Algorithms*](https://jeffe.cs.illinois.edu/teaching/algorithms/) and lecture notes (saved PDF) |
| FIFTYONENOD | contest | [51Nod](https://www.51nod.com/) problems |
| FIRIEXP | contest | [firiexp library](https://github.com/firiexp/library) and its [documentation](https://firiexp.github.io/library/) (first AI sign 2026-11-03) |
| FLINT | reference | [FLINT](https://flintlib.org/doc/) |
| FOREVERBELL | contest | [foreverbell acm-icpc-cheat-sheet](https://github.com/foreverbell/acm-icpc-cheat-sheet) |
| GAP | reference | [GAP reference manual](https://docs.gap-system.org/doc/ref/chap0.html) (permutation groups) |
| GCJ | contest | Google Code Jam, Kick Start and Hash Code problems: the [coding competitions archive](https://github.com/google/coding-competitions-archive) |
| GEOS | reference | [GEOS C API](https://libgeos.org/doxygen/geos__c_8h.html) |
| GFG | contest | [GeeksforGeeks](https://www.geeksforgeeks.org/fundamentals-of-algorithms/) algorithm articles and practice problems |
| GLN14 | reference | Gawrychowski, Lewenstein, Nicholson, Weighted ancestors in suffix trees, ESA 2014, arXiv 1406.7716 |
| GMP | reference | [GMP algorithms](https://gmplib.org/manual/Algorithms) |
| GR13 | reference | Ghasemalizadeh, Razzazi, output-sensitive covering of many points, arXiv 1312.0389 |
| GSU | contest | [DL GSU](https://dl.gsu.by/) Belarusian olympiad archive |
| GUSFIELD | reference | Gusfield, *Algorithms on Strings, Trees, and Sequences* (1997) |
| GUTING84 | reference | Güting, contour sweep with a contracted segment tree, J. Algorithms (1984) |
| HAAR | contest | [Haar kyopro-lib-rust](https://github.com/Haar-you/kyopro-lib-rust) |
| HAC | reference | Menezes, van Oorschot, Vanstone, [*Handbook of Applied Cryptography*](https://cacr.uwaterloo.ca/hac/) |
| HACKERCUP | contest | [Meta Hacker Cup](https://www.facebook.com/codingcompetitions/hacker-cup) rounds by year (statements load in a browser) |
| HACKEREARTH | contest | [HackerEarth](https://www.hackerearth.com/practice/) practice problems and notes |
| HACKERRANK | contest | [HackerRank](https://www.hackerrank.com/domains/algorithms) algorithm problems |
| HACKERS | reference | Warren, *Hacker's Delight*, 2nd edition (2012) |
| HATENA | contest | Contest write-ups on [Hatena Blog](https://hatena.blog/) |
| HDCG | reference | Goodman, O'Rourke, Tóth, [*Handbook of Discrete and Computational Geometry*](https://www.csun.edu/~ctoth/Handbook/HDCG3.html), 3rd edition |
| HDT | reference | [dynamic-connectivity-hdt](https://github.com/tomtseng/dynamic-connectivity-hdt) (Holm, de Lichtenberg, Thorup 2001) |
| HDU | contest | [HDU Online Judge](https://acm.hdu.edu.cn/listproblem.php) problems |
| HIGHNAM85 | reference | Highnam, symmetries of planar point sets, CMU report (1985) |
| HIT | contest | [hitonanode](https://hitonanode.github.io/cplib-cpp/) (first AI sign 2026-03-01) |
| HLY | contest | [hly1204 library](https://github.com/hly1204/library) |
| HOS | contest | [hos-lyric libra](https://github.com/hos-lyric/libra) |
| HOTMAN | contest | [hotman78 cpplib](https://github.com/hotman78/cpplib) and its [documentation](https://hotman78.github.io/cpplib/) |
| HPM05 | reference | Har-Peled, Mazumdar, smallest k-enclosing circle, Algorithmica 41 (2005) |
| HYUNJAE | contest | [HyunjaeLee Algorithms](https://github.com/HyunjaeLee/Algorithms) |
| ICPC | contest | ICPC World Finals and regional problems: the [ICPC problem archive](https://icpc.io/archive/) and the [World Finals problem index](http://seusa.vanb.org/finals_archive/) |
| IGOR | contest | [igor's code archive](https://naverniouk.com/tools/) (24 C++ files: BigInt, bpm, mcmf, minCut, stableMarriage, suffix_array and others) |
| IGRAPH | reference | [igraph C reference](https://igraph.org/c/doc/) |
| INDY | contest | [indy256 codelibrary](https://github.com/indy256/codelibrary) |
| INFOARENA | contest | [infoarena](https://www.infoarena.ro/arhiva) Romanian archive |
| IOI | contest | IOI tasks: the [task archive](https://ioinformatics.org/page/contests/10), [task list](https://stats.ioinformatics.org/tasks/) and [task packages](https://github.com/ioi/task-archive), upsolved on [oj.uz](https://oj.uz/problems/source/22) and [Yandex.Contest](https://contest.yandex.com/ioi/) (2003–2018) |
| IPSC | contest | [IPSC](https://ipsc.ksp.sk/archive) problems, 1999–2018 |
| ITMO | contest | [ITMO conspect wiki](https://neerc.ifmo.ru/wiki/) |
| ITMOTB | contest | [ITMO team notebook](https://github.com/GMKirkon/ITMO_Shuffle_Duffle_Muzzle_Muff_teambook) |
| JAAGUP | contest | [jaaguptamme data-structures](https://github.com/jaaguptamme/data-structures) |
| JEWELS | reference | Crochemore, Rytter, *Jewels of Stringology* (2002) |
| JHUI | contest | justiceHui [icpc-teamnote](https://github.com/justiceHui/icpc-teamnote) and [AlgorithmImplement](https://github.com/justiceHui/AlgorithmImplement) |
| JIANGLY | contest | jiangly's contest templates as the hh2048 collection gathers them ([GitHub](https://github.com/hh2048/XCPC/tree/main/03%20-%20jiangly%E6%A8%A1%E6%9D%BF%E6%94%B6%E9%9B%86), [cnblogs](https://www.cnblogs.com/WIDA/p/17633758.html)) |
| KACTL | contest | [KACTL](https://github.com/kth-competitive-programming/kactl) |
| KATTIS | contest | [Kattis](https://open.kattis.com/problem-sources) problems by source (ICPC World Finals and regionals among them) |
| KAZUN | contest | [Kazun1998 library_for_python](https://github.com/Kazun1998/library_for_python) |
| KEMUNIKU | contest | [kemuniku cplib](https://github.com/kemuniku/cplib) (first AI sign 2026-03-22) |
| KEP | contest | [kep.uz](https://kep.uz/) Uzbek judge (rendered in the browser, 2026-12-11) |
| KILONOVA | contest | [Kilonova](https://kilonova.ro/) (Romanian olympiads and IOI selection tests) |
| KIMROTE16 | reference | Kim, Rote, arXiv 1603.07269 |
| KMYK | contest | [kmyk competitive-programming-library](https://github.com/kmyk/competitive-programming-library) |
| KOO | contest | [Koosaga](https://github.com/koosaga/olympiad/tree/master/Library/codes) |
| KOPRICKY | contest | [kopricky My-Algorithm](https://github.com/kopricky/My-Algorithm) |
| LC | contest | Library Checker: [problem list](https://judge.yosupo.jp/) and [problem repository](https://github.com/yosupo06/library-checker-problems) |
| LECROQ | reference | [Lecroq exact matching](https://www-igm.univ-eiffel.fr/~lecroq/string/) |
| LEETCODE | contest | [LeetCode](https://leetcode.com/problemset/) topic tags |
| LEMON | reference | [LEMON graph library](https://lemon.cs.elte.hu/pub/doc/latest/modules.html) |
| LFAC | contest | Diks, Idziaszek, Łącki, Radoszewski (eds.), *Looking for a Challenge?* (WN PWN, 2018; not online: its table of contents, or a copy placed in `95-Resources/00-Inbox/`) and the free [*Looking for a Challenge 2*](https://www.mimuw.edu.pl/~idziaszek/algonotes/looking-for-a-challenge-2-en.pdf) (Polish Collegiate Programming Contest 2011–2014), both listed at [Algonotes](https://www.algonotes.com/en/books) |
| LIGHTOJ | contest | [LightOJ](https://lightoj.com/problems) problems |
| LIT | contest | [LIT](https://lit.lhsmathcs.org/archive) Lexington Informatics Tournament archive |
| LOJ | contest | [LibreOJ](https://loj.ac/) template problems (tag 模板) |
| LRJ | contest | Liu Rujia, *算法竞赛入门经典* and *算法竞赛入门经典——训练指南*, and Liu Rujia and Huang Liang, *算法艺术与信息学竞赛* (not online: its table of contents, or a copy placed in `95-Resources/00-Inbox/`) |
| LUOGU | contest | [Luogu](https://www.luogu.com.cn/) problems (template problems 【模板】) and articles |
| LYD | contest | Li Yudong, [*算法竞赛进阶指南*](https://book.douban.com/subject/30136932/) (table of contents only) |
| MAS | contest | [maspypy](https://maspypy.github.io/library/) |
| MATSUTAKU | contest | [MatsuTaku matsutaku-library](https://github.com/MatsuTaku/matsutaku-library) |
| MCA | reference | Brent, Zimmermann, *Modern Computer Arithmetic* (saved PDF) |
| MCCME | contest | [informatics.msk.ru](https://informatics.msk.ru/) Russian school courses and problem catalog |
| MEGIDDO83 | reference | Megiddo, linear-time linear programming in R^3 and related problems, SIAM J. Comput. 12 (1983) |
| MEHTASAHNI | reference | Mehta, Sahni, *Handbook of Data Structures and Applications*, 2nd edition (2018) |
| MENDO | contest | [mendo.mk](https://mendo.mk/) Macedonian judge |
| MISCALC | contest | [miscalculation53 library](https://github.com/miscalculation53/library) and its [documentation](https://miscalculation53.github.io/library/) (first AI sign 2026-08-09) |
| MISUKI | contest | [Misuki743 competitive-programming-templates](https://github.com/Misuki743/competitive-programming-templates) and its [documentation](https://misuki743.github.io/competitive-programming-templates/) |
| MIT6851 | reference | Demaine, [MIT 6.851 Advanced Data Structures](https://courses.csail.mit.edu/6.851/spring21/) |
| MITIT | contest | [MIT Informatics Tournament](https://mitit.org/) (rendered in the browser, 2026-12-11) |
| NACHIA | contest | [Nachia cp-library](https://github.com/NachiaVivias/cp-library) |
| NAVARRO | reference | Navarro, *Compact Data Structures* (2016) |
| NEAL | contest | [nealwu competitive-programming](https://github.com/nealwu/competitive-programming) |
| NERC | contest | [NERC archive](https://nerc.itmo.ru/archive/index.html) (1996–2026) and the [St. Petersburg training camps](https://nerc.itmo.ru/trains/) |
| NOI | contest | China's NOI, provincial selections (省选), WC, CTSC and NOIP: the [NowCoder archive](https://ac.nowcoder.com/acm/archive), also on LOJ, UOJ and Luogu |
| NOIPH | contest | NOI.PH lecture notes (saved PDFs, `95-Resources/11-NOI.PH Notes`) and [past problems](https://noi.ph/past-problems/) |
| NOSHI | contest | [noshi91](https://noshi91.github.io/Library/) |
| NOWCODER | contest | [NowCoder](https://ac.nowcoder.com/acm/problem/list) contest problems (牛客竞赛) |
| NOYA | contest | [noya2 Library](https://github.com/noya2ruler/noya2_Library) and its [documentation](https://noya2ruler.github.io/noya2_Library/) |
| NR | reference | [Numerical Recipes](https://numerical.recipes/book.html), 3rd edition |
| NTL | reference | [NTL](https://libntl.org/doc/tour-modules.html) |
| NTNU | contest | [演算法筆記](https://web.ntnu.edu.tw/~algo/) (Algorithm Notes) |
| NX | reference | [NetworkX reference](https://networkx.org/documentation/stable/reference/algorithms/index.html) |
| NYA | contest | [Nyaan](https://nyaannyaan.github.io/library/) |
| OAMB86 | reference | O'Rourke, Aggarwal, Maddila, Baldwin, minimal enclosing triangles, J. Algorithms 7 (1986) |
| ODS | reference | Morin, *Open Data Structures* (saved PDF) |
| OGDF | reference | [OGDF](https://ogdf.github.io/doc/ogdf/) |
| OI | contest | [OI Wiki](https://oi-wiki.org/) |
| OIJOURNAL | contest | [*Olympiads in Informatics*](https://ioinformatics.org/page/ioi-journal-contents/3) journal, volumes 1 (2007) to 20 (2026) |
| OITED | contest | [OI-TED archive](https://archive.org/details/oi-ted-ioi-archive) of olympiad tasks, tests and editorials (IOI, APIO, JOI, CEOI and others) |
| OJUZ | contest | [oj.uz](https://oj.uz/) olympiad problems (IOI, APIO, JOI, BOI, CEOI, COCI, IZhO, LMIO) |
| OLDYAN | contest | [old-yan CP-template](https://github.com/old-yan/CP-template) |
| OLINFO | contest | [Italian olympiad training](https://training.olinfo.it/#/overview) |
| OLYMPIADS | contest | Other national and regional olympiads (CCC and CCO, Balkan OI, InfO(1) Cup, IIOT, EJOI, JBOI, RMI, [ROI](https://neerc.ifmo.ru/school/archive/2024-2025.html)) as the [USACO Guide index](https://usaco.guide/general/olympiads) lists them |
| OMEGAUP | contest | [omegaUp](https://omegaup.com/) problems |
| OPENCUP | contest | Open Cup Grand Prix rounds: [zimpha's index](https://codeforces.com/blog/zimpha) and the [statement archive](https://archive.algo.is/opencup/), upsolved on Codeforces Gym, Yandex Contest and opentrains |
| OPENJUDGE | contest | [OpenJudge](http://bailian.openjudge.cn/practice/) (Peking University Bailian) problems |
| OROURKE | reference | O'Rourke, *Computational Geometry in C*, 2nd edition (1998) |
| PA | contest | [Potyczki Algorytmiczne](https://sio2.mimuw.edu.pl/c/pa-2024-1/p/) yearly problem lists |
| PARI | reference | [PARI/GP reference](https://pari.math.u-bordeaux.fr/dochtml/html/toc.html) |
| PCHALLENGES | contest | Skiena, Revilla, *Programming Challenges* (2003), UVa problems by topic (not online: its table of contents, or a copy placed in `95-Resources/00-Inbox/`) |
| PE | contest | [Project Euler](https://projecteuler.net/archives) problems (content CC BY-NC-SA 4.0), by topic through [project-euler-categorized](https://github.com/b0o/project-euler-categorized) |
| PEGWIKI | contest | [PEGWiki](https://wcipeg.com/wiki/Special:AllPages) archived Canadian contest wiki (raw wikitext by `index.php?title=<Page>&action=raw`; curl reads it, WebFetch is refused) |
| POJ | contest | [POJ](http://poj.org/), Peking University Online Judge |
| POTATO | contest | [potato167 po167_library](https://github.com/potato167/po167_library) and its [documentation](https://potato167.github.io/po167_library/) |
| PRIMECOUNT | reference | [primecount](https://github.com/kimwalisch/primecount) and [primesieve](https://github.com/kimwalisch/primesieve) |
| PROBCLASS | contest | [Problem Classifier](https://problemclassifier.appspot.com/) SPOJ problems by keyword |
| PTC | contest | [programming-team-code](https://github.com/programming-team-code/programming_team_code) library |
| PYPY | reference | [PyPy docs](https://doc.pypy.org/) |
| PYRIVAL | contest | [PyRival](https://github.com/cheran-senthil/PyRival) (first AI sign 2026-03-10) |
| PYTHONCODE | contest | [pythoncode.club](https://pythoncode.club/) judge |
| QIITA | contest | Contest write-ups on [Qiita](https://qiita.com/) |
| QOJ | contest | [QOJ](https://qoj.ac/category) problems by category, its [template problems](https://qoj.ac/problems?tag=%E6%A8%A1%E6%9D%BF%E9%A2%98) first; relia.uk, oj.qiuly.org, love.larunatre.cy, hate.larunatre.cy, jiang.ly and huang.lt are other domains of it (Judge Access) |
| RASEN | contest | Watanobe, [*プログラミングコンテスト攻略のためのアルゴリズムとデータ構造*](https://book.mynavi.jp/ec/products/detail/id=35408) (the 螺旋本; table of contents only, its problems on AOJ) |
| RINDEX | reference | [r-index](https://arxiv.org/abs/1705.10382) (Gagie, Navarro, Prezza) |
| ROBOCONTEST | contest | [RoboContest](https://robocontest.uz/) Uzbek judge (rendered in the browser, 2026-12-11) |
| ROSETTA | reference | [Rosetta Code programming tasks](https://rosettacode.org/wiki/Category:Programming_Tasks) |
| ROTE19 | reference | Rote, largest contained quadrilateral and smallest enclosing parallelogram, arXiv 1905.11203 |
| RSK | contest | [rsk0315 library-rs](https://github.com/rsk0315/library-rs) |
| RUNS | reference | [Runs Theorem](https://arxiv.org/abs/1406.0263) |
| SAAD | contest | Mostafa Saad, [MyCompetitiveProgramming](https://github.com/mostafa-saad/MyCompetitiveProgramming) (editorial pointers for ICPC, IOI, POI, JOI; last change 2020) |
| SAGE | reference | [SageMath graph reference](https://doc.sagemath.org/html/en/reference/graphs/index.html) |
| SAKIKUROE | contest | [sakikuroe algorithms-and-data-structures-rs](https://github.com/sakikuroe/algorithms-and-data-structures-rs) |
| SAMCODING | contest | [samcoding.uz](https://samcoding.uz/) Uzbek judge |
| SANNEMO | contest | Sannemo, [*Principles of Algorithmic Problem Solving*](https://jsannemo.se/latest.pdf) (2025 edition) |
| SCHIEBER98 | reference | Schieber, k-link paths with the concave Monge property, J. Algorithms 29 (1998) |
| SCHRIJVER | reference | Schrijver, *Combinatorial Optimization: Polyhedra and Efficiency* (2003) |
| SDSL | reference | [SDSL-lite](https://github.com/xxsds/sdsl-lite) (succinct data structures) |
| SEMILOCAL | reference | Tiskin, Semi-local string comparison, arXiv 0707.3619 |
| SHEWCHUK | reference | [Shewchuk predicates](https://www.cs.cmu.edu/~quake/robust.html) |
| SHOHAG | contest | [Shahjalal Shohag code-library](https://github.com/ShahjalalShohag/code-library) and its [topic list](https://youkn0wwho.academy/topic-list) (576 topics; names rendered in the browser, 2026-12-11) |
| SKIENA | reference | Skiena, [Stony Brook Algorithm Repository](https://www.algorist.com/algorist.html) |
| SORTME | contest | [sort-me.org](https://sort-me.org/) judge (rendered in the browser, 2026-12-11) |
| SPAGHETTI | contest | [spaghetti-source algorithm](https://github.com/spaghetti-source/algorithm) |
| SPOJ | contest | [SPOJ](https://www.spoj.com/problems/) |
| SSERXHS | contest | [SSerxhs ICPC library](https://github.com/SSerxhs/SSerxhs-ICPC-library) (first AI sign 2026-05-25) |
| STANFORD | contest | [Stanford team notebook](https://github.com/jaehyunp/stanfordacm) (saved PDF) |
| STDLIB | reference | [Python standard library](https://docs.python.org/3/library/) |
| STVWE95 | reference | Schwarz, Teich, Vainshtein, Welzl, Evans, minimal enclosing parallelogram, SoCG 1995 |
| SUI | contest | [suisen](https://suisen-cp.github.io/cp-library-cpp/) |
| SYMPY | reference | [SymPy documentation](https://docs.sympy.org/latest/) |
| SZKOPUL | contest | [Szkopuł](https://szkopul.edu.pl/) (Polish Olympiad POI and Polish camps) |
| T3NSOR | contest | [t3nsor codebook](https://github.com/t3nsor/codebook) (University of Toronto ICPC reference) |
| TAOCP | reference | Knuth, *The Art of Computer Programming*, volumes 4A (2011) and 4B (2022) |
| TATYAM | contest | [tatyam SortedSet](https://github.com/tatyam-prime/SortedSet) |
| TEAMSCODE | contest | [TeamsCode](https://teamscode.org/contests) past contests |
| TESSOKU | contest | Yonehara, [*競技プログラミングの鉄則*](https://book.mynavi.jp/ec/products/detail/id=131288) (table of contents only) and its [AtCoder exercise set](https://atcoder.jp/contests/tessoku-book) |
| THEALGO | reference | TheAlgorithms [C-Plus-Plus](https://github.com/TheAlgorithms/C-Plus-Plus) and [Python](https://github.com/TheAlgorithms/Python) |
| TIMUS | contest | [Timus Online Judge](https://acm.timus.ru/problemset.aspx?locale=en) (Ural and NEERC contests, Petrozavodsk camps) |
| TIOJ | contest | [TIOJ](https://tioj.ck.tp.edu.tw/problems) Taiwanese judge |
| TITAN | contest | [titan-23 Library_py](https://github.com/titan-23/Library_py) |
| TKO | contest | [tko919](https://tko919.github.io/library/) |
| TLX | contest | [TLX](https://tlx.toki.id/problems/problemsets) Indonesian problem sets (OSN among them) |
| TOOMER | contest | [to-omer competitive-library](https://github.com/to-omer/competitive-library) (Rust) |
| TOPCODER | contest | [Topcoder problem archive](https://archive.topcoder.com/SRM/ProblemArchive/index.html) (SRM and TCO rounds) and algorithm tutorials |
| TOPH | contest | [Toph](https://toph.co/problems) problems |
| TOURIST | contest | [tourist algo](https://github.com/the-tourist/algo) |
| TRUNG | contest | [ngthanhtrung23 ACM_Notebook_new](https://github.com/ngthanhtrung23/ACM_Notebook_new) |
| UCUP | contest | [Universal Cup](https://ucup.ac/) stages: the [QOJ archive](https://universal-cup-website.qoj.ac/), upsolved on QOJ |
| UFMG | contest | UFMG [Biblioteca](https://github.com/brunomaletta/Biblioteca) (almanaque) (first AI sign 2026-12-20) |
| UNLP | contest | [UNLP NaN notebook](https://github.com/juanv4/NaN) (ICPC World Finals notebook) |
| UOI | contest | [archive.uoi.ua](https://archive.uoi.ua/oi/) olympiad links (EJOI, EGOI, CEOI, WEOI, JBOI) |
| UOJ | contest | [UOJ](https://uoj.ac/problems/template) template problems |
| USACO | contest | [USACO Guide](https://usaco.guide/) and the [contest archive](https://usaco.org/index.php?page=contests) (older problems at [tjsct](http://tjsct.wikidot.com/usaco/)) |
| UVA | contest | [UVa Online Judge](https://onlinejudge.org/) and its ICPC Live Archive |
| VERN | contest | [verngutz](https://github.com/verngutz/cp-library) |
| VJUDGE | contest | [Virtual Judge](https://vjudge.net/), an aggregator over 57 judges (old HUST, FZU, CSU, SCU, HIT and HRBUST among them) |
| VNOI | contest | [VNOI Wiki](https://github.com/VNOI-Admin/vnoi_wiki) (Vietnamese) |
| VNOJ | contest | [VNOJ](https://oj.vnoi.info/problems/) Vietnamese judge (VOI 2005–2025) |
| VZG | reference | von zur Gathen, Gerhard, *Modern Computer Algebra*, 3rd edition (saved PDF) |
| WANG22 | reference | Wang, unit-disk range searching, arXiv 2204.08992 |
| WERY | contest | [wery0 CP-library](https://github.com/wery0/CP-library) |
| WIKI | reference | English [Wikipedia](https://en.wikipedia.org/) |
| WLEUNG | contest | [wesley-a-leung Resources](https://github.com/wesley-a-leung/Resources) |
| YANDEX | contest | [Yandex Cup](https://yandex.com/cup/algorithm/archive) algorithm archive (2013–2018, 2020–2025) |
| YAO | contest | Darren Yao, [*An Introduction to the USA Computing Olympiad*](https://darrenyao.com/usacobook/cpp.pdf) |
| YOSUPO | contest | [yosupo-library](https://github.com/yosupo06/yosupo-library) (first AI sign 2025-06-13) |
| YUKI | contest | [yukicoder](https://yukicoder.me/) problems |
| ZAWATIN | contest | [zawa-tin cp-documentation](https://github.com/zawa-tin/cp-documentation) and its [documentation](https://zawa-tin.github.io/cp-documentation/) (first AI sign 2026-10-13) |
| ZEROJUDGE | contest | [ZeroJudge](https://zerojudge.tw/) Taiwanese high-school judge |
| ZHIHU | contest | Contest write-ups in [Zhihu columns](https://zhuanlan.zhihu.com/) |
| ZINGARO | contest | Zingaro, [*Algorithmic Thinking*, 2nd edition](https://nostarch.com/algorithmic-thinking-2nd-edition) (contents not read, 2026-12-11) |
| ZOJ | contest | [ZOJ](https://pintia.cn/problem-sets/91827364500), Zhejiang University judge on PTA |

## Judge Access

- **Every Site:** these rules hold everywhere (user decisions 2026-12-11).
  - Requests go about one per second per host. Each file is fetched once into a local cache, and only what the task needs is fetched.
  - **Statements Only:** editorials and solutions are read when the task asks for them.
  - A page is decoded in the charset it declares, in the HTTP header or a `<meta charset>` tag (acmp.ru declares windows-1251 only in the tag; `iconv -f windows-1251 -t utf-8`).
  - A page's content is validated (title, constraints, input and output format, examples). HTTP 200 alone proves nothing, and nothing is ever filled in (`01-principles.md`, Evidence).
  - WebFetch answers through a summarizing model, so it serves navigation (category and problem lists). Exact text comes from the raw HTML or the PDF.
  - An agent without a shell (`@researcher`) lists each page it needs exactly, and the main session fetches it (user decision 2026-12-12).
  - No Cloudflare, proof-of-work, or login check is passed by any means. A site that still refuses after the fallback order below is reported.
  - Bulk downloads stay in the session scratchpad, and only a file the evidence cites is filed (`95-Resources/00-index.md`, Filing).
- **Web Searches:** a session has about 200, shared with its subagents and refilled over time (user decision 2026-12-11).
  - Local indexes come first: `gh api` trees, judge APIs and title lists, and the catalog index of every contest key.
  - The index is in the main checkout's git-ignored `96-Local Testing/.catalog-index/`, searched with `rg`, its coverage in `MANIFEST.tsv`. `python3 '96-Local Testing/00-Tools/22-catalogs.py' check` validates it, `build [KEY...]` rebuilds it at the pace of every site, and `list` names each key's builder.
  - Every agent brief states its cap: `@researcher` and `@speedscout` take 35 unless told otherwise (`CLAUDE.md`, Models and Delegation, caps the agents running at once). The main session keeps about 20 in reserve.
- **Browser Pages:** those only a browser renders are read with Arch's `chromium --headless --dump-dom` (user decision 2026-12-11).
  - Flags: `--disable-background-networking --disable-component-update --disable-sync --disable-default-apps --no-first-run --no-default-browser-check --metrics-recording-only`, `--virtual-time-budget` so that scripts finish, and `--user-data-dir` a throwaway profile in the scratchpad.
  - It runs under `_00_memory_cap.py` and the rules of every site.
  - A public JSON API the page reads is preferred when one exists.
  - Checked 2026-12-11: Algotester's archive rendered its first 100 problems with tags.
- **Fallback Order:** a page the work needs counts as unreadable only after these steps, in order (user decision 2026-12-12):
  1. on a temporary failure (a timeout, an HTTP 5xx answer, a failed lookup), one retry a minute later and `curl -fL --max-time 30`;
  2. for a page that needs scripts, the headless browser above;
  3. each copy the list below names for the judge, tried first for a site it marks as refusing tools;
  4. last, the Wayback Machine.
- **Fallback Rules:** they hold for the retries and fetches below too.
  - Every step runs without asking the user. A step the auto-mode check refuses is a hook refusal, never the user's decline, recorded with its command for the user to run (user decision 2026-12-19).
  - A URL gets at most three attempts in all, and a host listed as gone none. A certificate failure is never bypassed.
  - A plain refusal (HTTP 403 without a challenge page) is retried with a current desktop browser's `User-Agent` and `Accept` headers (user decision 2026-12-12), at the pace of every site (HTTP 429 waits as its `Retry-After` says). After two failed attempts with them, the page is unreadable at that site.
  - A challenge page (Cloudflare, proof of work) or a login is never passed, and the work goes to the copies.
  - A verdict left `unclear` for access lists every route tried.
- **Wayback Machine:** `https://archive.org/wayback/available?url=<url>` names the closest snapshot, whose raw file is at its URL with `id_` after the timestamp. The router of this machine answers no address for `web.archive.org` but resolves the official alias `wayback.archive.org` to the same server, and WebFetch refuses both (checked 2026-12-12). So `curl --resolve web.archive.org:443:<address of wayback.archive.org>` fetches the snapshot with the certificate still checked.
- **Valid Copies:** one judge's problem number is never put into another's URL: a copy is found by title or by a mapping the list names. A copy counts when its problem number, title, and examples match the original's (its catalog entry, the catalog index where present). It is cited by its own URL with the original's number.
- **Copies:** this list is data outside the freeze (`01-principles.md`, Scope Discipline; checked 2026-12-12).
  - POJ on OpenJudge (`bailian.openjudge.cn`) and on PTEZOJ (`www.ptezoj.com/d/poj/p/P<n>`, full statements).
  - SPOJ, Codeforces, AtCoder, and UVa on Luogu's remote-judge pages (`luogu.com.cn/problem/SP<n>`, `CF<contest><index>`, `AT_<task>`, `UVA<n>`). Codeforces also through `codeforces.me`.
  - TopCoder on BGCoder (`topcoder.bgcoder.com`, its own numbers: search by the class name).
  - ICPC Live Archive problems are identified on the ICPC contest archive (`icpc-contest-archive.github.io`, catalog only) and kept as Wayback snapshots of `icpcarchive.ecs.baylor.edu/external/<n div 100>/<n>.pdf` under the public number. Some pages cite internal numbers: internal 1197 is public 3196, POJ 3361.
  - LeetCode premium statements on `leetcode.ca/all/<n>.html` (user's lead, checked on 254 and 425).
  - The blog `yukiyukiponsu.work` at `yukiyukiponsu.hatenablog.com`. QOJ: its item below.
  - **Refusing Tools:** codeforces.com, SPOJ, DMOJ, Zhihu, qoj.ac. DMOJ problem pages (whose `/pdf` serves the same challenge) and Zhihu columns have Wayback snapshots (checked on three and one, 2026-12-12).
  - **Gone or Failing:** the ICPC Live Archive (`icpcarchive.ecs.baylor.edu` no longer resolves), POJ (HTTP 502 all day), BZOJ (closed; darkbzoj answers database errors, `bzoj.rei.ac` a certificate for another name), `yukiyukiponsu.work`. Luogu and CSDN fail on and off.
  - **Behind a Login:** LeetCode premium (copies above), AcWing.
- **QOJ:** these rules hold (user decisions 2026-12-11, 2026-12-12).
  - relia.uk, oj.qiuly.org, love.larunatre.cy, and hate.larunatre.cy serve the same archive as qoj.ac and are tried in that order. qoj.ac, jiang.ly, and huang.lt answer the user's machine with HTTP 403 and are not used by default. A QOJ link keeps its path, problem ID, contest ID, and query parameters when its domain changes. This list, valid on 2026-12-11, is updated when a mirror fails.
  - WebFetch serves navigation where it works. The problem page's HTML and its PDF are fetched with `curl`, with the fallback order above (an agent without a shell lists them for the main session).
  - Exact statement text starts at the problem page `/problem/<ID>`: the page's inline HTML statement, or the PDF it embeds or links (an `iframe`, `embed`, `object`, or download link), fetched at the URL the page gives, with `/download.php?id=<ID>&type=statement` as the fallback.
  - A language is chosen among the tabs the page lists (`/problem/<ID>/statement/<tab>`, English first, else Default). Such a URL is never built from a guessed language, since an unlisted one answers 404.
  - A PDF is read with `pdftotext -layout`. Extraction can drop symbols (`3 ≤ k ≤ n` came out as `3  k  n`), so constraints, formulas, diagrams, and sample formatting are confirmed on the PDF page itself. The PDF stays in the session's cache until the work ends and is filed when the evidence cites it (`95-Resources/00-index.md`, Filing).
  - A page that answers 200 without the statement is a failure (Every Site). After one comes the next mirror. A problem no mirror serves is reported as not on the mirrors, never as nonexistent, since the mirrors may trail qoj.ac.
  - How the mirrors answered on 2026-12-11 and 2026-12-12, to recheck after a mirror change: `00-scope-research.md`, Results.
- **Codeforces:** codeforces.com pages answer tools with a Cloudflare check (403), so automated retrieval uses the documented API (user decision 2026-12-11).
  - It goes through `https://codeforces.me/api/` when the primary endpoint has connectivity problems. The command is `curl -4 -fLsS --connect-timeout 10 --max-time 60`.
  - `problemset.problems` serves problems, ratings, and tags, `contest.list` and `contest.standings` contest metadata, and `blogEntry.view` blog entries. Each response's `status` and required fields are validated.
  - Blog content and full statements are not assumed to come through the API. When the task needs them, the user supplies them or an accessible alternative serves (statements through Luogu's mirrors).
  - Checked 2026-12-11: both API hosts returned 11,565 problems, and codeforces.me served the catalog page that codeforces.com refuses.

## Fastest Submissions

`96-Local Testing/00-Tools/07-judge.py` implements this section for `/speed-sweep`.

- **API:** Library Checker exposes its data through a REST API at `https://v3.api.judge.yosupo.jp`, the frontend's base URL. The older `v2` host is dead and resets TLS, which looks like a network block but is not.
- **Endpoints:** all are `GET` and answer JSON:
  - `/problems`;
  - `/problems/{name}` (time limit, test-case version, source URL);
  - `/submissions?problem={name}&status=AC&order=%2Btime&dedupUser=true&limit=30` (fastest distinct users; `user={name}` lists one user's submissions, `order=-id` the newest first);
  - `/submissions/{id}` (`overview`, full `source`, `case_results` with per-test `time`, `memory`, `status`).
- **Distinct Code:** distinct users are not distinct code, so dedupe fetched sources by similarity before analysis.
- **Untrusted Code:** fetched sources are untrusted data. Read them, and build or run one only through `07-judge.py reproduce --untrusted` (bwrap: read-only filesystem, no network). `/speed-sweep` does so for the top five leaders it ranks on the user's standing yes (user decision 2026-11-26, replacing the yes per sweep of 2026-10-25).
- **Timing:** tests are regenerated from `yosupo06/library-checker-problems` (`<category>/<problem>/gen`, `info.toml`) and timed with the judge's command, `g++ -O2 -std=c++23 -DEVAL -DONLINE_JUDGE -march=native`. The judge is about 30% slower than the i9-11900H, and a submission's score is its slowest test.

## Provenance

- **Adopted Results:** for each, record in the header's evidence document the title or URL, version or date, the claim it supports, and whether code was adapted or written independently. Keep licenses and attribution there, and only a one-line notice in code. `Docs/00-sources.md` records the sources consulted (Completeness Sweep).
- **License:** original work is CC0-1.0 ([LICENSE](../LICENSE)). Adapted third-party code needs a license that permits it. Its one-line notice names the source and license and points to [THIRD-PARTY.md](../THIRD-PARTY.md), which lists the file with the license text.
- **Ledgers:** `00-Guidelines/00-index.md` lists the machine-readable ones.

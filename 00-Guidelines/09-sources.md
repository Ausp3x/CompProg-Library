# Research and Provenance

Read for completeness research, provenance questions or adapting external code. A source list is a search plan, not a record of reading (`01-principles.md`, Evidence).

## Completeness Sweep

For a family, compare the inventory row against each catalog below, add every public operation found there that fits the family and every algorithm `01-principles.md` (Priority) admits for its profile, and record each source consulted in the folder's `Docs/00-sources.md` with a precise URL and the date.

| Area | Catalogs (Source Keys) |
|---|---|
| All | LC, CPA, ACL, KACTL, OI, CSES, BOJ, LOJ, ITMO, EMAXX, WIKI (List of algorithms, List of data structures), DADS, TAOCP, CLRS, EOA, ALGOWIKI |
| Judges and curricula | AOJ, ATCODER, CODECHEF, CP4, LEETCODE, NOIPH, PE, ROSETTA, USACO, VNOI, QOJ, SPOJ, YUKI, CMU750 |
| Japanese libraries | NYA, MAS, EI, SUI, HIT, TKO, NOSHI, BEET, NACHIA, HOS, KOPRICKY, DRKEN, ANQOOQIE, TOOMER, RSK |
| Other libraries | KOO, ECN, VERN, PYRIVAL, SHOHAG, BENQ, UFMG, TRUNG, SPAGHETTI, OLDYAN, ENDLESS, JHUI, CPAUX, DACIN, INDY, ITMOTB, TITAN, THEALGO |
| Arithmetic and algebra | GMP, FLINT, NTL, MCA, PARI, PRIMECOUNT, VZG, ARNDT, HAC, GAP, CRANDALL |
| Geometry | CGAL, SHEWCHUK, BOOST (Geometry), GEOS, DEBERG, OROURKE, HDCG |
| Graphs and structures | NX, OGDF, DYNAMIC, LEMON, IGRAPH, SAGE, SDSL, MIT6851, CS166, NAVARRO, MEHTASAHNI, AMO, SKIENA, SCHRIJVER |
| Strings | LECROQ, RUNS, RINDEX, SDSL, GUSFIELD, JEWELS |
| Performance | ALG, PYPY, HACKERS, ARNDT, saved *Optimizing C++*, *Microarchitecture*, *Instruction tables* |

A source is a catalog when it names operations itself (a tag or template-problem list, a library index, a table of contents) and a sample of it held a contest operation that neither the library nor another catalog had; a book whose table of contents alone is free is swept by it, and its body is asked of the user where an operation needs it. The [2026-11-27 survey](<23-Sweep Ledgers/Docs/00-catalog-survey.md>) records every source weighed and its verdict (user decision 2026-11-27); the candidates its samples found were applied the same day, and those of the sources the user then placed on 2026-11-28 ([omissions.md](<23-Sweep Ledgers/omissions.md>), Recorded Decisions; user decision 2026-11-28).

Saved PDFs are indexed in [95-Resources](../95-Resources/00-index.md); a source that cannot be opened is asked of the user (`01-principles.md`, Evidence). `OLD` and `97-Legacy` are behavioral references, never specifications. `ProgVar.pdf` and `frankenstein.pdf` are excluded by decision.

## Source Keys

A row without an evidence link names the sources of its operations in its Status cell by these keys, each optionally followed by a parenthesized detail (`KACTL (SolveLinearBinary)`); `03-consistency.py` rejects any other key. A key records where the operations were compared, never correctness evidence or adopted code. Each key is a contest catalog (a judge's problems, a contest library or notebook, a contest wiki) or a reference (any other library, textbook, paper or encyclopedia; `01-principles.md`, Completeness, user decision 2026-12-11); restructure R3 marks each key in the table and opens the searchable backlog ledger under `23-Sweep Ledgers/` for candidates only references show, which until then `@researcher` and the sweeps report under `backlog`. A folder's `Docs/00-sources.md` records what it read under each key, and a new source gets its key here first. A review of these keys (user decision 2026-12-11) compares them against [clist.by's resources](https://clist.by/resources/), the Libraries section of the [Codeforces catalog](https://codeforces.com/catalog), [awesome-competitive-programming](https://github.com/lnishan/awesome-competitive-programming) and the [USACO Guide's olympiads page](https://usaco.guide/general/olympiads); every entry without a key is added or listed as left out with a reason, and the review's impact table (`01-principles.md`, Scope Discipline) names the lists compared.

| Key | Source |
|---|---|
| A2OJ | [A2OJ ladders and categories](https://a2oj.netlify.app/) as mirrored after a2oj.com closed (rating ladders 11–21, Div. 2 A–E ladders, about 47 topic categories linking CF, SPOJ, UVa, Timus and Live Archive); also [a2oj-clientside](https://earthshakira.github.io/a2oj-clientside/server/Ladders.html) |
| ACL | [AtCoder Library](https://github.com/atcoder/ac-library) |
| ACLPY | [ac-library-python](https://github.com/not522/ac-library-python) |
| ACMP | [acmp.ru](https://acmp.ru/index.asp?main=tasks) Russian school problems |
| ACMU | [acmu.ru](https://acmu.ru/) Yugra olympiad archive |
| ACWING | [AcWing](https://www.acwing.com/problem/) problems, template problems and 进阶指南 exercises (statements need a login) |
| ALG | [Algorithmica](https://en.algorithmica.org/) |
| ALGOIS | [archive.algo.is](https://archive.algo.is/) statement mirror (camps, Google, ICPC, IOI, Open Cup) and the [T-414-ÁFLV course](https://algo.is/competitive-programming-course/) (12 lectures with Kattis problems) |
| ALGOLEAGUE | [AlgoLeague](https://algoleague.com/) problems (rendered in the browser, 2026-12-11) |
| ALGOSPOT | [Algospot](https://algospot.com/judge/problem/list/) Korean judge |
| ALGOTESTER | [Algotester](https://algotester.com/en/ArchiveProblem) Ukrainian problem archive (rows rendered in the browser, 2026-12-11) |
| ALGOWIKI | [MIT Algorithm Wiki](https://algorithm-wiki.org/families), problem families |
| AMO | Ahuja, Magnanti, Orlin, *Network Flows: Theory, Algorithms, and Applications* (1993) |
| ANQOOQIE | [anqooqie proconlib](https://github.com/anqooqie/proconlib) |
| ANTBOOK | Akiba, Iwata, Kitagawa, *プログラミングコンテストチャレンジブック* (挑战程序设计竞赛, the Ant book) (not online: its table of contents, or a copy placed in `95-Resources/00-Inbox/`) |
| AOJ | [Aizu Online Judge](https://onlinejudge.u-aizu.ac.jp/courses/list) courses (ALDS1, DSL, GRL, CGL, NTL, DPL) |
| ARNDT | Arndt, [*Matters Computational*](https://www.jjj.de/fxt/) (fxtbook) |
| AST94 | Aggarwal, Schieber, Tokuyama, minimum-weight k-link paths with the concave Monge property, DCG (1994) |
| ATCODER | [AtCoder](https://atcoder.jp/) problems and editorials (EDPC, TDPC, Typical 90), indexed by [AtCoder Problems](https://kenkoooo.com/atcoder/) |
| AUDIT | Candidate list supplied with the Graphs rewrite task of 2026-10-06 (`04-Graphs/Docs/00-sources.md`) |
| BCW | [BCW codebook](https://github.com/chmnchiang/bcw_codebook) (National Taiwan University ICPC team) |
| BEECROWD | [beecrowd](https://judge.beecrowd.com/) (formerly URI) problems |
| BEET | [beet-aizu library](https://beet-aizu.github.io/library/) |
| BENDER02 | Bender, Cole, Demaine, Farach-Colton, Zito, order maintenance, ESA 2002 |
| BENQ | [Benq cp-notebook](https://github.com/bqi343/cp-notebook) |
| BFC04 | Bender, Farach-Colton, The Level Ancestor Problem simplified, TCS (2004) |
| BKPR21 | Belazzougui, Kosolobov, Puglisi, Raman, Weighted Ancestors in Suffix Trees Revisited, CPM 2021 |
| BOJ | [Baekjoon Online Judge tags](https://www.acmicpc.net/problem/tags) (the solved.ac taxonomy) |
| BOOST | [Boost C++ Libraries documentation](https://www.boost.org/doc/libs/) (Graph, Math, Geometry) |
| BPR17 | Barbay, Pérez-Lantero, Rojas-Ledesma, depth distribution in high dimensions, arXiv 1705.10022 |
| BSU | [acm.bsu.by](https://acm.bsu.by/) Belarusian State University judge (problems need a login, 2026-12-11) |
| BZOJ | The historical Chinese OI archive BZOJ, on the [Hydro mirror](https://hydro.ac/d/bzoj/) and [DarkBZOJ](https://darkbzoj.cc/) |
| CALICO | [CALICO](https://calico.cs.berkeley.edu/problems/) Berkeley contest problems with tests and solutions |
| CAMPS | Training camps, Petrozavodsk first: [zimpha's contest index](https://codeforces.com/blog/zimpha) and [Timus's camp archive](https://acm.timus.ru/archive.aspx?locale=en), upsolved on Codeforces Gym and QOJ |
| CCPC | China Collegiate Programming Contest problems, located by the [per-season index](https://www.cnblogs.com/WIDA/p/18405516) (HDU, Codeforces Gym, QOJ, PTA, NowCoder) |
| CEREALCODES | [CerealCodes](https://cerealcodes.org/past) past contests |
| CF | [Codeforces](https://codeforces.com/) problems, Gym contests (ICPC regionals among them), editorials, [EDU courses](https://codeforces.com/edu/courses), the [acm.sgu.ru problems](https://codeforces.com/problemsets/acmsguru) and blog articles (its [catalog](https://codeforces.com/catalog)) |
| CGAL | [CGAL packages](https://doc.cgal.org/latest/Manual/packages.html) |
| CL86 | Chazelle, Lee, On a circle placement problem, Computing 36 (1986) |
| CLRS | Cormen, Leiserson, Rivest, Stein, *Introduction to Algorithms*, 4th edition (2022) |
| CMU295 | CMU 15-295 [competition programming course](https://contest.cs.cmu.edu/295/f17/) |
| CMU750 | [CMU 15-750 Graduate Algorithms](https://www.cs.cmu.edu/~15750/), lectures and readings |
| CNBLOGS | Posts on [cnblogs.com](https://www.cnblogs.com/) |
| CNOI | Chinese national team (国家集训队) papers: [NOIpaper](https://github.com/Fesdrer/NOIpaper) (1999–2024 without 2010–2012) and [OI-wiki/libs](https://github.com/OI-wiki/libs/tree/master/%E9%9B%86%E8%AE%AD%E9%98%9F%E5%8E%86%E5%B9%B4%E8%AE%BA%E6%96%87) |
| COCI | Croatian olympiads COCI and COI ([HSIN](http://hsin.hr/)), upsolved on DMOJ and oj.uz |
| CODEARENA | [CodeArena](https://codearena.uz/) Uzbek judge (problems need a login, 2026-12-11) |
| CODECHEF | [CodeChef](https://www.codechef.com/) problem tags |
| CODESPRINTLA | [CodeSprint LA](https://codesprintla.uclaacm.com/) UCLA contest (rendered in the browser, 2026-12-11) |
| CP10 | Chan, Pătraşcu, counting inversions, offline orthogonal range counting, and related problems, SODA 2010 |
| CP4 | Halim, *Competitive Programming 4*, [Methods to Solve](https://cpbook.net/methodstosolve) |
| CPA | [cp-algorithms](https://cp-algorithms.com/) |
| CPAUX | [cp-algorithms-aux](https://github.com/cp-algorithms/cp-algorithms-aux) (lib.cp-algorithms.com) |
| CPH | Laaksonen, [*Competitive Programmer's Handbook*](https://cses.fi/book/index.html) |
| CRANDALL | Crandall, Pomerance, *Prime Numbers: A Computational Perspective*, 2nd edition (2005) |
| CS166 | [Stanford CS166 Data Structures](https://web.stanford.edu/class/cs166/) |
| CS97SI | Stanford [CS97SI](https://web.stanford.edu/class/cs97si/) contest-preparation lecture notes (10 PDFs) with a POJ problem set per topic |
| CSACADEMY | [CS Academy](https://csacademy.com/) contest problems |
| CSDN | Contest write-ups on [CSDN](https://blog.csdn.net/) |
| CSES | [CSES](https://cses.fi/problemset/) |
| CSGUIDE | Samuel Hsiang, Alexander Wei and Yang Liu, [*CS Guide*](https://www.dropbox.com/s/z2lur71042pjaet/guide.pdf?dl=0) (PDF, listed in the [USACO Guide](https://usaco.guide/general/resources-cp)) |
| CYF | [Yandex.Contest CYF archive](https://contest.yandex.ru/CYF/archive/) (КЮП and Belarusian olympiad mirrors) |
| DACIN | [dacin21 codebook](https://github.com/dacin21/dacin21_codebook) |
| DADS | NIST [Dictionary of Algorithms and Data Structures](https://xlinux.nist.gov/dads/) |
| DEBERG | de Berg, Cheong, van Kreveld, Overmars, *Computational Geometry: Algorithms and Applications*, 3rd edition (2008) |
| DMOJ | [DMOJ](https://dmoj.ca/) problems |
| DOJ | [DOJ](https://doj.kr/) Korean judge |
| DRAGONBYTE | [Wincent DragonByte](https://wincentdragonbyte.com/archive) rounds (2025–2026) |
| DRKEN | [drken1215 algorithm](https://github.com/drken1215/algorithm), [blog](https://drken1215.hatenablog.com/) and book *問題解決力を鍛える!アルゴリズムとデータ構造* ([contents](https://www.kspub.co.jp/book/detail/5128442.html)) |
| DYNAMIC | [DYNAMIC](https://github.com/xxsds/DYNAMIC) |
| DYNAMICSTRINGS | Gawrychowski et al., Optimal Dynamic Strings, arXiv 1511.02612 |
| ECN | [ecnerwala](https://github.com/ecnerwala/cp-book) |
| EGOI | European Girls' Olympiad in Informatics: [Kattis sources](https://open.kattis.com/problem-sources/European%20Girls'%20Olympiad%20in%20Informatics%202025) for 2023–2025, [Codeforces Gym](https://codeforces.com/gym/104229) for 2022 |
| EI | [ei1333](https://ei1333.github.io/library/) |
| EMAXX | [e-maxx](http://e-maxx.ru/algo/), the Russian original of cp-algorithms |
| EMTHRM | [emthrm cp-library](https://emthrm.github.io/cp-library/) |
| ENDLESS | [EndlessCheng copypasta](https://github.com/EndlessCheng/codeforces-go/tree/master/copypasta) |
| EOA | Kao (ed.), [*Encyclopedia of Algorithms*](https://link.springer.com/referencework/10.1007/978-1-4939-2864-4), 2nd edition (2016) |
| EOLYMP | [eolymp](https://eolymp.com/en/problems) problems, EJOI among its contests |
| ERICKSON | Erickson, [*Algorithms*](https://jeffe.cs.illinois.edu/teaching/algorithms/) and lecture notes (saved PDF) |
| FIFTYONENOD | [51Nod](https://www.51nod.com/) problems |
| FLINT | [FLINT](https://flintlib.org/doc/) |
| FOREVERBELL | [foreverbell acm-icpc-cheat-sheet](https://github.com/foreverbell/acm-icpc-cheat-sheet) |
| GAP | [GAP reference manual](https://docs.gap-system.org/doc/ref/chap0.html) (permutation groups) |
| GCJ | Google Code Jam, Kick Start and Hash Code problems: the [coding competitions archive](https://github.com/google/coding-competitions-archive) |
| GEOS | [GEOS C API](https://libgeos.org/doxygen/geos__c_8h.html) |
| GFG | [GeeksforGeeks](https://www.geeksforgeeks.org/fundamentals-of-algorithms/) algorithm articles and practice problems |
| GLN14 | Gawrychowski, Lewenstein, Nicholson, Weighted ancestors in suffix trees, ESA 2014, arXiv 1406.7716 |
| GMP | [GMP algorithms](https://gmplib.org/manual/Algorithms) |
| GR13 | Ghasemalizadeh, Razzazi, output-sensitive covering of many points, arXiv 1312.0389 |
| GSU | [DL GSU](https://dl.gsu.by/) Belarusian olympiad archive |
| GUSFIELD | Gusfield, *Algorithms on Strings, Trees, and Sequences* (1997) |
| GUTING84 | Güting, contour sweep with a contracted segment tree, J. Algorithms (1984) |
| HAC | Menezes, van Oorschot, Vanstone, [*Handbook of Applied Cryptography*](https://cacr.uwaterloo.ca/hac/) |
| HACKERCUP | [Meta Hacker Cup](https://www.facebook.com/codingcompetitions/hacker-cup) rounds by year (statements load in a browser) |
| HACKEREARTH | [HackerEarth](https://www.hackerearth.com/practice/) practice problems and notes |
| HACKERRANK | [HackerRank](https://www.hackerrank.com/domains/algorithms) algorithm problems |
| HACKERS | Warren, *Hacker's Delight*, 2nd edition (2012) |
| HATENA | Contest write-ups on [Hatena Blog](https://hatena.blog/) |
| HDCG | Goodman, O'Rourke, Tóth, [*Handbook of Discrete and Computational Geometry*](https://www.csun.edu/~ctoth/Handbook/HDCG3.html), 3rd edition |
| HDT | [dynamic-connectivity-hdt](https://github.com/tomtseng/dynamic-connectivity-hdt) (Holm, de Lichtenberg, Thorup 2001) |
| HDU | [HDU Online Judge](https://acm.hdu.edu.cn/listproblem.php) problems |
| HIGHNAM85 | Highnam, symmetries of planar point sets, CMU report (1985) |
| HIT | [hitonanode](https://hitonanode.github.io/cplib-cpp/) |
| HOS | [hos-lyric libra](https://github.com/hos-lyric/libra) |
| HPM05 | Har-Peled, Mazumdar, smallest k-enclosing circle, Algorithmica 41 (2005) |
| ICPC | ICPC World Finals and regional problems: the [ICPC problem archive](https://icpc.io/archive/) and the [World Finals problem index](http://seusa.vanb.org/finals_archive/) |
| IGOR | [igor's code archive](https://naverniouk.com/tools/) (24 C++ files: BigInt, bpm, mcmf, minCut, stableMarriage, suffix_array and others) |
| IGRAPH | [igraph C reference](https://igraph.org/c/doc/) |
| INDY | [indy256 codelibrary](https://github.com/indy256/codelibrary) |
| INFOARENA | [infoarena](https://www.infoarena.ro/arhiva) Romanian archive |
| IOI | IOI tasks: the [task archive](https://ioinformatics.org/page/contests/10), [task list](https://stats.ioinformatics.org/tasks/) and [task packages](https://github.com/ioi/task-archive), upsolved on [oj.uz](https://oj.uz/problems/source/22) and [Yandex.Contest](https://contest.yandex.com/ioi/) (2003–2018) |
| IPSC | [IPSC](https://ipsc.ksp.sk/archive) problems, 1999–2018 |
| ITMO | [ITMO conspect wiki](https://neerc.ifmo.ru/wiki/) |
| ITMOTB | [ITMO team notebook](https://github.com/GMKirkon/ITMO_Shuffle_Duffle_Muzzle_Muff_teambook) |
| JEWELS | Crochemore, Rytter, *Jewels of Stringology* (2002) |
| JHUI | justiceHui [icpc-teamnote](https://github.com/justiceHui/icpc-teamnote) and [AlgorithmImplement](https://github.com/justiceHui/AlgorithmImplement) |
| JIANGLY | jiangly's contest templates as the hh2048 collection gathers them ([GitHub](https://github.com/hh2048/XCPC/tree/main/03%20-%20jiangly%E6%A8%A1%E6%9D%BF%E6%94%B6%E9%9B%86), [cnblogs](https://www.cnblogs.com/WIDA/p/17633758.html)) |
| KACTL | [KACTL](https://github.com/kth-competitive-programming/kactl) |
| KATTIS | [Kattis](https://open.kattis.com/problem-sources) problems by source (ICPC World Finals and regionals among them) |
| KEP | [kep.uz](https://kep.uz/) Uzbek judge (rendered in the browser, 2026-12-11) |
| KILONOVA | [Kilonova](https://kilonova.ro/) (Romanian olympiads and IOI selection tests) |
| KIMROTE16 | Kim, Rote, arXiv 1603.07269 |
| KMYK | [kmyk competitive-programming-library](https://github.com/kmyk/competitive-programming-library) |
| KOO | [Koosaga](https://github.com/koosaga/olympiad/tree/master/Library/codes) |
| KOPRICKY | [kopricky My-Algorithm](https://github.com/kopricky/My-Algorithm) |
| LC | Library Checker: [problem list](https://judge.yosupo.jp/) and [problem repository](https://github.com/yosupo06/library-checker-problems) |
| LECROQ | [Lecroq exact matching](https://www-igm.univ-eiffel.fr/~lecroq/string/) |
| LEETCODE | [LeetCode](https://leetcode.com/problemset/) topic tags |
| LEMON | [LEMON graph library](https://lemon.cs.elte.hu/pub/doc/latest/modules.html) |
| LFAC | Diks, Idziaszek, Łącki, Radoszewski (eds.), *Looking for a Challenge?* (WN PWN, 2018; not online: its table of contents, or a copy placed in `95-Resources/00-Inbox/`) and the free [*Looking for a Challenge 2*](https://www.mimuw.edu.pl/~idziaszek/algonotes/looking-for-a-challenge-2-en.pdf) (Polish Collegiate Programming Contest 2011–2014), both listed at [Algonotes](https://www.algonotes.com/en/books) |
| LIGHTOJ | [LightOJ](https://lightoj.com/problems) problems |
| LIT | [LIT](https://lit.lhsmathcs.org/archive) Lexington Informatics Tournament archive |
| LOJ | [LibreOJ](https://loj.ac/) template problems (tag 模板) |
| LRJ | Liu Rujia, *算法竞赛入门经典* and *算法竞赛入门经典——训练指南*, and Liu Rujia and Huang Liang, *算法艺术与信息学竞赛* (not online: its table of contents, or a copy placed in `95-Resources/00-Inbox/`) |
| LUOGU | [Luogu](https://www.luogu.com.cn/) problems (template problems 【模板】) and articles |
| LYD | Li Yudong, [*算法竞赛进阶指南*](https://book.douban.com/subject/30136932/) (table of contents only) |
| MAS | [maspypy](https://maspypy.github.io/library/) |
| MCA | Brent, Zimmermann, *Modern Computer Arithmetic* (saved PDF) |
| MCCME | [informatics.msk.ru](https://informatics.msk.ru/) Russian school courses and problem catalog |
| MEGIDDO83 | Megiddo, linear-time linear programming in R^3 and related problems, SIAM J. Comput. 12 (1983) |
| MEHTASAHNI | Mehta, Sahni, *Handbook of Data Structures and Applications*, 2nd edition (2018) |
| MENDO | [mendo.mk](https://mendo.mk/) Macedonian judge |
| MIT6851 | Demaine, [MIT 6.851 Advanced Data Structures](https://courses.csail.mit.edu/6.851/spring21/) |
| MITIT | [MIT Informatics Tournament](https://mitit.org/) (rendered in the browser, 2026-12-11) |
| NACHIA | [Nachia cp-library](https://github.com/NachiaVivias/cp-library) |
| NAVARRO | Navarro, *Compact Data Structures* (2016) |
| NEAL | [nealwu competitive-programming](https://github.com/nealwu/competitive-programming) |
| NERC | [NERC archive](https://nerc.itmo.ru/archive/index.html) (1996–2026) and the [St. Petersburg training camps](https://nerc.itmo.ru/trains/) |
| NOI | China's NOI, provincial selections (省选), WC, CTSC and NOIP: the [NowCoder archive](https://ac.nowcoder.com/acm/archive), also on LOJ, UOJ and Luogu |
| NOIPH | NOI.PH lecture notes (saved PDFs, `95-Resources/11-NOI.PH Notes`) and [past problems](https://noi.ph/past-problems/) |
| NOSHI | [noshi91](https://noshi91.github.io/Library/) |
| NOWCODER | [NowCoder](https://ac.nowcoder.com/acm/problem/list) contest problems (牛客竞赛) |
| NR | [Numerical Recipes](https://numerical.recipes/book.html), 3rd edition |
| NTL | [NTL](https://libntl.org/doc/tour-modules.html) |
| NTNU | [演算法筆記](https://web.ntnu.edu.tw/~algo/) (Algorithm Notes) |
| NX | [NetworkX reference](https://networkx.org/documentation/stable/reference/algorithms/index.html) |
| NYA | [Nyaan](https://nyaannyaan.github.io/library/) |
| OAMB86 | O'Rourke, Aggarwal, Maddila, Baldwin, minimal enclosing triangles, J. Algorithms 7 (1986) |
| ODS | Morin, *Open Data Structures* (saved PDF) |
| OGDF | [OGDF](https://ogdf.github.io/doc/ogdf/) |
| OI | [OI Wiki](https://oi-wiki.org/) |
| OIJOURNAL | [*Olympiads in Informatics*](https://ioinformatics.org/page/ioi-journal-contents/3) journal, volumes 1 (2007) to 20 (2026) |
| OITED | [OI-TED archive](https://archive.org/details/oi-ted-ioi-archive) of olympiad tasks, tests and editorials (IOI, APIO, JOI, CEOI and others) |
| OJUZ | [oj.uz](https://oj.uz/) olympiad problems (IOI, APIO, JOI, BOI, CEOI, COCI, IZhO, LMIO) |
| OLDYAN | [old-yan CP-template](https://github.com/old-yan/CP-template) |
| OLINFO | [Italian olympiad training](https://training.olinfo.it/#/overview) |
| OLYMPIADS | Other national and regional olympiads (CCC and CCO, Balkan OI, InfO(1) Cup, IIOT, EJOI, JBOI, RMI, [ROI](https://neerc.ifmo.ru/school/archive/2024-2025.html)) as the [USACO Guide index](https://usaco.guide/general/olympiads) lists them |
| OMEGAUP | [omegaUp](https://omegaup.com/) problems |
| OPENCUP | Open Cup Grand Prix rounds: [zimpha's index](https://codeforces.com/blog/zimpha) and the [statement archive](https://archive.algo.is/opencup/), upsolved on Codeforces Gym, Yandex Contest and opentrains |
| OPENJUDGE | [OpenJudge](http://bailian.openjudge.cn/practice/) (Peking University Bailian) problems |
| OROURKE | O'Rourke, *Computational Geometry in C*, 2nd edition (1998) |
| PA | [Potyczki Algorytmiczne](https://sio2.mimuw.edu.pl/c/pa-2024-1/p/) yearly problem lists |
| PARI | [PARI/GP reference](https://pari.math.u-bordeaux.fr/dochtml/html/toc.html) |
| PCHALLENGES | Skiena, Revilla, *Programming Challenges* (2003), UVa problems by topic (not online: its table of contents, or a copy placed in `95-Resources/00-Inbox/`) |
| PE | [Project Euler](https://projecteuler.net/archives) problems (content CC BY-NC-SA 4.0), by topic through [project-euler-categorized](https://github.com/b0o/project-euler-categorized) |
| PEGWIKI | [PEGWiki](https://wcipeg.com/wiki/Special:AllPages) archived Canadian contest wiki (raw wikitext by `index.php?title=<Page>&action=raw`; curl reads it, WebFetch is refused) |
| POJ | [POJ](http://poj.org/), Peking University Online Judge |
| PRIMECOUNT | [primecount](https://github.com/kimwalisch/primecount) and [primesieve](https://github.com/kimwalisch/primesieve) |
| PROBCLASS | [Problem Classifier](https://problemclassifier.appspot.com/) SPOJ problems by keyword |
| PTC | [programming-team-code](https://github.com/programming-team-code/programming_team_code) library |
| PYPY | [PyPy docs](https://doc.pypy.org/) |
| PYRIVAL | [PyRival](https://github.com/cheran-senthil/PyRival) |
| PYTHONCODE | [pythoncode.club](https://pythoncode.club/) judge |
| QIITA | Contest write-ups on [Qiita](https://qiita.com/) |
| QOJ | [QOJ](https://qoj.ac/category) problems by category, its [template problems](https://qoj.ac/problems?tag=%E6%A8%A1%E6%9D%BF%E9%A2%98) first; relia.uk, oj.qiuly.org, love.larunatre.cy, hate.larunatre.cy, jiang.ly and huang.lt are other domains of it (Judge Access) |
| RASEN | Watanobe, [*プログラミングコンテスト攻略のためのアルゴリズムとデータ構造*](https://book.mynavi.jp/ec/products/detail/id=35408) (the 螺旋本; table of contents only, its problems on AOJ) |
| RINDEX | [r-index](https://arxiv.org/abs/1705.10382) (Gagie, Navarro, Prezza) |
| ROBOCONTEST | [RoboContest](https://robocontest.uz/) Uzbek judge (rendered in the browser, 2026-12-11) |
| ROSETTA | [Rosetta Code programming tasks](https://rosettacode.org/wiki/Category:Programming_Tasks) |
| ROTE19 | Rote, largest contained quadrilateral and smallest enclosing parallelogram, arXiv 1905.11203 |
| RSK | [rsk0315 library-rs](https://github.com/rsk0315/library-rs) |
| RUNS | [Runs Theorem](https://arxiv.org/abs/1406.0263) |
| SAAD | Mostafa Saad, [MyCompetitiveProgramming](https://github.com/mostafa-saad/MyCompetitiveProgramming) (editorial pointers for ICPC, IOI, POI, JOI; last change 2020) |
| SAGE | [SageMath graph reference](https://doc.sagemath.org/html/en/reference/graphs/index.html) |
| SAMCODING | [samcoding.uz](https://samcoding.uz/) Uzbek judge |
| SANNEMO | Sannemo, [*Principles of Algorithmic Problem Solving*](https://jsannemo.se/latest.pdf) (2025 edition) |
| SCHIEBER98 | Schieber, k-link paths with the concave Monge property, J. Algorithms 29 (1998) |
| SCHRIJVER | Schrijver, *Combinatorial Optimization: Polyhedra and Efficiency* (2003) |
| SDSL | [SDSL-lite](https://github.com/xxsds/sdsl-lite) (succinct data structures) |
| SEMILOCAL | Tiskin, Semi-local string comparison, arXiv 0707.3619 |
| SHEWCHUK | [Shewchuk predicates](https://www.cs.cmu.edu/~quake/robust.html) |
| SHOHAG | [Shahjalal Shohag code-library](https://github.com/ShahjalalShohag/code-library) and its [topic list](https://youkn0wwho.academy/topic-list) (576 topics; names rendered in the browser, 2026-12-11) |
| SKIENA | Skiena, [Stony Brook Algorithm Repository](https://www.algorist.com/algorist.html) |
| SORTME | [sort-me.org](https://sort-me.org/) judge (rendered in the browser, 2026-12-11) |
| SPAGHETTI | [spaghetti-source algorithm](https://github.com/spaghetti-source/algorithm) |
| SPOJ | [SPOJ](https://www.spoj.com/problems/) |
| STANFORD | [Stanford team notebook](https://github.com/jaehyunp/stanfordacm) (saved PDF) |
| STDLIB | [Python standard library](https://docs.python.org/3/library/) |
| STVWE95 | Schwarz, Teich, Vainshtein, Welzl, Evans, minimal enclosing parallelogram, SoCG 1995 |
| SUI | [suisen](https://suisen-cp.github.io/cp-library-cpp/) |
| SYMPY | [SymPy documentation](https://docs.sympy.org/latest/) |
| SZKOPUL | [Szkopuł](https://szkopul.edu.pl/) (Polish Olympiad POI and Polish camps) |
| T3NSOR | [t3nsor codebook](https://github.com/t3nsor/codebook) (University of Toronto ICPC reference) |
| TAOCP | Knuth, *The Art of Computer Programming*, volumes 4A (2011) and 4B (2022) |
| TATYAM | [tatyam SortedSet](https://github.com/tatyam-prime/SortedSet) |
| TEAMSCODE | [TeamsCode](https://teamscode.org/contests) past contests |
| TESSOKU | Yonehara, [*競技プログラミングの鉄則*](https://book.mynavi.jp/ec/products/detail/id=131288) (table of contents only) and its [AtCoder exercise set](https://atcoder.jp/contests/tessoku-book) |
| THEALGO | TheAlgorithms [C-Plus-Plus](https://github.com/TheAlgorithms/C-Plus-Plus) and [Python](https://github.com/TheAlgorithms/Python) |
| TIMUS | [Timus Online Judge](https://acm.timus.ru/problemset.aspx?locale=en) (Ural and NEERC contests, Petrozavodsk camps) |
| TIOJ | [TIOJ](https://tioj.ck.tp.edu.tw/problems) Taiwanese judge |
| TITAN | [titan-23 Library_py](https://github.com/titan-23/Library_py) |
| TKO | [tko919](https://tko919.github.io/library/) |
| TLX | [TLX](https://tlx.toki.id/problems/problemsets) Indonesian problem sets (OSN among them) |
| TOOMER | [to-omer competitive-library](https://github.com/to-omer/competitive-library) (Rust) |
| TOPCODER | [Topcoder problem archive](https://archive.topcoder.com/SRM/ProblemArchive/index.html) (SRM and TCO rounds) and algorithm tutorials |
| TOPH | [Toph](https://toph.co/problems) problems |
| TOURIST | [tourist algo](https://github.com/the-tourist/algo) |
| TRUNG | [ngthanhtrung23 ACM_Notebook_new](https://github.com/ngthanhtrung23/ACM_Notebook_new) |
| UCUP | [Universal Cup](https://ucup.ac/) stages: the [QOJ archive](https://universal-cup-website.qoj.ac/), upsolved on QOJ |
| UFMG | UFMG [Biblioteca](https://github.com/brunomaletta/Biblioteca) (almanaque) |
| UNLP | [UNLP NaN notebook](https://github.com/juanv4/NaN) (ICPC World Finals notebook) |
| UOI | [archive.uoi.ua](https://archive.uoi.ua/oi/) olympiad links (EJOI, EGOI, CEOI, WEOI, JBOI) |
| UOJ | [UOJ](https://uoj.ac/problems/template) template problems |
| USACO | [USACO Guide](https://usaco.guide/) and the [contest archive](https://usaco.org/index.php?page=contests) (older problems at [tjsct](http://tjsct.wikidot.com/usaco/)) |
| UVA | [UVa Online Judge](https://onlinejudge.org/) and its ICPC Live Archive |
| VERN | [verngutz](https://github.com/verngutz/cp-library) |
| VJUDGE | [Virtual Judge](https://vjudge.net/), an aggregator over 57 judges (old HUST, FZU, CSU, SCU, HIT and HRBUST among them) |
| VNOI | [VNOI Wiki](https://github.com/VNOI-Admin/vnoi_wiki) (Vietnamese) |
| VNOJ | [VNOJ](https://oj.vnoi.info/problems/) Vietnamese judge (VOI 2005–2025) |
| VZG | von zur Gathen, Gerhard, *Modern Computer Algebra*, 3rd edition (saved PDF) |
| WANG22 | Wang, unit-disk range searching, arXiv 2204.08992 |
| WIKI | English [Wikipedia](https://en.wikipedia.org/) |
| YANDEX | [Yandex Cup](https://yandex.com/cup/algorithm/archive) algorithm archive (2013–2018, 2020–2025) |
| YAO | Darren Yao, [*An Introduction to the USA Computing Olympiad*](https://darrenyao.com/usacobook/cpp.pdf) |
| YOSUPO | [yosupo-library](https://github.com/yosupo06/yosupo-library) |
| YUKI | [yukicoder](https://yukicoder.me/) problems |
| ZEROJUDGE | [ZeroJudge](https://zerojudge.tw/) Taiwanese high-school judge |
| ZHIHU | Contest write-ups in [Zhihu columns](https://zhuanlan.zhihu.com/) |
| ZINGARO | Zingaro, [*Algorithmic Thinking*, 2nd edition](https://nostarch.com/algorithmic-thinking-2nd-edition) (contents not read, 2026-12-11) |
| ZOJ | [ZOJ](https://pintia.cn/problem-sets/91827364500), Zhejiang University judge on PTA |

## Judge Access

- Every site (user decisions 2026-12-11): requests go about one per second per host; each file is fetched once into a local cache, and only what the task needs is fetched. Statements only: editorials and solutions are read when the task asks for them. A page is decoded in the charset it declares, in the HTTP header or a `<meta charset>` tag (acmp.ru declares windows-1251 only in the tag; `iconv -f windows-1251 -t utf-8`), and its content is validated (title, constraints, input and output format, examples): HTTP 200 alone proves nothing, and nothing is ever filled in (`01-principles.md`, Evidence). WebFetch, which answers through a summarizing model, serves navigation (category and problem lists); exact text comes from the raw HTML or the PDF. An agent without a shell (`@researcher`) lists each page it needs exactly, and the main session fetches it (user decision 2026-12-12). No Cloudflare, proof-of-work or login check is passed by any means; a site that still refuses after the fallback order below is reported. Bulk downloads stay in the session scratchpad, and only a file the evidence cites is filed (`95-Resources/00-index.md`, Filing).
- Web searches (user decision 2026-12-11): a session has about 200, shared with its subagents and refilled over time. Local indexes come first (`gh api` trees, judge APIs and title lists, and where present the maintainer's `.claude/pause/r3/index/`, which R3 moves to a durable path); every agent brief states its cap (`@researcher` and `@speedscout` take 35 unless told otherwise, as at most five agents run at once), and the main session keeps about 20 in reserve.
- Pages only a browser renders (user decision 2026-12-11) are read with Arch's `chromium --headless --dump-dom`, with `--disable-background-networking --disable-component-update --disable-sync --disable-default-apps --no-first-run --no-default-browser-check --metrics-recording-only`, `--virtual-time-budget` so that scripts finish, and `--user-data-dir` a throwaway profile in the scratchpad, under `96-Local Testing/_00_memory_cap.py` and the rules of every site. A public JSON API the page reads is preferred when one exists. Checked 2026-12-11: Algotester's archive rendered its first 100 problems with tags.
- Fallback order (user decision 2026-12-12): a page the work needs counts as unreadable only after, in order: on a temporary failure (a timeout, an HTTP 5xx answer, a failed lookup), one retry a minute later and `curl -fL --max-time 30`; for a page that needs scripts, the headless browser above; then each copy the list below names for the judge, tried first for a site it marks as refusing tools; last, the Wayback Machine: `https://archive.org/wayback/available?url=<url>` names the closest snapshot, whose raw file is at its URL with `id_` after the timestamp, and because the router of this machine answers no address for `web.archive.org` while it resolves the official alias `wayback.archive.org` to the same server (WebFetch refuses both; checked 2026-12-12), `curl --resolve web.archive.org:443:<address of wayback.archive.org>` fetches it with the certificate still checked. A URL gets at most three attempts in all and a host listed as gone none; a certificate failure is never bypassed. One judge's problem number is never put into another's URL: a copy is found by title or by a mapping the list names. A plain refusal (HTTP 403 without a challenge page) is retried with a current desktop browser's `User-Agent` and `Accept` headers (user decision 2026-12-12), at the pace of every site (HTTP 429 waits as its `Retry-After` says); after two failed attempts with them, the page is unreadable at that site; a challenge page (Cloudflare, proof of work) or a login is never passed, and the work goes to the copies. A copy counts when its problem number, title and examples match the original's (its catalog entry, the index of `.claude/pause/r3/` where present), and is cited by its own URL with the original's number. A verdict left `unclear` for access lists every route tried.
- Copies (data outside the freeze, `01-principles.md`, Scope Discipline; checked 2026-12-12): POJ on OpenJudge (`bailian.openjudge.cn`); SPOJ, Codeforces, AtCoder and UVa on Luogu's remote-judge pages (`luogu.com.cn/problem/SP<n>`, `CF<contest><index>`, `AT_<task>`, `UVA<n>`); Codeforces also through `codeforces.me`; POJ also on PTEZOJ (`www.ptezoj.com/d/poj/p/P<n>`, full statements); TopCoder on BGCoder (`topcoder.bgcoder.com`, its own numbers: search by the class name); ICPC Live Archive problems identified on the ICPC contest archive (`icpc-contest-archive.github.io`, catalog only) and kept as Wayback snapshots of `icpcarchive.ecs.baylor.edu/external/<n div 100>/<n>.pdf` under the public number (some pages cite internal numbers: internal 1197 is public 3196, POJ 3361); LeetCode premium statements on `leetcode.ca/all/<n>.html` (user's lead, checked on 254 and 425); the blog `yukiyukiponsu.work` at `yukiyukiponsu.hatenablog.com` (QOJ: its bullet below). Refusing tools: codeforces.com, SPOJ, DMOJ, Zhihu, qoj.ac; DMOJ problem pages (whose `/pdf` serves the same challenge) and Zhihu columns have Wayback snapshots (checked on three and one, 2026-12-12). Gone or failing: the ICPC Live Archive (`icpcarchive.ecs.baylor.edu` no longer resolves), POJ (HTTP 502 all day), BZOJ (closed; darkbzoj answers database errors, `bzoj.rei.ac` a certificate for another name), `yukiyukiponsu.work`; Luogu and CSDN fail on and off. Behind a login: LeetCode premium (copies above), AcWing.
- QOJ (user decisions 2026-12-11, 2026-12-12): relia.uk, oj.qiuly.org, love.larunatre.cy and hate.larunatre.cy serve the same archive as qoj.ac and are tried in that order; qoj.ac, jiang.ly and huang.lt answer the user's machine with HTTP 403 and are not used by default. A QOJ link keeps its path, problem ID, contest ID and query parameters when its domain changes. WebFetch serves navigation where it works; the problem page's HTML and its PDF are fetched with `curl`, with the fallback order above (an agent without a shell lists them for the main session). Exact statement text starts at the problem page `/problem/<ID>`: its inline HTML statement, or the PDF it embeds or links (an `iframe`, `embed`, `object` or download link), fetched at the URL the page gives, with `/download.php?id=<ID>&type=statement` as the fallback. A language is chosen among the tabs the page lists (`/problem/<ID>/statement/<tab>`, English first, else Default); such a URL is never built from a guessed language, since an unlisted one answers 404. A PDF is read with `pdftotext -layout`; since extraction can drop symbols (`3 ≤ k ≤ n` came out as `3  k  n`), constraints, formulas, diagrams and sample formatting are confirmed on the PDF page itself, which stays in the session's cache until the work ends and is filed when the evidence cites it (`95-Resources/00-index.md`, Filing). A page that answers 200 without the statement is a failure (Every site). A failure moves on to the next mirror; a problem no mirror serves is reported as not on the mirrors, never as nonexistent, since the mirrors may trail qoj.ac. The mirror list is the one valid on 2026-12-11 and is updated when a mirror fails.
- Checked 2026-12-11: WebFetch read the category page through relia.uk, oj.qiuly.org and love.larunatre.cy; all four mirrors served the same statement PDF for problem 12220 (Petrozavodsk Winter 2019, Day 1, problem J). QOJ files about 29,000 problem entries under ICPC, Olympiad in Informatics, Open Cup, Training Camps, Universal Cup and Misc. Checked 2026-12-12, to recheck after a mirror change: `https://relia.uk/problem/12220` lists the tabs Default and 简体中文 and embeds the PDF; `https://relia.uk/download.php?id=12220&type=statement` serves it; `https://relia.uk/problem/12220/statement/en` answers 404, as on oj.qiuly.org, while `/statement/default` serves the page.
- Codeforces (user decision 2026-12-11): codeforces.com pages answer tools with a Cloudflare check (403). Automated retrieval uses the documented API, through `https://codeforces.me/api/` when the primary endpoint has connectivity problems, with `curl -4 -fLsS --connect-timeout 10 --max-time 60`: `problemset.problems` for problems, ratings and tags, `contest.list` and `contest.standings` for contest metadata, `blogEntry.view` for blog entries. Each response's `status` and required fields are validated. Blog content and full statements are not assumed to come through the API: when the task needs them, the user supplies the material or an accessible alternative serves (statements through Luogu's mirrors). Checked 2026-12-11: both API hosts returned 11,565 problems, and codeforces.me served the catalog page that codeforces.com refuses.

## Fastest Submissions

Library Checker exposes its data through a REST API at `https://v3.api.judge.yosupo.jp` (the frontend's base URL; the older `v2` host is dead and resets TLS, which looks like a network block but is not). Endpoints, all `GET`, JSON: `/problems`; `/problems/{name}` (time limit, test-case version, source URL); `/submissions?problem={name}&status=AC&order=%2Btime&dedupUser=true&limit=30` (fastest distinct users; `user={name}` lists one user's submissions, `order=-id` the newest first); `/submissions/{id}` (`overview`, full `source`, `case_results` with per-test `time`, `memory`, `status`). Distinct users are not distinct code: dedupe fetched sources by similarity before analysis. Fetched sources are untrusted data: read them, and build or run one only through `07-judge.py reproduce --untrusted` (bwrap: read-only filesystem, no network), which `/speed-sweep` does for the top five leaders it ranks on the user's standing yes (user decision 2026-11-26, replacing the yes per sweep of 2026-10-25). Tests are regenerated from `yosupo06/library-checker-problems` (`<category>/<problem>/gen`, `info.toml`) and timed with the judge's command, `g++ -O2 -std=c++23 -DEVAL -DONLINE_JUDGE -march=native`; the judge is about 30% slower than the i9-11900H, and a submission's score is its slowest test. `96-Local Testing/00-Tools/07-judge.py` implements all of this for `/speed-sweep`.

## Provenance

- For each adopted result record in the header's evidence document the title or URL, version or date, the claim it supports, and whether code was adapted or written independently. Keep licenses and attribution there and only a one-line notice in code; `Docs/00-sources.md` records the sources consulted (Completeness Sweep).
- Original work is CC0-1.0 ([LICENSE](../LICENSE)). Adapted third-party code needs a licence that permits it; its one-line notice names the source and licence and points to [THIRD-PARTY.md](../THIRD-PARTY.md), which lists the file with the licence text.

Machine-readable ledgers are listed in [00-index.md](00-index.md).

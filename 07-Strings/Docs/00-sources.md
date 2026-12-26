# 07 Strings — Sources

This list names the sources that were read for this folder, with the date and what each one gave. Open it to see where an operation comes from, or to check what was really read. What was left out, with the reasons, is in [00-notes.md](00-notes.md).

Each dated section is one reading, oldest first. Sweep means here a search of many contest sites and libraries for missing operations. A short name in capitals, such as `KACTL`, is a key. It stands for one source, which [09-sources.md](../../00-Guidelines/09-sources.md) names under Source Keys. A number such as `012` is a row of the folder's [inventory](../00-index.md). `Filed Copy` names the saved file under `95-Resources`.

## Source Keys

The keys are the library's (`00-Guidelines/09-sources.md`, Source Keys).

## Read 2026-09-27 (Inventory Audit)

This record was written on 2026-09-27 and 2026-09-28 and later condensed.

- The 2026-09-27 cross-library audit (`00-Guidelines/History/2026-09-27-inventory-audit.md`, records in `Ledgers/research-sources.json`) compared catalog navigation and selected API comments, not source correctness; it grew this folder from 35 to 49 rows (14 added). Paper abstracts identified advanced variants (dynamic strings, semi-local LCS, runs, r-index); their proofs remain implementation-time reading.
- Targeted pages read then: maspypy `inverse_manacher.hpp` (odd-only radii), `online_z_algorithm.hpp`, `double_ended_palindromic_tree.hpp`, `prefix_substring_LCS.hpp` (wavelet-matrix dependency); OI Wiki navigation including suffix balanced tree, in-place suffix sorting, subsequence automaton and Main–Lorentz; Lecroq's complete table of contents (the univ-mlv hostname had a certificate mismatch; the univ-eiffel successor was used).
- Library Checker coverage (`00-Guidelines/Ledgers/library-checker-coverage.json`) maps string problems to rows; status there is "inventoried", not accepted.
- Legacy: no string implementation beyond those in [00-notes.md](00-notes.md) (Legacy Obligations) was found in `OLD/algorithms.cpp` or `OLD/[1] algorithms.cpp`.

## Fetched 2026-10-06 (Catalog Sweep)

| Source | URL | Used For |
|---|---|---|
| Library Checker string directory | https://github.com/yosupo06/library-checker-problems/tree/master/string | Twelve string problems (aho_corasick, eertree, enumerate_palindromes, longest_common_substring, lyndon_factorization, number_of_substrings, palindromes_in_deque, prefix_substring_lcs, runenumerate, suffixarray, wildcard_pattern_matching, zalgorithm) mapped to rows `06`, `13`, `05`, `07`/`28`, `14`, `10`, `45`, `48`, `26`, `12`, `21`, `02`; the main judge page is JavaScript-rendered and returned no list |
| cp-algorithms index | https://cp-algorithms.com/ | String Processing section: hashing, Rabin–Karp, prefix function, Z, suffix array, Aho–Corasick, suffix tree, suffix automaton, Lyndon, Manacher, finding repetitions (Main–Lorentz, row `26`); expression parsing noted as Miscellaneous-owned |
| AtCoder Library string | https://atcoder.github.io/ac-library/master/document_en/string.html | `suffix_array` (string, vector<T>, bounded-int upper), `lcp_array`, `z_algorithm` overloads; bounded-alphabet SA-IS entry point added to row `12` |
| KACTL strings chapter | https://raw.githubusercontent.com/kth-competitive-programming/kactl/main/content/strings/chapter.tex | KMP, Zfunc, Manacher, MinRotation, SuffixArray, SuffixTree (Ukkonen, row `33`), Hashing, AhoCorasick; no missing family |
| OI Wiki string section | https://oi-wiki.org/string/ | Navigation: matching, hashing, trie, KMP, Boyer–Moore, Z, Aho–Corasick, suffix array, optimal in-place suffix sorting (row `43`), suffix automaton, suffix balanced tree (row `35`), generalized SAM (row `28`), suffix tree, Manacher, palindromic tree, sequence automaton (row `20`), minimal representation, Lyndon, Main–Lorentz |
| Nyaan library index | https://nyaannyaan.github.io/library/ | string/: aho-corasick, manacher, number-of-subsequences (row `20`), rolling-hash-2d (row `32`), rolling-hash-on-segment-tree (row `23`), rolling-hash, run-enumerate (row `26`), run-length-encoding, string-search (row `16`), suffix-array, suffix-automaton, trie, wildcard-pattern-matching, z-algorithm |
| maspypy string directory | https://github.com/maspypy/library/tree/main/string | 48 files; adopted: aho_corasick_for_general_trie (row `06` fromTrie), all_pairs_lcp, basic_substring_structure, count_subsequence, count_unbordered_string (row `27`), deque_rolling_hash (row `23`), double_ended_palindromic_tree, edit_distance, enumerate_occurrences, find_runs, generalized_suffix_automaton, inverse_manacher/inverse_suffix_array/inverse_z_algorithm (row `31`), is_subsequence/is_substring, kmp, lex_min/max_suffix_for_all_prefix, longest_common_subsequence, longest_common_substring, lyndon, manacher, many_string_compare (row `22`), minimum_cyclic_shift, online_z_algorithm, palindrome_decomposition_dp (row `13`), palindromic_tree, periods, prefix_substring_LCS, rolling_hash, rolling_hash_2d, rolling_hash_field (row `03` StringHash61), run_length, sort_substrings, substring_shortest_border (row `27`), suffix_array, suffix_automaton, suffix_tree, trie, trie_map, wildcard_pattern_matching, z_algorithm; the generated index page truncated before `string/` |
| ei1333 library index | https://ei1333.github.io/library/ | string/: aho-corasick, lcp-array, longest-common-substring, manacher, palindromic-tree, rolling-hash, suffix-array, wildcard-pattern-matching, z-algorithm; no missing family |
| suisen library index | https://suisen-cp.github.io/cp-library-cpp/ | library/string/: aho_corasick, aho_corasick_array, compare_substring (row `22`), dynamic_rolling_hash, manacher, morris_pratt, palindromic_tree, rolling_hash, rolling_hash_field, run_enumerate, substring_set (row `10`), suffix_automaton, trie_array (row `04` TrieDense), trie_map |
| hitonanode library index | https://hitonanode.github.io/cplib-cpp/ | string/: aho_corasick, aho_corasick_online and incremental_matching (row `34`), longest_common_prefix, lyndon, manacher, mp_algorithm, palindromic_tree, rolling_hash_1d, rolling_hash_2d, suffix_array, suffix_array_doubling, trie_light, z_algorithm |
| tko919 library index | https://tko919.github.io/library/ | String/: ahocorasick, manacher, palindromictree, prefixsubstrlcs (row `48`), rollinghash, suffixarray, suffixautomaton, trie, zalgo |
| noshi91 library index | https://noshi91.github.io/Library/ | No string directory; nothing adopted |
| Lecroq exact string matching | https://www-igm.univ-eiffel.fr/~lecroq/string/ | 35 named algorithms: Brute Force, DFA and Karp–Rabin, Shift-Or, MP/KMP, Boyer–Moore, Horspool, Quick Search (Sunday), Two-Way and Galil–Seiferas map to rows `16`, `17`, `01`, `43`; the remaining 24 are the operation list of row `49` |
| Runs Theorem (arXiv 1406.0263) | https://arxiv.org/abs/1406.0263 | Abstract: Lyndon-root characterization, `rho(n) < n`, sum of exponents `< 3n`, linear-time runs algorithm without LZ factorization; basis for `runs` in row `26` and Fibonacci/Thue–Morse worst-case generators in row `50` |
| r-index (arXiv 1705.10382) | https://arxiv.org/abs/1705.10382 | Abstract: count and locate in `O(r)` space, optimal `O(m + occ)` locate in `O(r log(n/r))` space, extraction bounds; basis for row `46` operations and the `36`/`46` ownership split |

## Fetched 2026-10-08 (ST01/ST02/ST19 and ST03 Re-audit Sweeps)

Per-row research for `01`–`09`; pages fetched 2026-10-08. Adopted operations are cited in each evidence document; rejections are in [00-notes.md](00-notes.md).

| Row | Source | Finding |
|---|---|---|
| `01` | https://cp-algorithms.com/string/prefix-function.html, https://oi-wiki.org/string/kmp/, https://github.com/kth-competitive-programming/kactl/blob/main/content/strings/KMP.h, maspypy `string/kmp.hpp` and `periods.hpp`, https://raw.githubusercontent.com/suisen-cp/cp-library-cpp/main/library/string/morris_pratt.hpp, hitonanode `string/mp_algorithm.hpp`, Nyaan and ei1333 indexes, https://www-igm.univ-eiffel.fr/~lecroq/string/node8.html | `kmpNext` (Knuth strong failure, Lecroq) adopted and used by `KmpMatcher` |
| `02` | https://cp-algorithms.com/string/z-function.html, KACTL `Zfunc.h`, ACL `string.md`, https://nyaannyaan.github.io/library/string/z-algorithm.hpp, https://ei1333.github.io/library/string/z-algorithm.hpp, https://hitonanode.github.io/cplib-cpp/string/z_algorithm.hpp, https://oi-wiki.org/string/z-func/, Library Checker `zalgorithm/task.md`, maspypy `z_algorithm.hpp`, `is_substring.hpp` | Nothing missing |
| `03` | https://cp-algorithms.com/string/string-hashing.html, KACTL `Hashing.h`, maspypy `rolling_hash.hpp` and `rolling_hash_field.hpp`, https://nyaannyaan.github.io/library/string/rolling-hash.hpp, Nyaan `internal/internal-hash.hpp`, https://ei1333.github.io/library/string/rolling-hash.hpp, suisen `rolling_hash.hpp` and `rolling_hash_field.hpp`, https://hitonanode.github.io/cplib-cpp/string/rolling_hash_1d.hpp, https://tko919.github.io/library/String/rollinghash.hpp, https://oi-wiki.org/string/hash/ | `StringHash61` (Mersenne folding, primitive-root base), `hashOf`, Digest ordering adopted |
| `04` | https://oi-wiki.org/string/trie/, maspypy `string/trie.hpp` and `trie_map.hpp`, https://nyaannyaan.github.io/library/string/trie.hpp, suisen `trie_array`/`trie_map`, https://hitonanode.github.io/cplib-cpp/string/trie_light.hpp, https://tko919.github.io/library/String/trie.hpp, https://ei1333.github.io/library/structure/trie/trie.hpp, https://cses.fi/problemset/task/1731, KACTL and PyRival string directories | `TrieDense`, `step`, `forEachPrefixOf`, `longestPrefix` adopted |
| `05` | https://cp-algorithms.com/string/manacher.html, KACTL `Manacher.h`, maspypy/Nyaan/ei1333/suisen/hitonanode `manacher.hpp`, https://oi-wiki.org/string/manacher/, Library Checker `enumerate_palindromes/task.md` | Predicate constructor, `longestEnding`/`longestStarting` (with `centerEnd`) adopted |
| `09` | https://nyaannyaan.github.io/library/string/run-length-encoding.hpp, https://maspypy.github.io/library/string/run_length.hpp, https://suisen-cp.github.io/cp-library-cpp/library/util/run_length_encoder.hpp, https://hitonanode.github.io/cplib-cpp/utilities/run_length_encoding.hpp, ei1333/tko919 indexes, KACTL, PyRival; https://github.com/emthrm/cp-library/blob/master/include/emthrm/string/run_length_encoding.hpp (2026-11-14) | suisen `RunLengthEncoder` (push_back, pop_back, length) adopted 2026-11-14 (ST19); nothing else |
| `06` | https://github.com/maspypy/library/blob/main/string/aho_corasick_for_general_trie.hpp, https://cp-algorithms.com/string/aho_corasick.html, https://oi-wiki.org/string/ac-automaton/, KACTL `AhoCorasick.h`, ei1333/Nyaan/suisen (`aho_corasick`, `aho_corasick_array`)/hitonanode/tko919 Aho pages, Library Checker `aho_corasick/task.md` | `fromTrie` adopted (byte labels, IDs and output links added; dense build instead of persistent arrays) |
| `07` | https://oi-wiki.org/string/sa/, https://cp-algorithms.com/string/suffix-array.html, ACL `string.md`, KACTL `SuffixArray.h`, ei1333 `suffix-array.hpp`/`lcp-array.hpp`, Nyaan/maspypy/hitonanode/tko919 suffix-array pages, Library Checker `string/` problems | `longestRepeated(k)` and `longestRepeatedDisjoint` adopted |
| `08` | https://cp-algorithms.com/string/manacher.html, https://oi-wiki.org/string/manacher/, KACTL `Manacher.h`, Nyaan/maspypy/ei1333/suisen/hitonanode/tko919 `manacher.hpp`, PyRival `strings/` | `countPalindromes` adopted (listed by the Python row, derived from the radii) |

## Fetched 2026-10-09 (ST04/ST06/ST33 Sweeps)

Pages fetched 2026-10-09 by the completeness researcher; all code was written independently from the cited algorithms.

| Row | Source | Finding |
|---|---|---|
| `10` | https://cp-algorithms.com/string/suffix-automaton.html, https://oi-wiki.org/string/sam/, https://maspypy.github.io/library/string/suffix_automaton.hpp, https://nyaannyaan.github.io/library/string/suffix-automaton.hpp, ei1333 and KACTL indexes (no SAM), https://github.com/yosupo06/library-checker-problems/tree/master/string (`number_of_substrings`, `longest_common_substring`) | `step`, `findNode` (Nyaan `next`/`find`), `matchingStatistics` (maspypy `next`, cp-algorithms two-string walk), `lastOccurrence` (maspypy `max_pos`), `shortestAbsentString` (cp-algorithms, OI Wiki) adopted |
| `12` | https://github.com/atcoder/ac-library/blob/master/atcoder/string.hpp, https://oi-wiki.org/string/sa/, https://maspypy.github.io/library/string/suffix_array.hpp, https://ei1333.github.io/library/string/suffix-array.hpp, https://ei1333.github.io/library/string/lcp-array.hpp, https://nyaannyaan.github.io/library/string/suffix-array.hpp, https://raw.githubusercontent.com/yosupo06/library-checker-problems/master/string/suffixarray/task.md | Generic `sais(vector<T>)` (ACL `suffix_array(vector<T>)`) adopted; ACL's compile-time naive threshold mirrored as `template<int NAIVE>` with a measured default |
| `18` | https://en.wikipedia.org/wiki/Levenshtein_distance, https://en.wikipedia.org/wiki/Edit_distance, https://en.wikipedia.org/wiki/Damerau%E2%80%93Levenshtein_distance, https://en.wikipedia.org/wiki/Sequence_alignment, https://en.wikipedia.org/wiki/Gap_penalty, https://en.wikipedia.org/wiki/Bitap_algorithm, https://maspypy.github.io/library/string/edit_distance.hpp.html, https://ei1333.github.io/library/ (`dp/edit-distance.hpp`), https://www-igm.univ-eiffel.fr/~lecroq/string/ (exact matching only), https://curiouscoding.nl/posts/approximate-string-matching/ | Multiword `myersBitVector` (Myers 1999 blocks, Hyyrö), `diagonalEditDistance` (Ukkonen/Myers furthest-reaching diagonals with Ukkonen's cutoff) and `semiGlobalAlignment` adopted; transposition variants renamed by definition |

## Fetched 2026-10-10 (ST08/ST20/ST23 Sweeps)

Per-row research for `16`, `17`, `20`, `29`; pages fetched 2026-10-10 by the completeness researcher. Adopted operations are cited in each evidence document; rejections are in [00-notes.md](00-notes.md).

| Row | Source | Finding |
|---|---|---|
| `16` | https://www-igm.univ-eiffel.fr/~lecroq/string/ (index, node4, node5, node14, node19, node26), https://cp-algorithms.com/string/rabin-karp.html, https://oi-wiki.org/string/match/, https://oi-wiki.org/string/bm/, https://nyaannyaan.github.io/library/string/string-search.hpp (a suffix-array wrapper, `07`), https://raw.githubusercontent.com/maspypy/library/main/string/is_substring.hpp, https://raw.githubusercontent.com/maspypy/library/main/string/enumerate_occurrences.hpp (multi-pattern, `06`), KACTL `KMP.h`, https://raw.githubusercontent.com/cheran-senthil/PyRival/master/pyrival/strings/kmp.py | Galil rule inside `boyerMoore`, `isSubstring`, disjoint mode of `countOccurrences` adopted; Rabin–Karp named as verified hits; `sunday` named Quick Search |
| `17` | https://www-igm.univ-eiffel.fr/~lecroq/string/node6.html, https://en.wikipedia.org/wiki/Bitap_algorithm, https://oi-wiki.org/string/match/, https://users.dcc.uchile.cl/~gnavarro/ps/jstat04.pdf (pp. 1–6, 8–13); Codeforces 914F/963D returned 403 (technique from search results; statements read 2026-11-22, [Source Check](#fetched-2026-11-22-source-check)) | Character-class `patternMasks`, masks overloads for every search, `BitsetText` adopted; multiword support for the k-error searches |
| `20` | https://oi-wiki.org/string/seq-automaton/, https://github.com/maspypy/library/tree/main/string, https://raw.githubusercontent.com/maspypy/library/main/string/count_subsequence.hpp, https://raw.githubusercontent.com/maspypy/library/main/string/is_subsequence.hpp, https://nyaannyaan.github.io/library/string/number-of-subsequences.hpp, https://suisen-cp.github.io/cp-library-cpp/library/dp/number_of_subsequences.hpp, https://atcoder.jp/contests/arc081/tasks/arc081_c, https://atcoder.jp/contests/abc214/tasks/abc214_f, https://atcoder.jp/contests/typical90/tasks/typical90_f, https://www.cnblogs.com/BlankAo/p/15826647.html, https://www.luogu.com.cn/article/v381e762; Library Checker `number_of_subsequences` page body empty | Sparse (position-list) variant, per-state counts, range `isSubsequence`, lexicographically smallest absent witness adopted |
| `29` | https://en.wikipedia.org/wiki/Burrows%E2%80%93Wheeler_transform, https://www.cs.princeton.edu/courses/archive/fall20/cos226/assignments/burrows/specification.php, https://rosalind.info/problems/list-view/?location=bioinformatics-textbook-track, https://arxiv.org/abs/0908.0239 and https://arxiv.org/abs/2106.11191 (abstracts; the papers read 2026-11-22, [Source Check](#fetched-2026-11-22-source-check)); https://oi-wiki.org/string/bwt/ returned 404 and cp-algorithms has no BWT page, so the row's `OI` key has no BWT page behind it; SPOJ BWHEELER returned 403 (read 2026-11-22, [Source Check](#fetched-2026-11-22-source-check)) | `bijectiveBwt`/`inverseBijectiveBwt` and `inverseBwtPrimary` (named inverse per representation) adopted |

## Fetched 2026-10-10 (ST07/ST34 Sweeps)

Per-row research for `13`, `14`, `15`, `19`; pages fetched 2026-10-10. Adopted operations are cited in each evidence document; rejections are in [00-notes.md](00-notes.md).

| Row | Source | Finding |
|---|---|---|
| `13` | https://oi-wiki.org/string/pam/, https://maspypy.github.io/library/string/palindromic_tree.hpp, https://maspypy.github.io/library/string/palindrome_decomposition_dp.hpp, https://raw.githubusercontent.com/yosupo06/library-checker-problems/master/string/eertree/task.md, https://ei1333.github.io/library/string/palindromic-tree.hpp, https://hitonanode.github.io/cplib-cpp/string/palindromic_tree.hpp, https://tko919.github.io/library/String/palindromictree.hpp, https://arxiv.org/abs/1506.04862 (pages 1–2); Nyaan and cp-algorithms have no eertree; adamant's blog returned 403/404 (blog 13959 read 2026-11-22, [Source Check](#fetched-2026-11-22-source-check)) | `parent`, `pos`/`palindrome`, `newString` (joint tree), `substringSuffixPalindrome`, generic `palindromicFactorization` adopted |
| `14` | https://cp-algorithms.com/string/lyndon_factorization.html, https://oi-wiki.org/string/lyndon/, https://maspypy.github.io/library/string/lyndon.hpp, https://maspypy.github.io/library/string/lex_min_suffix_for_all_prefix.hpp, https://raw.githubusercontent.com/yosupo06/library-checker-problems/master/string/lyndon_factorization/task.md, https://hitonanode.github.io/cplib-cpp/string/lyndon.hpp, https://arxiv.org/abs/1510.02637 (abstract); Nyaan, suisen, ei1333, KACTL have no Lyndon file | `IncrementalLyndon`, `suffixFactorization`, `nextLyndonWord`, exact-length enumeration adopted |
| `15` | https://raw.githubusercontent.com/kth-competitive-programming/kactl/main/content/strings/MinRotation.h, https://oi-wiki.org/string/minimal-string/, https://cp-algorithms.com/string/lyndon_factorization.html, https://cp-algorithms.com/string/suffix-array.html, https://maspypy.github.io/library/string/minimum_cyclic_shift.hpp, PyRival `strings/min_rotation.py`; Nyaan, ei1333, hitonanode have no rotation files | `minRotationIndices`, `rotationOffset` adopted; `minCyclicShift` merged into `minRotationIndices` |
| `19` | https://maspypy.github.io/library/string/longest_common_subsequence.hpp, https://maspypy.github.io/library/string/count_subsequence.hpp, https://suisen-cp.github.io/cp-library-cpp/library/dp/number_of_subsequences.hpp, https://raw.githubusercontent.com/cheran-senthil/PyRival/master/pyrival/strings/lcs.py, https://oi-wiki.org/dp/basic/, https://atcoder.jp/contests/dp/tasks/dp_f, https://cses.fi/problemset/; Library Checker, KACTL, cp-algorithms, Nyaan, ei1333, hitonanode have no LCS page | `shortestCommonSupersequence`, `lcs3` adopted |

## Fetched 2026-10-16 (ST21/ST09 Sweeps)

Per-row research for `21`, `22`, `23`; pages fetched 2026-10-16 by the completeness researcher. Adopted operations are cited in each evidence document; rejections are in [00-notes.md](00-notes.md).

| Row | Source | Finding |
|---|---|---|
| `21` | https://ics.uci.edu/~goodrich/teach/cs262P/notes/StringMatchingWithFFT.pdf (pp. 1–3), https://github.com/yosupo06/library-checker-problems/blob/master/string/wildcard_pattern_matching/task.md, https://nyaannyaan.github.io/library/string/wildcard-pattern-matching.hpp, https://ei1333.github.io/library/string/wildcard-pattern-matching.hpp, https://maspypy.github.io/library/string/wildcard_pattern_matching.hpp, https://en.wikipedia.org/wiki/Matching_wildcards, https://research.swtch.com/glob, https://cp-algorithms.com/algebra/fft.html; OI Wiki `/string/wildcard/` returned 404 and `/string/match/`, `/math/poly/fft/` do not cover it (the row's `OI` key was dropped) | Clifford–Clifford (random symbol values) and the Fischer–Paterson bitwise decomposition adopted; glob by greedy leftmost segments plus a bit-parallel NFA; no catalog has a glob routine |
| `22` | https://cp-algorithms.com/string/suffix-array.html, https://oi-wiki.org/string/sa/, https://suisen-cp.github.io/cp-library-cpp/library/string/compare_substring.hpp, https://suisen-cp.github.io/cp-library-cpp/library/string/substring_set.hpp, maspypy `string/{all_pairs_lcp, many_string_compare, sort_substrings, lex_max_suffix_for_all_prefix, lex_min_suffix_for_all_prefix, non_dominated_suffix, suffix_lcp_change, substring_abundant_string, basic_substring_structure, enumerate_occurrences, suffix_tree}.hpp` (raw GitHub), Nyaan `string-search.hpp`, ei1333 `suffix-array.hpp`, hitonanode `longest_common_prefix.hpp`, https://arxiv.org/abs/1312.2738, https://drops.dagstuhl.de/entities/document/10.4230/LIPIcs.CPM.2017.24; Barton et al. 2014 and CMR 1998 seen in search results only | KMR `lcp`, many-string `lce`/`comparePieces`, both substring ranks adopted; `allPairsLcp` defined as per-suffix LCP sums (`lcpSums`), `frequencyStatistics` as the histogram by occurrence count; the rest in the notes or, since SUP26, in rows `22` and `55` |
| `23` | https://raw.githubusercontent.com/maspypy/library/main/alg/monoid/rolling_hash.hpp, https://raw.githubusercontent.com/maspypy/library/main/string/deque_rolling_hash.hpp, https://raw.githubusercontent.com/maspypy/library/main/string/rolling_hash.hpp, https://suisen-cp.github.io/cp-library-cpp/library/string/dynamic_rolling_hash.hpp, https://nyaannyaan.github.io/library/string/rolling-hash-on-segment-tree.hpp, https://hitonanode.github.io/cplib-cpp/string/rolling_hash_1d.hpp, https://oi-wiki.org/string/hash/, https://cp-algorithms.com/string/string-hashing.html; CF 580E and BZOJ 1014 write-ups; CSES Palindrome Queries from search results only (the three statements read 2026-11-22, [Source Check](#fetched-2026-11-22-source-check)) | `reverseGet`, `lcs`, `compare` on the point-update and sequence hashes and range assignment in `HashMonoid` adopted; `mutableLcp` became `SequenceHash::lcp` |

## Fetched 2026-10-18 (ST05 Sweep)

Research for `11`; pages fetched 2026-10-18 by the completeness researcher. Adopted operations are cited in [011-suffixtree.md](011-suffixtree.md); rejections are in [00-notes.md](00-notes.md).

| Row | Source | Finding |
|---|---|---|
| `11` | https://maspypy.github.io/library/string/suffix_tree.hpp, https://raw.githubusercontent.com/maspypy/library/main/string/suffix_tree.hpp, https://maspypy.github.io/library/string/basic_substring_structure.hpp, https://raw.githubusercontent.com/kth-competitive-programming/kactl/main/content/strings/SuffixTree.h, https://oi-wiki.org/string/suffix-tree/, https://cp-algorithms.com/string/suffix-tree-ukkonen.html, https://en.wikipedia.org/wiki/Suffix_tree, https://github.com/yosupo06/library-checker-problems/tree/master/string; ei1333, hitonanode and suisen indexes (no suffix tree); Nyaan by search only; Gusfield's textbook not accessed | `step` (maspypy `next`), `suffixLink`, `children`, pre-order ids with `Node::end` (maspypy numbering) adopted; KACTL and cp-algorithms are Ukkonen (`33`); Library Checker has no suffix-tree problem |

## Fetched 2026-10-19 (ST05 Re-sweep)

Research for `11` after the omission sweep; pages fetched 2026-10-19 by the completeness researcher.

| Row | Source | Finding |
|---|---|---|
| `11` | https://raw.githubusercontent.com/ecnerwala/cp-book/master/src/seq/suffix_array.hpp, https://raw.githubusercontent.com/ecnerwala/cp-book/master/src/ds/rmq.hpp, https://api.github.com/repos/ecnerwala/cp-book/contents/src/seq, https://api.github.com/repos/maspypy/library/contents/string, https://raw.githubusercontent.com/maspypy/library/main/string/suffix_tree.hpp, https://en.wikipedia.org/wiki/Suffix_tree, https://oi-wiki.org/string/suffix-tree/, https://raw.githubusercontent.com/kth-competitive-programming/kactl/main/content/strings/SuffixTree.h, https://nyaannyaan.github.io/library/ | `get_split` (LCP and split index of an SA interval over `{lcp, index}` pairs) informs `lca`; its `RangeMinQuery` layout (32-element blocks, in-block bitmasks, sparse table over block minima) is the `split` RMQ; Wikipedia's first occurrence is left out ([00-notes.md](00-notes.md)); nothing else missing |

## Fetched 2026-10-19 (ST21/ST09 Re-sweep)

Research for `21`, `22`, `23` after the omission sweep; pages fetched 2026-10-19 by the completeness researcher.

| Row | Source | Finding |
|---|---|---|
| `21`, `22`, `23` | https://cses.fi/problemset/task/2110, https://cses.fi/problemset/, https://raw.githubusercontent.com/yosupo06/library-checker-problems/master/string/number_of_substrings/task.md, https://raw.githubusercontent.com/maspypy/library/main/string/suffix_automaton.hpp, https://raw.githubusercontent.com/hitonanode/cplib-cpp/master/string/incremental_matching.hpp, https://oi-wiki.org/string/sa/, https://cp-algorithms.com/string/suffix-array.html, GitHub API string listings of maspypy, Nyaan, suisen, ei1333, hitonanode, tko919, koosaga, ecnerwala, PyRival and Library Checker | Nothing new; CSES 2110 (lengths `1..n`) is the only by-length source, so `distinctSubstringsByLength` adds entry 0 for the empty string as maspypy's automaton root range `[0, 1)` does; hitonanode `incremental_matching` is row `34` |

## Fetched 2026-10-19 (ST03 Re-sweep)

Research for `06`–`08` after the omission sweep; pages fetched 2026-10-19 by the completeness researcher. Adopted operations are cited in each evidence document; rejections are in [00-notes.md](00-notes.md).

| Row | Source | Finding |
|---|---|---|
| `06` | https://cp-algorithms.com/string/aho_corasick.html, https://oi-wiki.org/string/ac-automaton/, https://ei1333.github.io/library/string/aho-corasick.hpp, https://nyaannyaan.github.io/library/string/aho-corasick.hpp, https://hitonanode.github.io/cplib-cpp/string/aho_corasick.hpp, https://suisen-cp.github.io/cp-library-cpp/library/string/aho_corasick.hpp, KACTL `AhoCorasick.h`, https://github.com/maspypy/library/tree/main/string, https://cses.fi/problemset/task/2104 | `firstOccurrences` adopted (CSES Pattern Positions); `lastOccurrences` left out |
| `07` | https://cp-algorithms.com/string/suffix-array.html, https://oi-wiki.org/string/sa/, ACL `string.hpp`, KACTL `SuffixArray.h`, https://raw.githubusercontent.com/maspypy/library/main/string/suffix_array.hpp, https://nyaannyaan.github.io/library/string/suffix-array.hpp, https://ei1333.github.io/library/string/suffix-array.hpp, https://ei1333.github.io/library/string/longest-common-substring.hpp, https://hitonanode.github.io/cplib-cpp/string/suffix_array.hpp | No new operation; DC3 left out; byte `longestCommonSubstring` restated as `O(n + m)` (ei1333) |
| `08` | https://oi-wiki.org/string/manacher/, maspypy/Nyaan/ei1333/hitonanode/suisen `manacher.hpp`, KACTL `strings/`, PyRival `strings/`, https://www.luogu.com.cn/problem/CF17E, https://ouuan.github.io/post/cf17e-palisectionmanacher/, https://jkloverdcoi.github.io/2019/08/29/CF17E-Palisection/ | `countPalindromesByEndpoint` adopted (CF 17E Palisection: starts/ends per position by difference arrays over the radii) |

## Fetched 2026-10-19 (Omission Sweep)

Scope `07`, `11`; decisions are in the rows, the ST03, ST05, ST09, ST21 and ST40 plan notes and `00-Guidelines/23-Sweep Ledgers/omissions.md` (Recorded Decisions).

| URL | Used For |
|---|---|
| https://maspypy.github.io/library/string/suffix_tree.hpp | `11` `step` (`next`), per-node `(l, r)` |
| https://oi-wiki.org/string/suffix-tree/ | `11` subtree = SA interval, LCA depth = LCP, `suffixLink` |
| https://raw.githubusercontent.com/ecnerwala/cp-book/master/src/seq/suffix_array.hpp | `11` `lca` (`get_split`) |
| https://cses.fi/problemset/task/2110 | `22` `distinctSubstringsByLength` |
| https://github.com/yosupo06/library-checker-problems/tree/master/string, https://maspypy.github.io/library/string/suffix_array.hpp, https://oi-wiki.org/string/sa/, https://cp-algorithms.com/string/suffix-array.html, https://cp-algorithms.com/string/suffix-tree-ukkonen.html, KACTL `SuffixTree.h`, https://nyaannyaan.github.io/library/string/string-search.hpp, https://ei1333.github.io/library/string/suffix-array.hpp, ecnerwala `src/seq`, koosaga `codes/string/suffix_array.cpp` | Checked; nothing else missing from `07` or `11` |
| https://api.github.com/repos/{maspypy/library/contents/string, NyaanNyaan/library/contents/string, ei1333/library/contents/string, suisen-cp/cp-library-cpp/contents/library/string, hitonanode/cplib-cpp/contents/string} (full listings; the generated index pages truncate) and the suffix-array/LCP files they list | No suffix-tree or weighted-ancestor file outside maspypy; maspypy `suffix_lcp_change` and `basic_substring_structure` are now row `55` (SUP26); the rest are aliases of `07`, `12`, `22`, `31` |
| https://arxiv.org/abs/1406.7716, https://arxiv.org/abs/2103.00462, https://drops.dagstuhl.de/entities/document/10.4230/LIPIcs.CPM.2021.8 | `51`: GLN14 O(n) extra space, O(1) query; BKPR21 O(1) query with linear construction (irreducible LCP values) |

## Fetched 2026-11-08 (Omission Sweep)

Scope `02`–`07` (SUP23); decisions are in the rows, the folder notes (Omission Sweep (2026-11-08)) and `00-Guidelines/23-Sweep Ledgers/omissions.md` (Recorded Decisions).

| URL | Used For |
|---|---|
| https://raw.githubusercontent.com/maspypy/library/main/string/periods.hpp | 27: `borders`, `periods`, `wordRoot` |
| https://cp-algorithms.com/string/z-function.html, https://cp-algorithms.com/string/prefix-function.html, https://oi-wiki.org/string/kmp/ | 02: `DistinctSubstringsDeque`, `distinctSubstrings` |
| https://oi-wiki.org/string/hash/ | 03: `longestCommonSubstringHash`; 28: `longestCommonSubstringHash` (k strings, added 2026-11-14) |
| https://cp-algorithms.com/string/string-hashing.html | 03: `longestCommonSubstringHash` |
| https://oi-wiki.org/string/pam/ | 08: `minPalindromePartition`; 13: `palindromicLength` |
| https://curiouscoding.nl/posts/approximate-string-matching/ | 17: `myersSearch`; 18: `bandedMyersBitVector`, `optimalStringAlignmentBitVector` |
| https://en.wikipedia.org/wiki/Bitap_algorithm | 17: `myersSearch` |
| https://en.wikipedia.org/wiki/Approximate_string_matching | 17: `myersSearch`; 38: `hammingDistances`, `kMismatch`, `approximateOccurrences` |
| https://www.mi.fu-berlin.de/en/inf/groups/abi/teaching/theses/master_dipl/langner_bitvector/dipl_thesis_langner.pdf | 18: `bandedMyersBitVector`, `optimalStringAlignmentBitVector` |
| https://cses.fi/problemset/task/3404 | 19: `huntSzymanskiWitness` |
| https://oi-wiki.org/string/seq-automaton/ | 20: `shortestUncommonSubsequence` |
| https://oi-wiki.org/dp/dp-of-dp/ | 24: `Dfa::fromDp` |
| https://en.wikipedia.org/wiki/DFA_minimization | 24: `Dfa::minimize`, `Dfa::isEmpty` |
| https://en.wikipedia.org/wiki/Regular_language | 24: `Dfa::star`, `Dfa::isEmpty`, `Dfa::countAccepted` |
| https://en.wikipedia.org/wiki/Glushkov%27s_construction_algorithm | 24: `Nfa::fromRegex` |
| https://en.wikipedia.org/wiki/Thompson%27s_construction | 24: `Nfa::fromRegex`, `Nfa::search` |
| https://en.wikipedia.org/wiki/Radix_tree | 25: `RadixTrie::predecessor`, `RadixTrie::split` |
| https://oi-wiki.org/string/trie/ | 25: `RadixTrie::split` |
| https://cp-algorithms.com/string/main_lorentz.html, https://oi-wiki.org/string/main-lorentz/ | 26: `countSquares`, `longestSquare` |
| https://www.luogu.com/article/qfa1j1dh | 27: `borderProgressions` |
| https://arxiv.org/abs/1406.0263 | 27: `isSquareFree`, `isOverlapFree` |
| https://en.wikipedia.org/wiki/Square-free_word | 27: `isSquareFree`; 50: `squareFreeTernaryWord`, `morphismFixedPoint` |
| https://en.wikipedia.org/wiki/Combinatorics_on_words | 27: `isOverlapFree`; 50: `squareFreeTernaryWord`, `morphismFixedPoint` |
| https://raw.githubusercontent.com/maspypy/library/main/string/generalized_suffix_automaton.hpp, https://oi-wiki.org/string/general-sam/ | 28: `GeneralizedSuffixAutomaton::build`, `GeneralizedSuffixAutomaton::step` |
| https://nyaannyaan.github.io/library/string/rolling-hash-2d.hpp, https://hitonanode.github.io/cplib-cpp/string/rolling_hash_2d.hpp, https://raw.githubusercontent.com/maspypy/library/main/string/rolling_hash_2d.hpp | 32: `Hash2D::hashOf` |
| https://arxiv.org/html/2409.19576, https://arxiv.org/abs/2409.19576 | 33: `popFront` |
| https://arxiv.org/abs/1801.07449 | 33: `popFront`; 44: `SlidingWindowSuffixAutomaton::isSubstring` |
| https://oi-wiki.org/string/suffix-tree/ | 33: `step`, `suffixLink` |
| https://topic.alibabacloud.com/a/codeforces-163ee-government-ac-automaton-dfs-sequence--tree-array_8_8_30244620.html, https://oi-wiki.org/string/ac-automaton/ | 34: `ToggleAhoCorasick::activate` |
| https://hitonanode.github.io/cplib-cpp/string/incremental_matching.hpp, https://hitonanode.github.io/cplib-cpp/string/aho_corasick_online.hpp | 34: `OnlineAhoCorasick::countPatterns` |
| https://oi-wiki.org/string/suffix-bst/ | 35: `SuffixBalancedTree::occurrenceCount` |
| https://github.com/xxsds/DYNAMIC | 36: `DynamicFmIndex::pushFront`; 46: `RlBwt::access` |
| https://arxiv.org/abs/2310.13174 | 38: `hammingDistances` |
| https://arxiv.org/abs/2210.02292v1, https://arxiv.org/abs/2210.02292 | 39: `shortestAbsentPalindromeInRange` |
| https://arxiv.org/abs/1905.08974 | 40: `cartesianTreeMatch` |
| https://en.wikipedia.org/wiki/De_Bruijn_sequence, https://arxiv.org/abs/1510.02637 | 41: `deBruijnDecode` |
| https://en.wikipedia.org/wiki/LZ77_and_LZ78 | 42: `lzwDecode` |
| https://www-igm.univ-eiffel.fr/~lecroq/string/node26.html | 43: `breslauerTwoWay` |
| https://oi-wiki.org/string/sa-optimal-inplace/ | 43: `inPlaceSuffixSort` |
| https://maspypy.github.io/library/string/double_ended_palindromic_tree.hpp, https://gist.github.com/NachiaVivias/6ccf981deb58a53497bffd28b45acf88, https://github.com/yosupo06/library-checker-problems/blob/master/string/palindromes_in_deque/task.md | 45: `DoubleEndedPalindromicTree::size` |
| https://arxiv.org/abs/1809.02792 | 46: `RIndex::saAccess` |
| https://arxiv.org/abs/2006.05104, https://arxiv.org/abs/2112.04271 | 46: `MoveStructure::build` |
| https://arxiv.org/abs/1802.05906 | 46: `RIndex::matchingStatistics` |
| https://arxiv.org/abs/2205.01576 | 46: `RIndex::matchingStatistics`, `RIndex::maximalUniqueMatches` |
| https://arxiv.org/abs/1705.10382 | 46: `RlBwt::countLess` |
| https://arxiv.org/abs/1511.02612, https://arxiv.org/abs/1605.09558 | 47: `DynamicString::occurrences` |
| https://arxiv.org/abs/0707.3619 | 48: `maxCliqueCircleGraph` |
| https://en.wikipedia.org/wiki/Fibonacci_word | 50: `fibonacciBit`, `morphismFixedPoint` |
| https://en.wikipedia.org/wiki/Sturmian_word | 50: `standardWord`, `isBalancedWord` |
| https://en.wikipedia.org/wiki/Multi-key_quicksort, https://en.wikipedia.org/wiki/Ternary_search_tree, https://sedgewick.io/ | 52: `TernarySearchTree`; Miscellaneous `11`: `multikeyQuicksort` |
| https://en.wikipedia.org/wiki/CYK_algorithm, https://oi-wiki.org/misc/fsm/ | 53: `Cfg::addRule` |
| https://en.wikipedia.org/wiki/Suffix_automaton | 54: `Cdawg::build` |

## Fetched 2026-11-10 (SUP26 Re-review)

Pages the SUP26 re-review read to confirm the items it returned to rows ([00-notes.md](00-notes.md), SUP26 Re-review (2026-11-10)).

- <https://raw.githubusercontent.com/maspypy/library/main/string/basic_substring_structure.hpp>
- <https://raw.githubusercontent.com/maspypy/library/main/string/substring_abundant_string.hpp>
- <https://suisen-cp.github.io/cp-library-cpp/library/string/substring_set.hpp>
- <https://raw.githubusercontent.com/suisen-cp/cp-library-cpp/main/library/util/run_length_encoder.hpp>
- <https://cp-algorithms.com/string/prefix-function.html>
- <https://en.wikipedia.org/wiki/Maximal_pair>
- <https://en.wikipedia.org/wiki/Gap_penalty>
- <https://en.wikipedia.org/wiki/Levenshtein_automaton>
- <https://en.wikipedia.org/wiki/Move-to-front_transform>
- <https://www.luogu.com.cn/problem/P4555>
- <https://www.luogu.com.cn/problem/P1819>
- <https://www.luogu.com.cn/problem/CF10D>

## Fetched 2026-11-12 (ST01 Re-sweep)

Rows `01` and `02` (package ST01): nothing missing beyond `DistinctSubstringsDeque`; no catalog defines a double-ended distinct-substring counter with more operations or a better bound than one Z pass per update (cp-algorithms and OI Wiki give the append formula and say the other ends work alike). Naive O(n^3)/O(n^2) prefix functions, naive Z and Z by hash with binary search are dominated slower forms.

| URL | Used For |
|---|---|
| https://cp-algorithms.com/string/z-function.html, https://oi-wiki.org/string/z-func/ | 02: `DistinctSubstringsDeque` contract (non-empty substrings, length minus max z) |
| https://cp-algorithms.com/string/prefix-function.html, https://oi-wiki.org/string/kmp/ | 01: every application section; aliases |
| https://raw.githubusercontent.com/kth-competitive-programming/kactl/main/content/strings/KMP.h, https://github.com/kth-competitive-programming/kactl/tree/main/content/strings | 01, 02: aliases only |
| https://atcoder.github.io/ac-library/production/document_en/string.html | 01: ACL has no prefix function |
| https://raw.githubusercontent.com/maspypy/library/main/string/kmp.hpp, https://maspypy.github.io/library/string/z_algorithm.hpp | 01, 02: aliases only |
| https://hitonanode.github.io/cplib-cpp/string/mp_algorithm.hpp, https://hitonanode.github.io/cplib-cpp/string/z_algorithm.hpp | 01, 02: aliases only |
| https://nyaannyaan.github.io/library/, https://ei1333.github.io/library/, https://suisen-cp.github.io/cp-library-cpp/ | 01, 02: no further operation (index pages, first 100k characters) |
| https://github.com/cheran-senthil/PyRival/tree/master/pyrival/strings | 01, 02: aliases only; `string_find` is row `16` |
| https://github.com/yosupo06/library-checker-problems/tree/master/string | 02: `zalgorithm` covered; no deque distinct-substring problem |
| https://api.github.com/repos/ei1333/library/contents/string, https://api.github.com/repos/ei1333/library/git/trees/master?recursive=1, https://raw.githubusercontent.com/ei1333/library/master/string/z-algorithm.hpp | `/finish` follow-up 2026-11-13: ei1333 has no KMP/MP file; its `ZAlgorithm` is incremental Z (row `30`) |
| https://api.github.com/repos/NyaanNyaan/library/contents/string, https://raw.githubusercontent.com/NyaanNyaan/library/master/string/z-algorithm.hpp, https://raw.githubusercontent.com/NyaanNyaan/library/master/string/string-search.hpp | `/finish` follow-up: `z_algorithm` is `zFunction`; no KMP/MP file; `string-search` is suffix-array search |
| https://api.github.com/repos/suisen-cp/cp-library-cpp/contents/library/string, https://raw.githubusercontent.com/suisen-cp/cp-library-cpp/main/library/string/morris_pratt.hpp | `/finish` follow-up: `morris_pratt` is `prefixFunction` (n + 1 entries, `-1` first), `all_periods` is `prefixPeriods` (with a divisor filter), `min_period` is `prefixPeriod`, `MatcherMP` is `kmpOccurrences` |
| https://raw.githubusercontent.com/emthrm/cp-library/master/include/emthrm/string/morris-pratt.hpp, https://raw.githubusercontent.com/emthrm/cp-library/master/include/emthrm/string/knuth-morris-pratt.hpp, https://raw.githubusercontent.com/emthrm/cp-library/master/include/emthrm/string/z_algorithm.hpp | `/finish` follow-up: `border`/`match` are `prefixFunction`/`kmpNext`/`kmpOccurrences`; `period(idx)` is `idx - pi[idx - 1]`; `MorrisPratt::add` (append to the pattern, amortized O(1)) is the one candidate absent from row `01`; it became `KmpMatcher::pushBack` (user decision 2026-11-13) |

## Fetched 2026-11-14 (ST02 Re-sweep)

Rows `03`, `04` and `05` (package ST02): nothing missing beyond `longestCommonSubstringHash`. The omissions and dominated forms are in [00-notes.md](00-notes.md) (ST01, ST02, and ST19 Re-audit (2026-10-08)).

| URL | Used For |
|---|---|
| https://oi-wiki.org/string/hash/, https://cp-algorithms.com/string/string-hashing.html | 03: `longestCommonSubstringHash` (two strings); k strings to `28`; dominated hash applications |
| https://raw.githubusercontent.com/kth-competitive-programming/kactl/main/content/strings/Hashing.h | 03: the modulo `2^64 - 1` ring, dominated |
| https://raw.githubusercontent.com/maspypy/library/main/string/rolling_hash.hpp, https://raw.githubusercontent.com/maspypy/library/main/string/rolling_hash_field.hpp, https://raw.githubusercontent.com/maspypy/library/main/string/longest_common_substring.hpp | 03: aliases; the suffix-array LCS is row `07` |
| https://raw.githubusercontent.com/maspypy/library/main/graph/ds/rolling_hash_on_tree.hpp | 03: tree-path hash, in the backlog as `treePathHash` (SUP38) |
| https://nyaannyaan.github.io/library/string/rolling-hash.hpp, https://ei1333.github.io/library/string/rolling-hash.hpp, https://suisen-cp.github.io/cp-library-cpp/library/string/rolling_hash.hpp, https://hitonanode.github.io/cplib-cpp/string/rolling_hash_1d.hpp | 03: aliases only |
| https://raw.githubusercontent.com/cheran-senthil/PyRival/master/pyrival/strings/hashing.py | 03: single-prime two-base hashing, dominated |
| https://oi-wiki.org/string/trie/, https://raw.githubusercontent.com/maspypy/library/main/string/trie.hpp, https://nyaannyaan.github.io/library/string/trie.hpp, https://ei1333.github.io/library/structure/trie/trie.hpp, https://hitonanode.github.io/cplib-cpp/string/trie_light.hpp | 04: aliases only; binary-trie applications are Data Structures `26`/`72` |
| https://cp-algorithms.com/string/manacher.html, https://oi-wiki.org/string/manacher/, https://raw.githubusercontent.com/maspypy/library/main/string/manacher.hpp, https://raw.githubusercontent.com/cheran-senthil/PyRival/master/pyrival/strings/LPSubstr.py | 05: aliases; dominated radius methods |
| https://github.com/yosupo06/library-checker-problems/tree/master/string | 03–05: no further problem |

## Fetched 2026-11-22 (Source Check)

The user supplied these copies on 2026-11-22, filed under `95-Resources/00-index.md` (Storage). Page numbers are the PDF's, with the printed ones in parentheses.

| Source | URL | Filed Copy | SHA-256 | Read | Finding |
|---|---|---|---|---|---|
| M. Kufleitner, "On Bijective Variants of the Burrows-Wheeler Transform", arXiv 0908.0239, 2009 | https://arxiv.org/abs/0908.0239 | `13-Papers/043-bijective_burrows_wheeler_transforms-kufleitner_2009.pdf` | `86d5810c51a21efccf4fb13c54a40423115f9f65f01f528ca4cd31ecb5e17c63` | pp. 1–4 (§1, §2: Lyndon factorization, ω-order, standard permutation), pp. 6–8 (§4: the bijective BWT, Lemma 7, Theorem 8, Example 9) | Confirms row 29 `bijectiveBwt` and `inverseBijectiveBwt`; see [029-bwt.md](029-bwt.md#sources). |
| C. Boucher, D. Cenzato, Zs. Lipták, M. Rossi, M. Sciortino, "Computing the original eBWT faster, simpler, and with less memory", arXiv 2106.11191, 2021 | https://arxiv.org/abs/2106.11191 | `13-Papers/044-original_ebwt_faster-boucher_2021.pdf` | `fd5922e322b7ee05c9beba33c8b69dd7c7135971ca3ca8da7fb9752817f59239` | pp. 1–4 (abstract, §1, §2–2.1), p. 6 (start of §3) | Row 29: the conjugate array breaks ties between equal rotations by start, as `sortCyclicRotations` does, and `BWT(S^k)` repeats each symbol of `BWT(S)` `k` times, the root reduction `sortCyclicRotations` uses. The eBWT serves genome collections, which agrees with its rejection in [00-notes.md](00-notes.md). p. 6 cites a linear-time bijective BWT (Bannai et al., CPM 2021), faster than `bijectiveBwt`; see [029-bwt.md](029-bwt.md#limits-and-handoffs). |
| M. I. Abouelhoda, S. Kurtz, E. Ohlebusch, "Replacing suffix trees with enhanced suffix arrays", J. Discrete Algorithms 2(1) (2004) 53–86 | https://doi.org/10.1016/S1570-8667(03)00065-0 | `13-Papers/045-enhanced_suffix_arrays-abouelhoda_2004.pdf` | `6bfa839db4f90e22041c102e8b230b1af55ee84186a9c0201de3881af824377b` | pp. 1–3 (53–55): abstract, §1; pp. 4–5 (56–57): §2; pp. 6–7 (58–59): §3.1–3.3, Definitions 3.1 and 3.2, Lemma 3.3; pp. 9–11 (61–63): §4, Algorithm 4.1, Definition 4.2, Theorem 4.3, Algorithm 4.4 | Confirms row 11's construction and supermaximal-repeat test; see [011-suffixtree.md](011-suffixtree.md#sources). |
| E. W. Myers, "An applicative random-access stack", Inf. Process. Lett. 17(5) (1983) 241–248 | https://doi.org/10.1016/0020-0190(83)90106-0 | `13-Papers/046-applicative_random_access_stack-myers_1983.pdf` | `6c089258f3f56fd60c9d64e8898226d4e4ffd4052e2715a7fef7bfa7a083259b` | pp. 1–7 (241–247): §2 skew-binary numbers, §3 `PUSH` and `FIND`, Lemma 3, §4 Lemma 4 and Corollary 5 | Confirms row 11 `weightedAncestor` jump pointers; see [011-suffixtree.md](011-suffixtree.md). |
| Z. Galil, "On improving the worst case running time of the Boyer-Moore string matching algorithm", CACM 22(9) (1979) 505–508 | https://doi.org/10.1145/359146.359148 | `13-Papers/047-boyer_moore_worst_case-galil_1979.pdf` | `f2b7bbc89e4a1ee4e4bf28ca28f14a656457ad559bf4d7ee8f0867ec2bd409c9` | pp. 1–4 (505–508), all of the paper | Confirms row 16 `boyerMoore` and its linear bound; see [016-string_matching.md](016-string_matching.md#sources). |
| Codeforces 914F, "Substrings in a String" | https://codeforces.com/problemset/problem/914/F | `14-Web Pages/027-codeforces_914f-substrings_in_a_string.pdf` | `12f8efbda37454d80c4131fab0a0d0af0fc6307045772d7c475ee1b8389d153d` | pp. 1–2 | Row 17 `BitsetText`: point updates and occurrence counts of `y` inside `s[l, r]`; the statement names no technique. |
| Codeforces 963D, "Frequency of String" | https://codeforces.com/problemset/problem/963/D | `14-Web Pages/027-codeforces_963d-frequency_of_string.pdf` | `bdd8a2916182264f53ad62d44b14bb2b082f9ddf975cd95438a248471579d572` | pp. 1–2 | Row 17: for each query `(k, m)`, the shortest substring of `s` with `k` occurrences of `m` (distinct `m`, total length at most `10^5`), answered from the occurrence list (`BitsetText::occurrences`). |
| Codeforces 580E, "Kefa and Watch" | https://codeforces.com/problemset/problem/580/E | `14-Web Pages/028-codeforces_580e-kefa_and_watch.pdf` | `6b759ea0893a1ce7ad679eb6507fe3cfba3df1080b42b0c0ee48b75ed67e2b61` | pp. 1–2 | Row 23: range assignment of a digit and the test "`s[l, r]` has period `d`"; see [023-dynamicstringhash.md](023-dynamicstringhash.md#sources). |
| CSES 2420, "Palindrome Queries" | https://cses.fi/problemset/task/2420 | `14-Web Pages/028-cses_2420-palindrome_queries.pdf` | `8e9283d100cb0a242b7ae018783bf633abff7155368877cc153568ffd639facb` | pp. 1–2 | Row 23: point update and palindrome test, `n, m ≤ 2 · 10^5`. |
| Luogu P4036, "[JSOI2008] 火星人" (BZOJ 1014); rendered as images (broken CJK text layer) | https://www.luogu.com.cn/problem/P4036 | `14-Web Pages/028-luogu_p4036-jsoi2008_martian.pdf` | `00b318d834bc00028f429ab12b5334913a38e047da482b6be13d90980197fdbe` | pp. 2–3 | Row 23: `Q x y` (LCQ, the longest common prefix of two suffixes), `R x d` (replace), `I x d` (insert after `x`); `M ≤ 150000`, length at most `10^5`, at most `10^4` queries. |
| SPOJ BWHEELER, "Burrows Wheeler Precompression" | https://www.spoj.com/problems/BWHEELER/ | `14-Web Pages/028-spoj_bwheeler-burrows_wheeler_precompression.pdf` | `df5720d910e3a9708aa4c64afe90dc0a116f7b05f31d93dccfa0220f7a749308` | pp. 1–3 | Row 29: invert the last column of the sorted rotations given the 1-based row `R` of the input; see [029-bwt.md](029-bwt.md#sources). |
| adamant, "Palindromic tree: behind the scenes", Codeforces blog 13959 | https://codeforces.com/blog/entry/13959 | `14-Web Pages/028-codeforces_blog_13959-palindromic_tree.pdf` | `b2653f3998a4429666616d03cca29a602f57af4e1dbd6d66e28cb2c2f1ae113d` | pp. 1–3 (the post) | Row 13: two roots of lengths `-1` and `0` with a suffix link from the second to the first, at most `n + 2` nodes, amortized linear appends. Row 45 and [00-notes.md](00-notes.md): rollback breaks the amortization (`aa…ab` with `b` removed and re-added), so the post keeps per-symbol or "smart" links for non-amortized appends. |

## Fetched 2026-11-27 (Omission Sweep)

Candidates of the 2026-11-27 catalog survey, applied the same day; the catalog pages they came from are listed in `00-Guidelines/23-Sweep Ledgers/Docs/00-catalog-survey.md` (Sources), and the decisions are in the rows, the folder notes (Omission Sweep (2026-11-27)) and `00-Guidelines/23-Sweep Ledgers/omissions.md` (Recorded Decisions).

| URL | Used For |
|---|---|
| https://api.github.com/repos/dacin21/dacin21_codebook/git/trees/master?recursive=1 | repository file list for the candidate check |
| https://raw.githubusercontent.com/dacin21/dacin21_codebook/master/strings/palindrome_dsu.cpp | `palindromeConstraintClasses` |
| https://raw.githubusercontent.com/dacin21/dacin21_codebook/master/strings/anti_hash.cpp | `antiHashTree`, `antiHashBirthday`, `antiHash` |
| https://api.github.com/repos/spaghetti-source/algorithm/git/trees/master?recursive=1 | repository file list for the candidate check |
| https://raw.githubusercontent.com/spaghetti-source/algorithm/master/data_structure/segment_recognizer.cc | candidate check |
| https://api.github.com/repos/ShahjalalShohag/code-library/git/trees/main?recursive=1 | repository file list for the candidate check |
| https://raw.githubusercontent.com/ShahjalalShohag/code-library/main/Strings/Palindromic%20Tree%20Persistent.cpp | `RollbackPalindromicTree::longestPalindrome` |
| https://raw.githubusercontent.com/ShahjalalShohag/code-library/main/Strings/Suffix%20Automaton%20Distinct%20Substring%20Queries%20in%20Range.cpp | candidate check |
| https://raw.githubusercontent.com/old-yan/CP-template/main/STR/RollbackKMP.md | `KmpMatcher::popBack` |
| https://raw.githubusercontent.com/ShahjalalShohag/code-library/main/Strings/Aho%20Corasick%20All%20Pair%20Occurrence%20Relation.cpp | candidate check |

## Fetched 2026-11-28 (Omission Sweep)

The sources the user placed for the catalog survey, sampled on 2026-11-28 (`00-Guidelines/23-Sweep Ledgers/Docs/00-catalog-survey.md`, What Was Applied? (2026-11-28)); the decisions are in the rows, the package notes and follow-ups, and the folder notes (Omission Sweep (2026-11-28)). The Items column counts this folder's candidate decisions that cite the key.

| Key | Source | URL | Filed Copy | Items |
|---|---|---|---|---|
| ALGOWIKI | MIT Algorithm Wiki, problem families index, saved page | https://algorithm-wiki.org/families | `95-Resources/14-Web Pages/050-algorithm_wiki-index.pdf` | 13 |
| EOA | Kao (ed.), Encyclopedia of Algorithms, 2nd ed. (2016) | https://link.springer.com/referencework/10.1007/978-1-4939-2864-4 | `95-Resources/13-Papers/058-encyclopedia_of_algorithms-kao_2016.pdf` | 28 |
| GUSFIELD | Gusfield, Algorithms on Strings, Trees, and Sequences (1997) | https://doi.org/10.1017/CBO9780511574931 | `95-Resources/13-Papers/062-algorithms_on_strings_trees_sequences-gusfield_1997.pdf` | 24 |
| JEWELS | Crochemore, Rytter, Jewels of Stringology (2002) | https://doi.org/10.1142/4838 | `95-Resources/13-Papers/063-jewels_of_stringology-crochemore_2002.pdf` | 11 |
| MEHTASAHNI | Mehta, Sahni (eds.), Handbook of Data Structures and Applications, 2nd ed. (2018) | https://www.routledge.com/Handbook-of-Data-Structures-and-Applications/Mehta-Sahni/p/book/9780367572006 | `95-Resources/13-Papers/064-handbook_of_data_structures-mehta_2018.pdf` | 8 |
| NAVARRO | Navarro, Compact Data Structures: A Practical Approach (2016) | https://doi.org/10.1017/CBO9781316588284 | `95-Resources/13-Papers/067-compact_data_structures-navarro_2016.pdf` | 15 |
| TAOCP | Knuth, The Art of Computer Programming, Volume 4A: Combinatorial Algorithms, Part 1 (2011) | https://www-cs-faculty.stanford.edu/~knuth/taocp.html | `95-Resources/13-Papers/065-taocp_4a-knuth_2011.pdf` | 1 |
| TAOCP | Knuth, The Art of Computer Programming, Volume 4B: Combinatorial Algorithms, Part 2 (2022) | https://www-cs-faculty.stanford.edu/~knuth/taocp.html | `95-Resources/13-Papers/066-taocp_4b-knuth_2022.pdf` | 1 |

## Returned from the Backlog 2026-12-18 (User Decision)

The user returned these general forms from the backlog to their rows as planned operations, although no contest source asks for them exactly ([omissions.md](../../00-Guidelines/23-Sweep%20Ledgers/omissions.md), Recorded Decisions, 2026-12-18). `Finding` and `URL` give the asked case and its source, from the removed backlog lead.

| Row | Operation | URL | Finding |
|---|---|---|---|
| 028 | `overlapMatrix` (every ordered pair of k strings) | https://archive.topcoder.com/SRM/ProblemStatement/pm/17863/index.html | one pair, TopCoder 17863 |
| 028 | `GeneralizedSuffixArray::documentOf` | https://github.com/stevenhalim/cpbook-code/blob/master/ch6/sa_lcp.cpp | the owner of a suffix over two strings, CP4 sa_lcp.cpp |
| 022 | `occurrenceCountInRange` (any pattern per query) | https://codeforces.com/contest/1016/problem/B | one fixed pattern, Codeforces 1016B |

## Fetched 2026-12-22 (Index Re-read)

RE05 read the catalog indexes in full ([00-index-reread.md](../../00-Guidelines/23-Sweep%20Ledgers/Docs/00-index-reread.md)); each source below states or implements the operations it is listed for. Library files are at the named commit.

| Source | URL | Filed Copy | SHA-256 | Used For |
|---|---|---|---|---|
| maspypy/library graph/ds/rolling_hash_on_tree.hpp (commit a00811c) | https://maspypy.github.io/library/graph/ds/rolling_hash_on_tree.hpp | `14-Web Pages/079-github_maspypy_graph_ds_rolling_hash_on_tree-rolling_hash_on_tree.hpp` | `1984a23fa47c55b5697de3b46c584665a52191122b3cadbf8b9f05cdf25aff84` | 003: `TreePathHash` |
| maspypy/library string/all_pairs_lcp.hpp (commit a00811c) | https://maspypy.github.io/library/string/all_pairs_lcp.hpp | `14-Web Pages/079-github_maspypy_string_all_pairs_lcp-all_pairs_lcp.hpp` | `c0e710a4fc89ae014f7f39b4f12138c26662d7b97e1516939cc88900390aff25` | 019: `allPairsLcp` |
| OI-wiki/OI-wiki docs/dp/opt/state.md (commit baa9908) | https://oi-wiki.org/dp/opt/state/ | `14-Web Pages/079-github_oi_wiki_docs_dp_opt_state-state.md` | `1688bd5203dff850063d7619820bf6028ec650605eec8914eaa8907938be7199` | 019: `lcsShort` |
| suisen-cp/cp-library-cpp library/string/substring_set.hpp (commit c49e847) | https://suisen-cp.github.io/cp-library-cpp/library/string/substring_set.hpp | `14-Web Pages/079-github_suisen_cp_string_substring_set-substring_set.hpp` | `105400425364e9557f79e61368ebd841dff7eb993fa41de2738398451512d55a` | 022: `SubstringOrder::distinctSubstringRank`, `SubstringOrder::distinctSubstringCountLeq`, `SubstringOrder::minGeq`, `SubstringOrder::maxLess` |
| LOJ 2064 「HAOI2016」找相同字符 | https://loj.ac/p/2064 | `14-Web Pages/079-loj_2064-haoi2016_equal_substrings.json` | `083b4390e0a00deacd73c1533cc259650dabf2bf5c86dc1a436916593838d416` | 022: `commonSubstringPairCount` |
| UOJ 131 【NOI2015】品酒大会 | https://uoj.ac/problem/131 | `14-Web Pages/079-uoj_131-noi2015_wine_tasting.html` | `a90fc90d241d9b5bd7c89cfa771385cbf0d49c9f615b1028a501435ff73400e1` | 022: `lcpPairStatistics` |
| OI-wiki/OI-wiki docs/string/sa.md (commit baa9908) | https://oi-wiki.org/string/sa/ | `14-Web Pages/079-github_oi_wiki_docs_string_sa-sa.md` | `2ed8b6bf58547719f742875d8dacd9bbbf64afc910ca331c7fba8574cf5b683b` | 022: `lexMinFromEnds`; 022: `lcpPairStatistics`, `commonSubstringPairCount` |
| maspypy/library other/DFA.hpp (commit a00811c) | https://maspypy.github.io/library/other/DFA.hpp | `14-Web Pages/079-github_maspypy_other_dfa-dfa.hpp` | `6ef4cdeb4f390c54e6e64a5956b88d98b35605c03eb21e4d6e47a6d0c5f445b6` | 024: `Dfa::inferFromOutputs` |
| CSES 1755 Palindrome Reorder | https://cses.fi/problemset/task/1755 | `14-Web Pages/079-cses_1755-palindrome_reorder.html` | `5064925ac4281b88229dd44bf6e5002410211ddfd003db65053d988efcd620ba` | 031: `palindromeRearrangement` |

## Fetched 2026-12-22 (SUP26 Limits Recheck)

| Source | URL | Filed Copy | SHA-256 | Used For |
|---|---|---|---|---|
| spaghetti-source/algorithm string/edit_distance_NFA.cc | https://github.com/spaghetti-source/algorithm/blob/master/string/edit_distance_NFA.cc | `14-Web Pages/080-github_spaghetti_source_string_edit_distance_nfa-edit_distance_nfa.cc` | `5eab6792414cd090bae0336405c1221db97583f5a77d6dc0da86085735d2b5a2` | 056: `sequenceToGraphAlignment` (edit distance of two NFAs by Dijkstra on the product graph; the row fixes one side to a string) |

## Fetched 2026-12-25 (Omission Sweep)

Operations adopted from the scan of the libraries that Library Checker users link ([00-profile-libraries.md](<../../00-Guidelines/23-Sweep Ledgers/Docs/00-profile-libraries.md>)). The scan read every linked file and statement; copies are in `95-Resources/14-Web Pages/087-library_checker_profiles-cited_files_and_statements.zip` (SHA-256 `cccb63998b0bd183251ba6d95b6ee333a847eb34f095c74b3bcce3ccc0af1904`), and a library link names the commit read.

`Contract` describes the linked library file. Where the operation's name is narrower, the judge problem asks only that part, and the rest waits in the [backlog](<../../00-Guidelines/23-Sweep Ledgers/backlog.md>). `Key` names the sources that ask for the operation (`09-sources.md`, Scope Matching); a linked library not named there is a lead or has no source key.

| Row | Operation | Contract | Key | URL |
|---|---|---|---|---|
| 001 | erasePattern (repeated leftmost deletion, number of deletions) | text and nonempty pattern; result after deleting the leftmost occurrence until none is left, and the number of deletions; stack of KMP states, O(n + m) | LUOGU, ATCODER | https://www.luogu.com.cn/problem/P4824 https://atcoder.jp/contests/abc328/tasks/abc328_d https://github.com/reinsirk/sirkit-cpp-library/blob/a97b9b7/String/Pattern_Erasure/components/body.inc |
| 001 | longestPeriodicRun (copies of t in the infinite s) | nonempty s and t; maximum r with t^r a substring of s repeated for ever, least start, or infinite; O(n + m) | ATCODER | https://atcoder.jp/contests/abc135/tasks/abc135_f https://github.com/reinsirk/sirkit-cpp-library/blob/a97b9b7/String/Periodic_Pattern_Runs/components/body.inc |
| 002 | RunLengthZ: sumPrefixLengths (mod p) | n runs with counts to 2^64 - 1; Z value of any expanded position in O(log n), sum of all Z values in O(n) | YUKI | https://yukicoder.me/problems/no/1848 https://github.com/reinsirk/sirkit-cpp-library/blob/a97b9b7/String/Run_Length_Z/components/body.inc |
| 004 | PrefixBlockTrie: insert, block (prefix), allowedCount | multiset of strings and a set of forbidden prefixes, both changed online; number of stored words with no forbidden prefix; O(L) node updates | ATCODER | https://atcoder.jp/contests/abc403/tasks/abc403_e https://github.com/reinsirk/sirkit-cpp-library/blob/a97b9b7/String/Dynamic_Prefix_Filter.cpp |
| 004 | prefixLcpSums (offline appends to k strings) | k strings, operations append (i, c) and query i; final trie, Euler tour and Fenwick; O(total + Q log V) | YUKI | https://yukicoder.me/problems/no/2020 https://github.com/reinsirk/sirkit-cpp-library/blob/a97b9b7/String/Offline_Prefix_Lcp_Sum/components/body.inc |
| 004 | BasicTrie::lcpSum (word against every stored copy) | dictionary with multiplicities and a word; sum of LCP lengths, the sum of prefix counts on its path; O(L) | ATCODER | https://atcoder.jp/contests/abc353/tasks/abc353_e https://github.com/toyuzuko/cplib/blob/aa3f183/cplib/string/trie.py https://github.com/miscalculation53/library/blob/01a8b18/string/internal_trie_query.hpp |
| 006 | wordSegmentation (text as dictionary words, word ids) | dictionary and text; minimum number of words whose concatenation is the text, or none; Aho-Corasick DP, O(n + matches) | LEETCODE, ATCODER | https://leetcode.com/problems/word-break/ https://atcoder.jp/contests/arc065/tasks/arc065_a https://github.com/reinsirk/sirkit-cpp-library/blob/a97b9b7/String/Dictionary_Segmenter/components/body.inc |
| 015 | rotationXorMatches (every shift with its common mask) | two equal-length uint64 sequences; every (k, x); cyclic xor differences matched by Z; O(n) | ATCODER | https://atcoder.jp/contests/abc150/tasks/abc150_f https://github.com/reinsirk/sirkit-cpp-library/blob/a97b9b7/String/Cyclic_Xor_Matches/components/body.inc |
| 016 | stampOrder (stamp positions that print a target, or none) | target and stamp; order of full placements, later ones overwriting, that yields the target, at most n placements; O(n) by two sweeps and a gap search | LEETCODE, ATCODER | https://leetcode.com/problems/stamping-the-sequence/ https://atcoder.jp/contests/abc329/tasks/abc329_e https://github.com/reinsirk/sirkit-cpp-library/blob/a97b9b7/String/Pattern_Stamping.cpp |
| 017 | PrefixBitmapTable: replace (one symbol in a column), prefixCount | N words of equal length W; merge symbol a into b in one column, count the rows starting with a prefix; one bitset per column and symbol, O(N / 64) per symbol | YUKI | https://yukicoder.me/problems/no/2761 https://github.com/reinsirk/sirkit-cpp-library/blob/a97b9b7/String/Prefix_Bitmap_Table.cpp |
| 018 | regexLanguageDistance (letters with ? and *) | two patterns of lowercase letters, each optionally followed by ? or *; minimum Levenshtein distance over a word of each; O(nm) time, O(min) memory | YUKI | https://yukicoder.me/problems/no/874 https://github.com/reinsirk/sirkit-cpp-library/blob/a97b9b7/String/Regex_Language_Edit_Distance.cpp |
| 018 | optimalStringAlignment (insert/delete/substitute/transpose costs); damerauLevenshtein (insert/delete/substitute/transpose costs, 2 transpose >= insert + delete) | two strings and four costs; O(nm) (user decision 2026-12-25) | BRUNOVSKY | https://github.com/brunodccarvalho/competitive/blob/98617c1/code/strings/string_distance.hpp |
| 020 | BalancedPivotSubsequence (longest a^j b c^j in a range): query | byte text and three symbols; for [l, r) the largest j with j lefts, one pivot, j rights as a subsequence and the leftmost pivot; O(n) build, O(1) query by rank bits | ATCODER | https://atcoder.jp/contests/abc381/tasks/abc381_e https://github.com/reinsirk/sirkit-cpp-library/blob/a97b9b7/String/Balanced_Pivot_Subsequence.cpp |
| 020 | PeriodicSubsequenceIndex: contains (every letter repeated k times), maxRepetition | s, copy count N to 2^64 - 1, target t; whether expanded t is a subsequence of s^N, and the largest k; O(m log n) per test | ATCODER | https://atcoder.jp/contests/abc346/tasks/abc346_f https://github.com/reinsirk/sirkit-cpp-library/blob/a97b9b7/String/Repeated_Subsequence.cpp |
| 022 | rotationPairCount (rotations of a at most rotations of b) | equal-length strings; dense ranks of all rotations of k strings through one suffix array, then a prefix count; O(n) | ATCODER | https://atcoder.jp/contests/abc272/tasks/abc272_f https://github.com/reinsirk/sirkit-cpp-library/blob/a97b9b7/String/Cyclic_Rotation_Order.cpp https://github.com/reinsirk/sirkit-cpp-library/blob/a97b9b7/String/Cyclic_Rotation_Order/components/body.inc |
| 022 | lexMinInterleave (k strings, each kept in order) | k strings; lexicographically smallest merge keeping each string in order; suffix ranks with a high terminator and a heap, O(L log k) | YUKI | https://yukicoder.me/problems/no/205 https://github.com/reinsirk/sirkit-cpp-library/blob/a97b9b7/String/Lexicographic_String_Shuffle/components/body.inc |
| 022 | secondLexMinConcatenation (k strings, second smallest over all orders) | at least two strings; second entry of the sorted list of all k! concatenations, equal ones counted apart; O(k log k + L) | ATCODER | https://atcoder.jp/contests/abc434/tasks/abc434_f https://github.com/reinsirk/sirkit-cpp-library/blob/a97b9b7/String/Lexicographic_Concatenation/components/body.inc |
| 024 | countAvoiding (length n, no listed substring, linear recurrence for large n) | pattern list and alphabet; reachable safe Aho-Corasick states as a Dfa, and the number of length-n strings mod p by DP or, for large n, by the linear recurrence | ATCODER | https://atcoder.jp/contests/abc305/tasks/abc305_g https://github.com/firiexp/library/blob/c2ed521/string/automaton/avoid_patterns.cpp https://github.com/reinsirk/sirkit-cpp-library/blob/a97b9b7/String/Pattern_Avoidance/components/body.inc https://github.com/toyuzuko/cplib/blob/aa3f183/cplib/string/automaton_dp.py |
| 024 | countContainingAll (length n, every pattern occurs) | transition table and a bit mask per state; walks of length n whose visited masks OR to full, mod p; O(2^b n (V + E)) | ATCODER | https://atcoder.jp/contests/abc419/tasks/abc419_f https://github.com/toyuzuko/cplib/blob/aa3f183/cplib/string/automaton_dp.py |

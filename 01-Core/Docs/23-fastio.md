# 23-fastio.hpp — Evidence

`23-fastio.hpp` implements `FastInput<N>` and `FastOutput<N>` over a borrowed `FILE*`: bytes, tokens (zero-copy views), lines, integers through 128 bits in bases 2–36, exactly rounded `float`/`double`, text-number hooks (`InfInt`, `InfIntMini`, `Rational`), variadic `read`/`print` over ranges, pairs and tuples, and explicit EOF, flush and error handling. It has been a Core full type since 2026-11-01 (user decisions 2026-11-01, [10-decisions.md](../../00-Guidelines/10-decisions.md)); its predecessors are in Legacy Mapping. It depends on `01-template.hpp` only; the hooks are concepts, so it includes no other Core type.

## Contracts

### FastIoStatus

`Ok`, `Eof`, `Invalid`, `Overflow`, `Error`. Every read operation sets `FastInput::status`. Precedence when several apply to one token: `Error` (a `FILE` read error before the token boundary) over `Invalid` (syntax) over `Overflow` (out of range).

### FastInput

- Template: `N = 0` reads the whole stream at construction: a private read-only mapping of a regular file from its current offset under `#ifdef __linux__` (`fstat`, `mmap` with `MAP_POPULATE`), else every byte `fread` returns into a vector; the destructor unmaps. `N = 1` reads one byte per refill, for interactive protocols (bulk `fread` may wait on a live pipe; flush prompts explicitly; [050-interactive.md](../../06-Miscellaneous/Docs/050-interactive.md)). Pipes and terminals take the vector path of `N = 0`. `N > 1` is a buffer of `N` bytes (default 65,536). Memory: `N` bytes plus a copy of a token that crosses a refill, or for `N = 0` the stream (the mapping, or the vector, which may reach twice the stream).
- Ownership: borrows a nonnull, open, byte-oriented `FILE*` (default `stdin`, asserted) that must outlive the object; never closes it, changes global stream settings or ties output. Copy and move are deleted. For `N > 0` construction and destruction do no I/O. Use one reader per stream; do not mix other readers or seek while it is active. Unused read-ahead is not returned to the stream.
- `peek()`, `get()`: next unsigned byte `0..255` or `EOF`; only `get` consumes. NUL and high bytes are data. `space(c)` is exactly ASCII space, `\t`, `\n`, `\v`, `\f`, `\r`; `skipSpace()` returns whether a nonspace byte remains.
- `readChar(char &)`: skip whitespace, consume one byte. `readToken(string_view &)`: skip whitespace, return a maximal nonspace token, leave the delimiter unread. The view points into the input (the buffer, the mapping or the vector) unless the token crossed a refill, when it points into the reader's token copy; for `N > 0` it stays valid until the next read operation, for `N = 0` for the reader's lifetime. `readToken(string &)` copies the view.
- `readLine(string &)`: bytes up to and excluding the next `\n`, which is consumed, with one trailing `\r` dropped (CRLF input). Leading whitespace is kept and an empty line yields `""`. A final line without `\n` succeeds; at EOF with no bytes left it fails with `Eof`. After a token read, the rest of the current line, often empty, is the next line.
- `readInt<B>(T &)`: every GNU integral type except `bool` (including `char`, wide and UTF character types and 128-bit integers) over its full range, in base `B` (a template argument in `[2, 36]`, statically asserted; letters in either case). The whole token must be `[+|-]digits`; leading zeros are allowed, signed `-0` is zero, and unsigned negative forms (including `-0`) are `Invalid`.
- `parseInt<B>(string_view s, T &)`: the value of `s` under `readInt`'s rules. Precondition: `s` is a view this reader's `readToken` returned and that is still valid (the kernels load the 32 bytes before its end from the buffer holding it, or from a zero-padded copy near the buffer's start). It lets a caller test a token's length before choosing a type, as the Library Checker drivers do.
- `readDouble(T &)` for `T` = `float` or `double`: one token through `std::from_chars` (general format, correctly rounded to `T`, locale independent). An optional leading `+` (not `+-`), decimal and exponent forms such as `.5`, `5.`, `1E5`, `-.5e3`, and `inf`, `infinity`, `nan` in any case. Hexadecimal (`0x1p3`), a trailing `e` without digits, `,` separators and trailing bytes are `Invalid`; magnitudes out of range are `Overflow`, both above the maximum and below half the smallest subnormal (`1e-400` for `double`), as libstdc++'s `result_out_of_range` reports them. `long double` is not owned.
- `readText<B>(T &)` for a type with `bool read(string_view, uint base)` (`InfInt`, `InfIntMini`, `Rational`): the token through `x.read(s, B)`, `Invalid` when it returns false (the type's contract says what `x` holds then; all three leave it unchanged). A type that takes `lng` exactly (`T{v}` without narrowing) gets decimal tokens of at most 18 digits and hex tokens of at most 15 digits by assignment instead, and one that takes `lll` exactly also 19–38 decimal and 16–31 hex digits; such a type's `read` must agree with assignment on those tokens.
- `read<B>(x)` and `read<B>(xs...)`: by type, `char` to `readChar`, `string` and `string_view` to `readToken`, `float` and `double` to `readDouble`, other integral types (including `int8_t`/`uint8_t`, as numbers) to `readInt<B>`, text-number types to `readText<B>`, a range element by element into its existing elements (size it first; nested ranges recurse), and a pair, tuple or other tuple-like type element by element. It stops at the first failure: later destinations and elements are unchanged, earlier ones assigned. `bool` destinations do not compile.
- Failure contract for all reads: the destination is unchanged, a bad token is consumed whole, and later reads continue after it. A complete token or line ending at EOF succeeds; a malformed one at EOF reports its failure and the next read reports `Eof`. Bytes already returned by a partial `fread` stay readable, and the error is reported when they run out; a token or line that the error cuts (no delimiter between it and the error) reports `Error` for every `N` (for `N = 0` the load holds back the trailing nonspace bytes before the error, past the 32-byte token path, until a read reaches them). Recovering from a file error requires a new reader.

### FastOutput

- `N > 0` bytes of buffer (statically asserted; default 65,536). Ownership mirrors `FastInput` (default `stdout`). `put`, `write`, `writeInt`, `writeDouble`, `writeText`, `writeValue` and `print` return whether the bytes were buffered or transferred without a detected error. A view passed to `write` must not overlap the buffer; a view of `N` bytes or more is drained past the buffer by one `fwrite`.
- `write(string_view s, char end = '\0')`, `writeInt<B>(T x, char end = '\0')`, `writeDouble(double x, int p, char end = '\0')`: a nonzero `end` byte follows the value; use `put('\0')` for a real NUL. `writeInt` writes base `B` in `[2, 36]` (statically asserted) with uppercase letters and `-` for negatives; it needs 160 bytes of room, which a buffer below 160 bytes takes through a stack copy.
- `writeDouble`: `std::to_chars(..., chars_format::fixed, p)` with `0 <= p <= 200` (asserted): the exact decimal expansion correctly rounded to `p` digits (ties to even on the exact value), identical to glibc `printf("%.*f")`. Negative zero and small negatives that round to zero print `-0.000`; infinities `inf`/`-inf`, NaNs `nan`/`-nan`. Every result fits a 512-byte stack buffer (309 integer digits, sign, point and 200 decimals). `float` and integer arguments convert to `double`; `long double` is a compile error rather than a silent narrowing.
- `writeText<B>(x)` for a type with `charsBound(base)` and `toChars(first, last, base)` (`InfInt`): `toChars` straight into the free buffer; when it refuses (it writes nothing then), the text goes after a drain, or through a temporary when `charsBound` exceeds `N` (2 MiB-aligned and advised as huge pages under Linux from 512 KiB). The hook contract: on success `toChars` writes `[first, ptr)` and may overwrite bytes in `[ptr, last)`; on failure it writes nothing. Cost: when the room left in the block lies between `toChars`' early lower bound and the exact length (in base 10 one digit below 152,234 bits and at most two within the default block, one more per about 217K bits beyond; about 1% of the digits in base 3), InfInt's `toCharsRest` converts and then refuses, and `writeText` converts again after its drain, so a long value at a block boundary can cost two conversions.
- `writeValue<B>(x)`: `char` to `put`, `bool` as `0`/`1`, anything convertible to `string_view` to `write`, floating values to `writeDouble(x, precision)`, other integral types to `writeInt<B>`, text-number types to `writeText<B>`, ranges element by element separated by single spaces (nested ranges flatten), and tuple-like values the same way.
- `print<B>(xs...)`: `writeValue<B>` each argument, separated by single spaces, then `\n`; `print()` writes only `\n`. An empty range or tuple contributes nothing between its separators. Integers alone (not `char`) take one room check for the whole line.
- `precision` (public field, default 15): the decimals `writeValue`/`print` use for floating values.
- `drain()` moves the buffer into the C stream (which may still buffer it). `flush()` drains and calls `fflush`; call it to observe deferred errors and before every interactive read. The destructor flushes pending output, including bytes drained or written past the buffer earlier, best effort, and cannot report failure.
- Errors are sticky: after a short or failed `fwrite` or a failed `fflush`, all later writes and flushes fail without retry; bytes already transferred cannot be rolled back. Recovering requires a new writer.

```cpp
FastInput<> in; FastOutput<> out;
int n; in.read(n); vector<pair<int, lng>> a(n); in.read(a);
out.print(n, a); out.writeDouble(3.14159, 3, '\n');
iint x; in.read<16>(x); out.print<16>(x * x);
bool ok = out.flush();
```

### fastio_detail

Not public API. Input: `decWord`, `dec8` (SWAR digit test and value of eight bytes), `dec19` (1–19 decimal digits ending at a 32-byte window, AVX2 blend with the `TAIL` mask and two multiply-add steps, or three SWAR groups), `hexWord`, `hex8`, `hex16` (1–16 hex digits, AVX2 nibble table or SWAR), `hex32` (1–32 hex digits into two words); output: `decLen` (digit count by `bit_width * 1233 >> 12` and one power), `dec8Chars` (eight digits by reciprocal products in lanes), `dec16Chars` (AVX2, sixteen digits), `writeDec` (64-bit: two digits by table, eight by `dec8Chars`, twenty by a shifted store of the top group and the low sixteen; 128-bit: one Möller–Granlund 2-by-1 step at 10^19 and `dec19Chars`), `hex16Chars`, `writeHex` (64- and 128-bit by shifted 16-digit stores), `writeBase` (other bases, digit by digit, out of line); concepts `Int` (integer tokens, 128-bit by name), `Exact`, `TextIn`, `TextOut`; `HUGE_PAGE` and `AlignedFree` for the long-text temporary. The kernels write up to 24 (64-bit) or 40 (128-bit) bytes past the start of their text, inside `writeInt`'s 160-byte room. They repeat InfInt's short-token kernels on purpose: the header includes no Core type and InfInt includes no I/O header, so each copies the few lines it needs and the hooks stay generic. A change to one is measured and mirrored in the other.

### Correctness Argument

- Token scan: the AVX2 class test looks each byte up by its low nibble in a 16-entry table holding `' '` at 0 and `\t`–`\r` at 9–13 and compares the entry with the byte; a byte matches exactly when it is one of the six (`pshufb` returns 0 for bytes from `0x80`, and 0 never equals its own entry `' '`). `readToken`'s fast path needs 32 readable bytes from `p` (`e - p >= 32`): the token starts after the trailing ones of the whitespace mask, and ends at the first set bit of the mask with those ones cleared, or past the load through `tokenEnd`. For `N > 0` a token reaching the end of the block takes the out-of-line path, which copies it across refills. The scalar scan flags bytes below `'!'` eight at a time by `(x - 0x21…) & ~x & 0x80…`, whose lowest flag is exact (borrows only reach higher bytes), and finishes byte by byte, so control bytes that are data resume the scan. A software prefetch 1 KiB ahead uses an integer address, which never faults past the buffer.
- Integer windows: the kernels read the 32 bytes ending at the token's end; `parseInt` takes them in place only when the buffer holding the token has 32 bytes before that end (64 for two decimal windows), else from `pad`, the token right-aligned in `'0'` bytes. Digits are validated in the same pass (a nondigit fails the kernel, and the out-of-line path then reports `Invalid` or the digit-by-digit result), magnitudes are compared with the type's limit plus one for negatives, and the sign is applied as `(u ^ m) - m`, defined for the minimum. Tokens of more digits than a window go digit by digit against `limit / B` and `limit % B`, and after an overflow only validity is checked, eight bytes at a time in bases 10 and 16, so `Invalid` outranks `Overflow`.
- Output: `writeDec` stores whole groups and returns the length from the digit count, so bytes past the end are scratch inside the room it checked; `writeDec(ulll)` takes the quotient by 10^19 from the reciprocal `⌊(2^128 - 1) / 10^19⌋ - 2^64` with one masked and one rare correction, exact for every `hi < 10^19`. The base-`B` paths compute digits from the unsigned magnitude `(v ^ m) - m`.
- Exhaustive and differential checks of each claim: [Feature-to-Test Map](#feature-to-test-map).

### Optimization Scope

Core full profile: AVX2 kernels behind `#ifdef __AVX2__` with SWAR or scalar fallbacks giving identical results (tested in both builds), no BMI2 or FMA requirement, the Linux mapping behind `#ifdef __linux__` with an identical `fread` path ([03-cpp.md](../../00-Guidelines/03-cpp.md), Toolchain and Judges). The base is a template argument and the common paths are inlined with their rare branches out of line (`tokenRest`, `intRest`, `textRest`, `padded`, `writeBase`), each choice measured in [Benchmarks](#benchmarks).

### Legacy Mapping

| Old name or form | Replacement |
|---|---|
| `06-Miscellaneous/03-fastio.hpp` (`FastInput<N>`, `FastOutput<N>`, `FastIoStatus`) | the same names in `01-Core/23-fastio.hpp`; no forwarding header |
| runtime `base` member (stage-4 development form) | the template argument `<B>` of `readInt`, `parseInt`, `readText`, `read`, `writeInt`, `writeText`, `writeValue`, `print` |
| planned `MmapInput` (06 row 17) | `FastInput<0>` |
| planned `SyscallOutput` (06 row 17) | `FastOutput` (one `fwrite` per block or long view) |
| `00-bigio.hpp` (stage-4 driver header, retired): `readAll`, `next`, `text`, `parseDec`, `parseHex`, `skipSpace` | `FastInput<0>`, `read(string_view &)`, the view itself, `parseInt`, `parseInt<16>`, `skipSpace` |
| `00-bigio.hpp`: `hugeMap`, `writeHex`, `writeAll`, `to_chars` into the map | `FastOutput` with `print`, `print<16>`, `writeInt` |

The archived modint's `rd` and `wt` are not adopted: reading an integer and constructing the residue wraps `readInt` and the ModInt constructor ([03-cpp.md](../../00-Guidelines/03-cpp.md), One API per Operation; [07-modint.md](07-modint.md)).

## Feature-to-Test Map

[`23-fastio_tester.py`](<../../96-Local Testing/01-Core/23-fastio_tester.py>) builds optimized scalar, checked scalar and optimized AVX2 configurations of [`23-fastio_tester.cpp`](<../../96-Local Testing/01-Core/23-fastio_tester.cpp>) from eleven translation units; full and stress add ASan/UBSan scalar and AVX2.

- Digests: each phase prints a digest that must agree across configurations, so the AVX2 kernels and the scalar fallbacks give identical results.
- Modes: quick limits the type matrices to bases 2, 7, 10, 16, 36 and buffers 0, 7, 64, 160 (33 sections, 34,918 Python-oracle protocol cases per configuration, 6 precondition and 11 compile-rejection probes); full runs 63 sections and 345,649 protocol cases per configuration, stress 1,722,720 (2026-11-02).
- Smoke build: the one-unit build (no `FASTIO_PART`), which `02-integration.py --sanitizers` compiles like every Core tester, runs a smoke subset (whitespace class, kernels, token grid and streams, print forms, bytes, lines, variadic reads, faults, lifetime, write forms) to fit that pass's 1664 MB and 180 s per compile (measured: 1010 MB, 30 s at `-O1 -g` with ASan/UBSan); the whole suite runs under ASan/UBSan in the tester's own full and stress modes (user decision 2026-11-01).

| Operation | Coverage | Oracle |
|---|---|---|
| `FastIoStatus` precedence | `Error` over `Invalid` and `Overflow` through `fopencookie` faults at `N` = 0, 1, 7, 65536, including tokens and lines the error cuts; `Invalid` over `Overflow` (overflowing digits then a bad byte, 1000-digit tokens) | model of the contract; digit-loop parse |
| `FastInput<0>` | the mapping of a regular file from offset 0 and from nonzero offsets (`fseek`, consumed bytes), view addresses, unmapping; the `fread` path over a pipe and `fmemopen`; empty input, end of file; the protocols over a file and a pipe | byte model; the mapped flag |
| `N` = 1 and `N` > 1 | an interactive pipe in two batches; buffers 1, 2, 3, 5, 7, 31, 32, 33, 64, 65536 | byte model |
| `space`, `peek`, `get`, `skipSpace`, `readChar` | all 256 bytes; random operation mixes over streams up to 2 MB | the six-byte class; a model cursor |
| `readToken` (`string`, `string_view`) | whitespace 0–70 by token length 0–200; views into the buffer, the token copy or the mapping, checked until the reader ends | model substring and address |
| `readLine` | CRLF, NUL, 0xFF, lines over 65,536 bytes, a line after tokens | C++ splitter; Python `bytes.split` |
| `readInt`, `parseInt` | 17 types by bases 2–36; lengths 1–40, 63–65, 300, 1000; signs, `-0`, leading zeros, limits ±1, every nonspace byte, `Invalid` over `Overflow`; 16-bit types exhaustive; tokens near the buffer start; a failed parse of a view (`Overflow`, or `Invalid` for a sign of an unsigned type) and then a successful one of the same view reporting `Ok`, inline and out of line, `N` = 65536, 64, 1, 0, bases 10 and 16 | `from_chars` and a digit loop, each checked against the other; Python integers (the 128-bit decimal round trip) |
| Kernels (`dec19`, `hex16`, `hex32`, `decWord`, `hexWord`, `dec8`, `hex8`, `spaceMask`, `tokenEnd`) | every length, position and byte value | digit loop; equal scalar and AVX2 digests |
| `readDouble` (`float`, `double`) | rounding midpoints and neighbours, subnormals, overflow, special values, hex, `+-` and trailing bytes | `strtof`/`strtod`; Python `float()` for `double` (a Python `float32` conversion rounds twice, so `float` uses `strtof` only) |
| `readText<B>` | InfInt in bases 2–36, InfIntMini, `Rational` over `lng`, `lll` and InfInt; the assignment shortcut at lengths 1–40 in bases 10 and 16 and near the buffer start; a probe type | the type's `read`; Python integers for InfInt |
| `read<B>` | variadic, ranges, nested ranges, pair, tuple, empty tuple, partial assignment on failure | fixed expectations; digit-loop parse |
| `put`, `write` | the `end` byte; views of 0, 1, N − 1, N, N + 1 and 3N + 2 bytes; a real NUL | built string |
| `writeInt<B>` | every type, bases 2–36, uppercase, buffers 1, 64, 159–4096 at every fill level | `to_chars` and a digit loop; Python |
| `writeDouble` | every precision 0–200, `inf`, `nan`/`-nan`, `-0` and small negatives, `float` and integer arguments | glibc `printf`; Python `format` |
| `writeText<B>` | straight into the buffer, after a drain, through the temporary (524,286 to 3 MiB digits) | the source digits; `toString(16)` against a word dump; Python |
| `writeValue`, `print` | `bool` as 0/1, `vector<bool>`, ranges, tuples, `char` (on the integer path and the mixed one), `print()` | fixed and built strings |
| `precision`, `drain`, `flush`, `error`, destructor | precision kept; sticky errors without retry; `fflush` failure; the destructor's flush of pending and drained bytes; no I/O at construction | cookie byte counts; `pread` |
| Preconditions | null `FILE*` (input `N` > 0 and `N` = 0, output), precision −1, 201 and 201 through the field | `SIGABRT` with the assertion message |
| Compile rejections | `bool` and `long double` reads, `long double` writes, bases 1 and 37, `writeInt(bool)`, `FastOutput<0>`, `FastInput<-1>`, copy and move | the expected compiler diagnostic |

Every check and each of the four Python oracles of the former 06 tester has an equal or stronger counterpart here, with `N = 0` added.

## Commands and Results

Library-wide runs of 2026-11-10 (SUP25; Intel Core i9-11900H, GNU++20, seed 42, beside the other suites, build cache emptied before each cold run), all PASS. Times are compile + run in seconds; peaks in MB.

| Command | Optimized scalar | Checked scalar | Optimized AVX2 | Sanitized scalar | Sanitized AVX2 | Pre-flight quick peak | Peak |
|---|---|---|---|---|---|---|---|
| `python3 '96-Local Testing/01-run.py' --mode full` (GCC 16.2.1) | 960.0 + 26.8 | 681.5 + 27.0 | 1179.9 + 26.9 | 1473.5 + 58.0 | 873.8 + 57.2 | 1713 | 3618 |
| `CXX=g++-14 python3 '96-Local Testing/01-run.py' --mode full` (GCC 14.4.1) | 1491.6 + 19.0 | 1004.0 + 19.0 | 1087.4 + 18.3 | 558.5 + 40.4 | 529.2 + 39.8 | 1883 | 3620 |
| `python3 '96-Local Testing/01-run.py' --mode quick` | 1139.7 + 2.1 | 422.7 + 2.1 | 242.6 + 2.0 | — | — | — | 2969 |
| `python3 '96-Local Testing/01-run.py' --mode stress --rounds 1` | 473.5 + 36.7 | 305.0 + 37.1 | 495.7 + 36.2 | 570.0 + 83.4 | 586.8 + 88.5 | 1621 | 3609 |

Latest runs of the commands below, 2026-11-02 (C04 `/finish`): GCC 16.2.1 20260810 and GCC 14.4.1 20260915, CPython 3.14.8, Intel Core i9-11900H (governor powersave, EPP performance, turbo on, THP always); header `9202a3e985b6ad53`, tester `d5f7a8e5e8af050a`, InfInt `8eb193c5b3ab3e93`. The drivers and the judge reproduction ran on an idle host. The benchmark ran on 2026-11-01 on header `1b721b07bb1ffcb6`, which differs from the final one only by the `/finish` renames (`dec8`, `dec8Chars`, `dec16Chars`) and compiles to identical machine code ([09-infint.md](09-infint.md#commands-and-results)).

```bash
python3 '96-Local Testing/01-Core/23-fastio_tester.py' --mode quick --seed 241                 # PASS, 3 configurations, 33 sections with equal digests, 34,918 Python-oracle protocol cases each, 6 precondition and 11 compile-rejection probes, 222 s, MEMORY peak=2901MB cap=4096MB oom_kills=0
python3 '96-Local Testing/01-Core/23-fastio_tester.py' --mode full --seed 242                  # PASS, 5 configurations, 63 sections with equal digests, 345,649 protocol cases each, 1424 s, MEMORY peak=3566MB cap=4096MB oom_kills=0
CXX=g++-14 python3 '96-Local Testing/01-Core/23-fastio_tester.py' --mode full --seed 243       # PASS, 5 configurations, 63 sections with equal digests, 344,500 protocol cases each, 1373 s, MEMORY peak=3553MB cap=4096MB oom_kills=0
python3 '96-Local Testing/01-Core/23-fastio_tester.py' --mode stress --seed 244 --rounds 1     # PASS, 5 configurations, 63 sections with digests equal across them, 1,722,720 protocol cases each, 1588 s, MEMORY peak=3564MB cap=4096MB oom_kills=0
python3 '96-Local Testing/02-integration.py' --sanitizers                                       # PASS, 183 standalone/aggregate headers, scalar/AVX2 multi-TU, workspace, sanitizer self-tests (this tester's one-unit smoke build among them), about 125 s, MEMORY peak=3896MB cap=8192MB oom_kills=0
python3 '96-Local Testing/03-consistency.py'                                                    # no errors; --braces on the header and the tester: no violations
g++ -O2 -std=c++23 -DEVAL -DONLINE_JUDGE [-march=native] -Wall -Wextra -Werror [-fsanitize=address,undefined] <driver>.cpp   # the six drivers (final headers) built three ways (AVX2 and scalar with ASan/UBSan, scalar optimized; `-Werror`) on all 141 regenerated judge cases: 423 runs, output identical to the reference answers, no sanitizer report, 162 s, MEMORY peak=2917MB
python3 '96-Local Testing/00-Tools/07-judge.py' reproduce <problem> '97-Online Testing/src/01-Yosupo/02-Big Integers/<driver>.cpp' --label final-20261102 --runs 3   # the six problems, every case AC (max / sum ms): addition 158.7 / 1453.2, multiplication 260.5 / 2806.0, division 217.6 / 2009.3, hex addition 5.0 / 53.3, hex multiplication 14.9 / 200.9, hex division 20.2 / 213.8 (final headers, idle host after the suites; the judge leaders: 09-infint.md, Optimality Gap)
python3 '96-Local Testing/01-Core/23-fastio_benchmark.py'                                       # PASS (header 1b721b07bb1ffcb6), every output compared; table below, 7 s, MEMORY peak=325MB
```

Read-error probes (2026-11-01 on header `1b721b07bb1ffcb6`; scratch programs, not kept): `fopencookie` streams that fail after their bytes, with cut tails of 0, 1, 31, 32 and 100 bytes behind empty, short, 200-byte and line heads, read by token, byte, peek-then-token and line at `N` = 0, 7 and 65536. Every case reports `Error` and accepts no cut token, in AVX2 and scalar builds under ASan/UBSan with `-Wall -Wextra -Wshadow -Wconversion -Werror`.

## Benchmarks

### Library Checker Drivers against the Retired Private Header

Drivers on header `b7b315c8603e0c0b` against `B8`, the retired `00-bigio.hpp` drivers on the InfInt of the same session, on every judge case below 60 ms; `perf stat` cycles:u ratios, medians of interleaved runs pinned to one core (15 warm runs; 9 cold runs, each after a 96 MB thrash), 2026-11-01. The final header `9202a3e985b6ad53` differs by the review's `parseInt` status store, the `HUGE_PAGE` rename, comments and the `/finish` renames, which compile to identical machine code ([09-infint.md](09-infint.md#commands-and-results)); with InfInt's small-value path C15 ([09-infint.md](09-infint.md#small-value-paths)) it runs the same instructions on every case (medians 1.0000) and its cycles stay within the A/A spread (Design Measurements).

| Problem | Cases | Warm sum | Warm median | Cold sum | Cold median |
|---|---:|---:|---:|---:|---:|
| addition | 10 | 0.941 | 0.971 | 0.947 | 0.974 |
| multiplication | 6 | 0.957 | 0.982 | 0.959 | 0.982 |
| division | 13 | 0.918 | 0.996 | 0.905 | 0.998 |
| hex addition | 24 | 0.956 | 0.964 | 0.942 | 0.955 |
| hex multiplication | 22 | 0.988 | 0.986 | 0.988 | 0.988 |
| hex division | 27 | 0.996 | 0.986 | 0.998 | 0.985 |

The cases above 1.01 in either pass (the 2M-cycle `example_00` files, hex division `burnikel_ziegler_bound_02` at 1.277, `length_ratio_integer_00`, `max_00`, `max_01`, `a_max_b_random_01`/`02`, `burnikel_ziegler_bound_03`, hex multiplication `max_max_00`) read 0.965–1.013 in a 21-run recheck, each with fewer instructions than `B8` (0.981–0.999).

Output path: the hex division driver with `FastOutput` against the whole output written into one 2 MiB-aligned, huge-page-advised mapping with one `write` (the retired header's form), median cycles of 21 runs: `max_00` 4.776M against 4.762M, `large_00` 4.773M against 4.726M, within 1%. The variant also reads every token through InfInt, so its small and medium cases are not comparable. `FastOutput` stays.

### Design Measurements

Judge flags (`g++ -O2 -std=c++23 -DEVAL -DONLINE_JUDGE -march=native`), GCC 16.2 unless stated, Intel Core i9-11900H; `perf stat` cycles:u and instructions:u, medians of interleaved runs pinned to one core, 2026-11-01; probes and switch headers were scratch files, not kept. Replicated inputs: `cc200` is 200 copies of hex addition `carry_chain_01` (642 MB), `dh20` and `dd20` 20 copies of hex and decimal division `small_00`, `mul18` 100,000 products of two 18-digit numbers, `msmall` 100,000 mixed short products. Each figure compares the driver with the change against the driver without it; `B8` is the retired private-header driver on the same InfInt.

| Change | Measurement (cycles) | Decision |
|---|---|---|
| Base as a template argument instead of a runtime member | `dh20` 815 → 735M (B8 795), `dd20` 1085 → 1007M (B8 1469), `cc200` 930 → 912M (B8 915): the member cost 7–9% on short-token drivers in reloads, compare chains and spills across both paths | adopted |
| Inline long-token scan in `readToken` (the token's end found from the first 32-byte load or scanned on inline) | `cc200` tokenization stage 662.7 → 634.9M; whole driver at parity or better with GCC 16, GCC 14 and 64/32-byte function and loop alignment | adopted |
| Software prefetch 1 KiB ahead in the token scan | `cc200` 913 → 857M (B8 923), GCC 14 931 → 838M (B8 908), scalar 2094 → 1945M; cold cache (96 MB thrash before each run) hex addition `max_max_06` 5.645 → 5.419M (B8 5.655), `medium_01` 7.137 → 6.745M (B8 7.172), `max_01` −2.3%; LLC misses 3–6× fewer; distances 1024–4096 bytes equal within noise | adopted at 1024 |
| Masked Möller–Granlund correction in `writeDec(ulll)` (the branch form mispredicts about half the time) | `mul18` −4.7%, branch misses 115k → 18k; `msmall` −0.8% | adopted |
| Branch-light `writeDec(ulll)` without the `hi == 0` test | +6.5% up to 2.1× | rejected |
| Other token-scan forms (three vector variants, two refill variants), removing the status store | within ±1% | rejected |
| `parseInt` sets `Ok` on success (a stale `Overflow` or `Invalid` survived a later success of the inline path): the store at entry, against the store on success and one merged `Ok`/`Overflow` store | readInt instructions 0.989 (on success 1.022, merged 1.022), cycles 0.963–0.996 over `int` and `lng`, `N` = 65536 and 0 (on success 0.979–1.034); a bare `parseInt` loop at `N` = 65536 1.02–1.04 also aligned (on success 1.00–1.01); judge drivers instructions 1.000, cycles within the A/A spread (0.960–1.024) | adopted: the store at entry |
| `dec19`, `hex16`, `hex32` with one shared `return ok;` after the `#ifdef` (closing-brace rule) | `.text` identical to the earlier form on all six drivers in AVX2 and scalar builds; a `bool` accumulator in `dec19` and an early `return false` in `hex16` changed scalar code (the latter +0.55% instructions, +1–2% cycles on scalar hex division `small_00`, `medium_00`, `r_nearly_zero_00`) | shared `ok`, word accumulator in `dec19` |

### Pipeline Benchmark

[`23-fastio_benchmark.py`](<../../96-Local Testing/01-Core/23-fastio_benchmark.py>), with its `.cpp` driver and `.json` log, times complete pipelines on a warmed regular file (construct, parse all input, transform, format, flush) and compares every output byte outside the timed region with independent expectations (`to_chars` for integers, `snprintf("%.9f")` for doubles). One warmup and five repetitions, method order rotated; 2026-11-01, `-std=gnu++20 -O2 -DNDEBUG` (no `-march`, so the scalar paths), seed 20260927; "Fast whole" is `FastInput<0>`. Medians in milliseconds:

| Values / workload | Fast 4096 | Fast 65536 | Fast whole | fscanf/fprintf |
|---|---:|---:|---:|---:|
| 32 small integers | 0.0026 | 0.0025 | 0.0051 | 0.0047 |
| 32 full-width integers, mixed whitespace | 0.0026 | 0.0025 | 0.0054 | 0.0063 |
| 32 doubles (`%.17g` in, `%.9f` out) | 0.0039 | 0.0037 | 0.0071 | 0.0130 |
| 20,000 small integers | 0.627 | 0.576 | 0.621 | 1.823 |
| 20,000 full-width integers | 0.715 | 0.670 | 0.698 | 2.865 |
| 20,000 doubles | 1.849 | 1.800 | 1.791 | 8.440 |
| 500,000 small integers | 17.78 | 15.99 | 16.65 | 51.66 |
| 500,000 full-width integers | 21.69 | 18.75 | 18.70 | 79.58 |
| 500,000 doubles | 53.32 | 50.96 | 49.66 | 240.64 |

The whole-stream reader pays its `fstat` and mapping on tiny inputs (about 3 µs); it is within 8% of the 64 KiB buffer from 20,000 values and within 5% at 500,000, where it is faster on doubles and full-width integers. At 500,000 values integers run 3.2–4.2 times and doubles 4.7 times as fast as `fscanf`/`fprintf`.

### Optimality Gap

Speed sweep of 2026-12-18 (`/speed-sweep C04`, scout; the first for this header, commit 26df039, `9202a3e985b6ad53`):

- Local side: i9-11900H, GCC 16.2.1 with the judge's flags (`g++ -O2 -std=c++23 -DEVAL -DONLINE_JUDGE -march=native`), tests regenerated from `library-checker-problems` 6a94d97, the minimum of fifteen wall times per case on the two A + B problems and of five on `convolution_mod` (`J reproduce`), leaders rerun under bwrap (`--untrusted`). The instruction and cycle counts are `perf stat` in user mode on the same binaries.
- Judge side: GCC 15.2 on Zen 3; the lists are `J fastest` of 2026-12-18.
- Our A + B figures: the header has no judge source on an I/O-bound problem, so "ours" there is a scratch driver in the header's plain idiom (`FastInput<0> in; FastOutput<> out; in.read(a, b); out.print(a + b);`, `ulng` or `lll`), timed locally only; its judge figure is the local time × 1.3.
- Who measured what: the analysis (`@speedscout`) read the cached sources and ran nothing, so the splits of our time below are the main session's counts, and its instruction counts of the leaders are static readings.

| Problem | Ours | #1 judge | Fastest entry that converts to binary | max: ours local, leaders local / judge | sum: ours local, leaders local / judge | Cases with a local gap above 1.5 |
|---|---|---|---|---|---|---|
| `many_aplusb` | no submission; 35.5 local, about 46 on the judge (the slowest listed entry is 34) | 17 (422506, Rust; 419475) | 402646 (23, #6) | 35.5; 419475 13.2 / 17, 423665 12.1 / 18, 402646 20.4 / 23 | 216; 69 / 93, 74 / 107, 115 / 134 | every case but `example_00`: random 2.9–3.2, max_random 2.9, digit_random 2.9, `all_max_00` 4.3, `all_zero_00` 9.0 (14 against 2; against 402646: 1.7–2.0, and 3.5 on `all_zero_00`) |
| `many_aplusb_128bit` | no submission; 34.3 local, about 45 on the judge (about #18 of the list) | 19 (422505, Rust; 413835) | 400962 (29, #4) | 34.3; 413835 16.5 / 19, 400962 24.6 / 29 | 254; 120 / 148, 179 / 222 | random 1.8–2.1, max_random 1.9–2.0, digit_random 2.6–2.7, `all_max_abs_00` 2.1, `carry_up_00` 2.4; `all_zero_00` 1.4 is below |
| `convolution_mod` (the sample of the 48 polynomial and number-theory sources) | 70 (#417048): below the list (the slowest listed entry is 43) | 12 (409465) | — | 50.8 / 70; 409465 12.7 / 12 | 1016 / 1384; 269 / 276 | on the judge 28 of 42 cases: random, max_random and fft_killer 4.8–5.8, small_and_large 6.9–7.0, all_same 6.6–9.5; FastIO's part is below |
| `aplusb` | no submission | 0 (all thirty) | — | — | — | one sum per run: not informative |
| the six `big_integer` problems | [09-infint.md](09-infint.md#optimality-gap) | | | | | hex addition `small_00` (4.70 against 3.21 ms locally) is this header's token path |

FastIO's share of the other judge sources. A probe parses every token of a case's input and prints every token of its answer through this header (a scratch file, not kept in the repository; parse of the input, plus parse-and-print of the answer, less parse of the answer and one process start of 0.64 ms; output to `/dev/null`, minimum of five), against the driver's time on the same case. On `convolution_mod` `max_random_01` it takes 19.9 of 48.6 ms (41%; 43% of the sum over all cases, 57% on `fft_killer_07`), more than the #1's whole run. On the slowest case of the other 47 sources:

| Source | FastIO's share |
|---|---:|
| sparse `log`, `exp`, `inv`, `pow`, `sqrt` of formal power series | 29%, 23%, 20%, 15%, 10% |
| `polynomial_taylor_shift` | 15% |
| `convolution_mod_large` (658 of 4681 ms) | 14% |
| `convolution_mod_1000000007` | 13% |
| `convolution_mod_2_64` | 11% |
| fourteen further sources | 4–8% |
| the rest (both number-theory sources below 1%) | at most 3% |

The leaders of these 47 sources were not fetched or timed: their gaps are mostly the transform code's, and the sample stands for them (user decision 2026-12-18).

Where our time goes (measured, per line or value):

| Workload | Instructions | Cycles | Branch misses |
|---|---|---|---|
| parse of two tokens, 18 digits each (`max_random_00`) | 131 | 62 | — |
| parse of two tokens, one digit each (`all_zero_00`) | 131 | 54 | — |
| print of a 19-digit sum | 127 | 66 | — |
| print of `0` | 38 | 5 | — |
| print of sums of mixed length (`digit_random_00`) | 100 | 69 | 0.45 |
| parse of one residue below 998244353 (`convolution_mod`) | 75 | 29 | — |
| print of one such residue | 95 | 59 | 0.13 |

A token costs 27–31 cycles to find and convert whatever its length, and a value of two or more digits about 60 cycles to print at 1.6 instructions per cycle, with no store-forwarding block (31 events per million values); the reason for that low rate was not determined. `FastInput<65536>` is within 10% of `FastInput<0>` on both problems (147 against 134 instructions per parsed line before the process start is subtracted, and no more cycles), and 149 page faults per run rule out memory.

Leaders (`96-Local Testing/.judge-cache/sources/<id>.cpp`, `.rs` for Rust). No leader validates digits in its fast path, so each is exact on valid input only; their separator tests (`< '0'` or `<= ' '`) silently take other bytes as digits or separators.

| Leader (judge ms) | Kernel | Exact |
|---|---|---|
| 419475 `many_aplusb` 17 (sadtreap) | no conversion to binary: the two decimal strings are added bytewise in hand-written AVX2 assembly, two lines per iteration, the head digits by table; constant text for a pair of 19-digit tokens, an all-18-digit path, eight single-digit cases per 32 bytes; runtime AVX-512 paths, which ran here on digit_random, random and `all_zero_00` and cannot run on the judge's Zen 3; `mmap` with `MAP_POPULATE`, 256 KiB buffers | valid input with A, B ≤ 10^18 only |
| 422506 = 422505 (Miyashita, Rust) 17 and 19; 413835 `many_aplusb_128bit` 19 (learningstud, the original of that design) | decimal addition in AVX2 on digit bytes, lines last to first, a three-stage pipeline; the 128-bit form adds 40 digit lanes with a nines' complement for signs; `read` chunks of 128 KiB, vectored writes | valid input only; 413835 ignores T |
| 423665 `many_aplusb` 18, 423666 `convolution_mod` 18 (Ajayreddy_17) | separator positions indexed first, then decimal addition backwards; for residues two tokens per `ymm` and a canonical variable-width print of eight values per step; `mmap` with `MAP_POPULATE`. 423666 does not build here | valid input only |
| 409103 `many_aplusb` 18, 409465 `convolution_mod` 12 (Aiyiyi); 418534 `many_aplusb` 19; 424067 `convolution_mod` 14 (sounansya) and 423711 18 (adamant), which bundle Aiyiyi's reader and formatter | a 64-byte separator mask computed once, one bit cleared per token, so that consecutive reads do not wait on each other; decimal addition in inline assembly (57 instructions per line, author's claim); residues read eight nine-digit tokens per 80 bytes or four streams in lockstep, straight into the transform array, and printed sixteen per step with vector divisions; lazy `mmap`, 64 KiB or 250 KB blocks to `write` | valid input only; the residue output is right-aligned in nine columns, which only a token checker accepts |
| 402646 `many_aplusb` 23 (nandhagk) | the fastest that converts to binary: the cached separator mask, a pair kernel decoding two tokens in one `ymm`, a 10^4 digit table, answers in batches of eight; about 105–110 instructions per line (static count) | valid input only; `fstat` and `mmap` unchecked |
| 400962 `many_aplusb_128bit` 29 (Rohan_Kapri), 392686 31 (QgQ), 357182 33 (IceKylin); 406388 `convolution_mod` 23 | binary `u128` from staged 16-byte loads at the token start, a 10^4 output table with four reciprocal divisions, sums printed in blocks; 406388 a two-digit pair table, one token at a time | valid input only (`fastio_unsafe`) |
| 423603 `many_aplusb_128bit` 25, 423818 `convolution_mod` 18 (toomer, Rust) | binary with a cached separator mask; bulk decimal rows and AVX2 printing (minified, read in extracts) | not determined |

Causes, ranked by the time they explain:

1. Output conversion of values of two or more digits (`writeDec`, through `intText`): 59 cycles and 95 instructions per residue, 66 and 127 per 19-digit sum, against 5 and 38 for `0`. It is about half of the `many_aplusb` bulk cases and about two thirds of FastIO's 19.9 ms on `convolution_mod` (61.6M of 91.7M cycles). A nine-digit residue misses the eight-digit path and runs the whole 64-bit one (the remainder by 10^16, `decLen`, `dec8Chars` of a zero top group and `dec16Chars`; static reading). Candidates: a path for types of at most four bytes (two digits by table and `dec8Chars`), a four-digit kernel for the top group, a table formatter (402646, 409103); the low instruction rate is to be explained first. The leaders' author claims 2.7 ns for a table formatter against 5.9 for a SWAR one on `uint32` (Zen 3), and 2.4–2.5 ns per value in bulk.
2. Token scan (`readToken`): one 32-byte load and scan per token, whose result the next token's address waits on; 27–31 cycles per token at every length, where the leaders compute a 64-byte separator mask once and take one bit per token (409103 lines 612–635, 402646 lines 843–853, 423665 lines 157–172). It explains `all_zero_00` (14 against 4 ms for 402646), every short-token case, the reads of the polynomial sources and hex addition `small_00`. A cached mask keeps the exact six-byte class of `spaceMask` and every status; it needs two words of state that `get`, `readChar`, `readLine` and refills invalidate, and a SWAR twin. Design Measurements rejected "three vector variants" on `cc200`, a long-token workload where such a mask cannot help; that record does not name them.
3. Ranges read and written one element at a time (`read` and `writeValue` of a range): the leaders' bulk kernels are claimed at about 1 ns per token read and 2.5 ns per value written (author's figures, Zen 3) against our 29 and 59 cycles. Validation can stay: a bulk kernel accumulates the digit, length and overflow flags of a chunk and re-reads a flagged chunk token by token, as 409465 does for shape (lines 824–831). The polynomial drivers would read into a range instead of per token.
4. 128-bit tokens and sums: tokens of 20–38 digits leave the inline path for `intRest`, tokens of 31 bytes or more leave the first load, and `writeDec(ulll)` branches on the high word and the size classes; `digit_random_00` is our slowest 128-bit case (34 ms on 20.5 MB of input against 31 on the 38 MB `max_random_00`). Candidates: two windows converted inline for every length of a 128-bit target; the output as in cause 1 (estimates: 3–6 ms and 2–3 ms).
5. A pair kernel behind the variadic `read(a, b)` (402646 lines 622–656): about ten instructions per line (estimate); together with cause 2 it is the one-load line scan of the hex addition #1.
6. System calls, below 1 ms and unverified on the judge: `drain` writes through `fwrite`; `MAP_POPULATE` costs 0.8 ms per 40 MB against a lazy mapping (author's claim; 419475 and 423665 populate too).

Not adoptable: the decimal-domain addition (four of the five `many_aplusb` leaders and both 128-bit leaders; a driver kernel for one problem, built on unvalidated digits); unvalidated reads; the padded fixed-width output, which changes `print`'s bytes; strides and closed forms keyed to the generators. Outside this header: about two thirds of the local `convolution_mod` gap is the transform and the polynomial layers (`19-poly.hpp`; estimate resting on the author's claim that reading and writing are 65% of the 12 ms run).

Targets (local ms per case of the fastest entry that converts to binary, ours in parentheses; the decimal-domain #1s are the outer bound):

| Problem | Reference | Target per case (ours local) |
|---|---|---|
| `many_aplusb` | 402646 (binary, 23 on the judge); 419475 (#1 in C++) | 402646: random 7 / 9 (14 / 16); max_random 19 / 19 (35 / 35); digit_random 19 / 20 (33 / 33); `all_max_00` 18 (34); `all_zero_00` 4 (14). 419475: 5 / 6; 13 / 13; 11 / 11; 8; 2 |
| `many_aplusb_128bit` | 400962 (binary, 29); 413835 (#1 in C++) | 400962: random 17 / 20 (25 / 30); max_random 24 / 22 (31 / 32); digit_random 24 / 25 (34 / 30); `all_max_abs_00` 17 (28); `all_zero_00` 7 (9); `carry_up_00` 22 (34). 413835: 12 / 16; 16 / 16; 13 / 12; 14; 6; 14 |
| `convolution_mod` and the other polynomial sources | 409465's reader and formatter | parse and print of `max_random_01` (1,048,578 tokens in, 1,048,575 out) from 19.9 ms toward the leader's about 2.5 ms (author's claim: 7.8 ms of its run is the floor of start, mapping and `write`); causes 1 and 2 alone are estimated at 6–8 ms |

Candidate problems without a judge source of ours: `many_aplusb`, `many_aplusb_128bit` and `aplusb`.

Verify runs (`/speed-sweep C04 verify` appends one row per problem):

| Date | Commit | Problem | Local max ms | Judge max ms | Rank | Best leader ms |
|---|---|---|---|---|---|---|

### Optimization Candidates

The optimization check of 2026-12-23 and 2026-12-24 (C22, `/optimization-check`) wrote this table and changed no header. Its profile is the one `09-infint.md` (Optimization Candidates) describes: the 58 judge sources that include either header, reproduced on `g++-15` and profiled on their slowest cases. Input and output take the largest shares in `convolution_mod` (36.9% of 52.9 ms), the sparse power-series problems (23.9–29.4%), and `convolution_mod_large` (18.0% of 2.42 s). `montmort_number_mod` and `binomial_coefficient_prime_mod`, whose sources joined on 2026-12-24, spend 82.5% and 92.2% of their slowest cases (15.3 and 159.0 ms) in `main`, which holds their loops and the inlined read and print calls together, so their profiles do not separate the I/O. The benchmark driver passed on GCC 15 on 2026-12-24 (`CXX=g++-15 python3 '96-Local Testing/01-Core/23-fastio_benchmark.py'`): 500,000 small integers in 16.6–18.5 ms against 53.4 ms for `fscanf` and `fprintf`, wide whitespace in 18.3–21.7 ms against 83.4, and doubles with nine fraction digits in 48.3–50.8 ms against 229.5.

Every verdict below was measured on GCC 15 (`g++-15` 15.3.0, `-O2`; the scalar, ISA, and layout builds of `06-compare.py run`, three passes, the machine alone) on the i9-11900H unless its cell says otherwise. A ratio is the cycles of the header with the candidate over those of the header as it is (blob `83e1c2918e33`), below 1 faster; three values are scalar/ISA/layout, and a range covers the three builds. Each candidate was a compile-time switch in a scratch copy of the header, timed on a scratch rig: round 2 of the check (2026-12-23, 47 rows, one side holding five switches on separate paths) and round 3 (2026-12-24, 58 rows, one side for each of the two `writeBase` rows). Every rig row gave the same checksum with and without the candidates in the scalar and AVX2 builds. The tester passed in full mode on the scratch header with the five candidates of round 2 (seed 254, five configurations) and with all seven (seed 258, five configurations). With all seven together (round 3, side `fa3`) the geometric mean over the 58 rows is 0.614, 0.572, and 0.614, and every row more than 3% slower is named in its row below.

A kept candidate has the verdict `follow-up`: the check installs nothing, and the speed stage filed on C04 decides each by its own comparison, timing each candidate alone as it installs it (user decision 2026-12-24). The patches (`patch_fastio.py`, `patch3_fastio.py`), rigs, and logs (`fastio.json`, `fastio3.json`, `fastio_bench.out`, `results.md`) are in `.claude/finish/C22-proto/`. A row that rests on an earlier line of C04 quotes that line.

| Operation | Candidate | Verdict | Evidence |
|---|---|---|---|
| `readInt<B> and parseInt<B>`, `read<B>`, `dec19` | Short decimal tokens through one window ahead of the 19-digit kernel: at most 16 digits through one 16-byte window under AVX2, at most 8 through one word in the scalar build | follow-up | GCC 15 (round 2; scalar/ISA/layout): `lng` tokens of 1 to 6 digits 0.47/0.91–0.92/0.47 at 0.53 and 0.85 of the instructions; of 1 to 9 digits mixed 0.63/0.91/0.63 for `lng` and 0.65/0.94/0.64 for `int`; signed of 1 to 18 digits 0.87/1.01/0.87; of 9 to 16 digits 0.99–1.00 scalar and 0.91–0.92 ISA; of 18 and 19 digits and `uint` of 9 digits 0.98–1.02. `plan.py follow-up` line on C04: "Speed stage: the kept candidates of the 2026-12-23 optimization check …". |
| | Tokens of 20 digits into a 64-bit type: the top digit beside one 19-digit window with the overflow test, in place of the digit loop | follow-up | GCC 15 (round 2; scalar/ISA/layout): `ulng` of 20 digits 0.55/0.11/0.55 (139 and 362 cycles a token before), with a leading zero 0.52/0.10/0.52, the full range of `ulng` 0.77/0.24/0.76, at 0.60–0.76 of the instructions scalar and 0.31–0.43 ISA; 19 digits 1.01. The profile of `convolution_mod_2_64` has 13.8% of its slowest case in `intRest<10, unsigned long>`. A scratch checker of 20-digit tokens on both sides of `2^64` agrees with the current header. The same follow-up line. |
| | Tokens in the bases other than 10 and 16 | none found | The digit loop of `intRest` was read: one product and one sum a digit on one dependent chain with the overflow test beside it; no shorter form was named, and no judge source reads such a base. |
| `readDouble` | `double` tokens of at most 15 significant digits around an optional point by one division of the digits' integer, which a `double` holds exactly, by a power of ten up to `10^15` (Clinger's exact case: one correctly rounded operation on two exact operands), `from_chars` for every other token | follow-up | GCC 15 (round 2; scalar/ISA/layout): six fraction digits 0.72/0.77/0.71, two 0.72/0.87/0.70, an integer 0.80, twelve fraction digits 0.89/0.95/0.89, nine 0.86/1.13/0.85. Losing rows, tokens the short path scans and then hands to `from_chars`: 17 significant digits 1.36/1.54/1.35 and the exponent form 1.16/1.19/1.17 (1.31–1.71 of the instructions); `float` 1.00. Over the eight rows the mean is 0.92 scalar and 1.01 ISA, so the stage installs it only with a test that sends tokens of more than 15 significant digits and the exponent form to `from_chars` before the short path scans them, and rejects it otherwise (user decision 2026-12-24). 300,000 tokens convert to the bits `from_chars` gives. The same follow-up line. |
| `writeDouble`, `precision` | Magnitudes below `2^63` at a precision of at most 19 digits by exact 128-bit fixed point (the integer part, then the fraction bits times the power of ten, rounded to nearest and to even on the exact remainder), `to_chars` for the rest | follow-up | GCC 15 (round 2; scalar/ISA/layout): values in `[0, 1)` at precision 0, 2, 6, 9, 15, and 19 0.43/0.41/0.43, 0.65/0.58/0.66, 0.67/0.59/0.67, 0.56/0.51/0.55, 0.60/0.56/0.61, and 0.48/0.44/0.48; values up to `10^6` 0.35/0.33/0.35, 0.52/0.45/0.51, 0.53/0.47/0.53, 0.56/0.51/0.56, 0.57/0.52/0.57, and 0.50/0.45/0.48; whole values, values near `10^15`, and tiny values at precision 6 or 15 0.46–0.71. Losing rows, which fall through to `to_chars` after the added test: precision 20 1.03–1.05 and huge values 1.08. 6,300,000 outputs at precisions 0 to 20 equal those of `to_chars`. The same follow-up line. |
| `readLine` | A line that ends inside the buffer assigned straight into the caller's string, whose capacity is reused | follow-up | GCC 15 (round 2): lines of 0 to 15 bytes 0.62–0.65, of 40 bytes 0.21–0.22, of 20 to 200 bytes 0.25–0.26, of 40 bytes ending in CR LF 0.19–0.21, at 0.17–0.51 of the instructions. The share that comes from the reused allocation is judge-unverified until the maintainer submits it. The same follow-up line. |
| `writeBase` | Base 2: the eight digits of a byte spread by one product with `0x8040201008040201`, a mask, and a shift, in place of a digit a step | follow-up | GCC 15 (round 3, side `b2`; scalar/ISA/layout): `ulng` 0.28/0.22/0.28, 20-bit `uint` 0.74/0.48/0.74, mixed lengths 0.59/0.44/0.59, signed `lng` 0.48/0.37/0.48, 128-bit 0.60/0.58/0.56, at 0.38–0.84 of the instructions scalar and 0.25–0.50 ISA; the rows of the other bases 0.98–1.00. The same follow-up line. |
| | The other bases: two digits a division step from a compile-time table of digit pairs | follow-up | GCC 15 (round 3, side `bp`): base 8 `ulng` 0.35–0.36, base 3 0.35, base 36 0.24–0.25, base 7 of 128-bit values 0.50–0.52, at 0.54–0.78 of the instructions (base 2 by this form 0.55–0.80, behind the row above). Losing row: base 36 of `int` values of mixed length 1.14 in the three builds at 0.85 of the instructions (45 cycles a value before), a cause the check did not find. The same follow-up line. |
| `writeInt<B>`, `writeDec`, `writeValue<B>`, `print<B>`, `AVX2 and SWAR token scan with prefetch`, `drain`, `flush` | The open causes of the speed sweep of 2026-12-18: decimal output of values of two or more digits, a cached separator mask in the token scan, bulk range kernels for `read` and `writeValue`, inline two-window 128-bit tokens and `writeDec` of 128-bit values, a pair kernel behind `read(a, b)`, `drain`, and `MAP_POPULATE` | follow-up | Left to their own line, with no comparison run here; the profiles of this check agree with it (the output of residues takes up to 29.4% of a polynomial problem's slowest case and 17.0% of `convolution_mod`'s, the token scan 7.1% of hex multiplication's). `plan.py follow-up` line on C04: "Speed sweep 2026-12-18 (user decision 2026-12-18; 01-Core/Docs/23-fastio.md, Optimality Gap): FastIO trails the fastest binary-converting entries 1.4–1.7x on many_aplusb and many_aplusb_128bit and costs 19.9 of 48.6 ms on convolution_mod. Cause 1: output of values of two or more digits … Cause 2: a cached separator mask in the token scan. Cause 3: bulk range kernels for read and writeValue that keep validation. Causes 4–6: inline two-window 128-bit tokens and writeDec(ulll), a pair kernel behind read(a, b), drain and MAP_POPULATE. …". |
| `readToken`, `readChar`, `skipSpace`, `space`, `peek`, `get`, `status`, `FastIoStatus` | — | none found | Their source was read against the classes of the walk (`05-testing.md`, Benchmarks): `readToken` returns a view into the buffer and finds the token's end by the AVX2 or SWAR scan, whose open cause is in the speed-sweep line above (largest share in a judge profile: `tokenEnd` at 7.1% of the slowest hex multiplication case); `skipSpace` is a byte loop on a local cursor, which the usual single separator leaves after one test; `readChar`, `peek`, and `get` read one byte behind the refill test, `space` is two comparisons and the status is a field. No candidate was named. |
| `put`, `write`, `error`, `readText<B>`, `writeText<B>` | — | none found | Read against the classes of the walk: `put` stores one byte and `write` copies a view into the buffer behind the drain test, a block of at least the buffer's size going to the stream directly; the text hooks hand the token's view to the type's `read` and the buffer to its `toChars` without a copy when the bound fits. Their one open cost, the 4 MiB temporary of the out-of-line rest, is in the speed-sweep line above. No candidate of their own was named. |
| `hex16`, `hex32`, `writeHex` | — | none found | Read against the classes of the walk: a hexadecimal token of up to 16 digits is validated and packed in one 16-byte window (`pshufb` and `pmaddubsw` under AVX2, SWAR folds in the scalar build), and `writeHex` stores 16 digits from one word shifted to its first digit, with no branch a digit in either. No judge source reads or writes hexadecimal through them (the hex big-integer problems go through `InfInt`'s `parsePow2` and `writePow2`), and no shorter form was named. |

## Sources

- Completeness sweep 2026-11-01 (`@researcher`, row 23): [00-sources.md](00-sources.md#fetched-2026-11-01-c04-stage-4-fast-io); left-out forms with reasons in [00-notes.md](00-notes.md#fast-io). Earlier sweeps (2026-09-27, 2026-10-07) of the 06 header: [06 sources](../../06-Miscellaneous/Docs/00-sources.md), rows `03` and `17`.
- [OI Wiki, 输入输出优化](https://oi-wiki.org/contest/io/): buffered `fread`/`fwrite`, signed-minimum handling, interactive flushing (read 2026-09-27).
- cppreference [fread](https://en.cppreference.com/w/c/io/fread.html), [fwrite](https://en.cppreference.com/w/c/io/fwrite.html), [fflush](https://en.cppreference.com/w/c/io/fflush.html): short transfers, EOF against `ferror`, delayed failure (2026-09-27); [from_chars](https://en.cppreference.com/w/cpp/utility/from_chars) and [to_chars](https://en.cppreference.com/w/cpp/utility/to_chars): correct rounding and `printf` equivalence of the floating forms.
- Linux man pages [mmap(2)](https://man7.org/linux/man-pages/man2/mmap.2.html) (`MAP_PRIVATE`, `MAP_POPULATE`, which prefaults without failing the call; `munmap` needs a page-aligned address; a zero length is `EINVAL`, `MAP_FAILED` on error), [madvise(2)](https://man7.org/linux/man-pages/man2/madvise.2.html) (`MADV_HUGEPAGE` on a page-aligned range, advice that leaves semantics unchanged), [fstat(2)](https://man7.org/linux/man-pages/man2/fstat.2.html) (-1 on error) and [fileno(3)](https://man7.org/linux/man-pages/man3/fileno.3.html) (POSIX; -1 with `EBADF` for a stream without a descriptor, which takes the `fread` path): the whole-stream mapping and the long-text temporary (read 2026-11-01).
- Möller and Granlund, "Improved division by invariant integers" (IEEE Trans. Computers, 2011), as summarised in the GMP manual's Division Algorithms page (fetch record in [00-sources.md](00-sources.md#fetched-2026-10-17)): the 2-by-1 step of `writeDec(ulll)`, shared with InfInt ([09-infint.md](09-infint.md)).

## Limits and Handoffs

- `readText` takes every type with `read(string_view, base)` (InfInt, InfIntMini, Rational), `writeText` only types with `charsBound` and `toChars` (InfInt): `print` and `writeValue` of an InfIntMini or a Rational do not compile, so such values print through `toString`. `print` and `writeValue` should print a type without `toChars` through its `<<` or `toString`: follow-up on C04.

## Aliases

Search aliases (SUP24, grab --find): 读入、输出优化, 快读, 快写, 读入优化, 快速读入, 快速输出, 读入挂, 输入挂.

## History

- 2026-09-27: MI01/MI02 first verification as `06-Miscellaneous/03-fastio.hpp`, full and stress suites and benchmark passed.
- 2026-10-07: MI01/MI02 re-audit, `readLine`, `readDouble`, `writeDouble`, `read`, `print`, `writeValue`, `end` and `precision` added (1 finding fixed); full, stress, benchmark and integration passed; `@reviewer` (2026-10-08) found no defects.
- 2026-10-12: MI01/MI02 prune run (header unchanged), full suite passed on g++ and g++-14.
- 2026-11-01: C04 stage 4: moved to `01-Core/19-fastio.hpp` as a Core full header (now `23-fastio.hpp`), absorbing MI04/MI05/MI06's planned row as `FastInput<0>` and `FastOutput`; AVX2 and SWAR kernels, base as template argument, text hooks, `00-bigio.hpp` retired (drivers at or below it on every judge problem in cycles); review findings fixed or kept by the user's decision; suites, sanitized integration and benchmark passed.
- 2026-11-02: C04 `/finish`: kernel renames `dec8`, `dec8Chars`, `dec16Chars` (identical machine code), Limits and Sources records added; quick, full and stress on GCC 16 and full on GCC 14, sanitized integration, the six drivers and the judge reproduction passed.
- 2026-11-07: SUP24 added Chinese search aliases; no code or test change.
- 2026-11-10: SUP25 test speed: builds moved to the shared ccache `Builder`; inputs and checks unchanged; the runs above passed.
- 2026-12-18: speed sweep (scout), the first for this header: no judge source on an I/O-bound problem; a plain driver runs `many_aplusb` in 35.5 ms and `many_aplusb_128bit` in 34.3 ms locally against 12.1–13.2 and 16.5 for the fastest C++ entries, and parse and print take 19.9 of the 48.6 ms of `convolution_mod`'s slowest case; causes and targets in Optimality Gap.
- 2026-12-24: optimization check (C22, 2026-12-23 to 2026-12-24; no header change): the judge sources profiled with those of `09-infint.hpp`, the benchmark pass rerun on `g++-15`, and seven candidates measured on GCC 15 in two A/B rounds, all kept for the speed stage (follow-up on C04; geometric mean 0.61 scalar and 0.57 under AVX2 over 58 rig rows) with their losing rows recorded; the open causes of the 2026-12-18 sweep stay with their line; the tester's full mode passed on the scratch header (Optimization Candidates).

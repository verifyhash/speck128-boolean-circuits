# SPECK-128 Boolean Circuits: SPECK-128/128 Encryption (25,862 Gates, 3,969 ANDs, AD=161, GD=308), Decryption (25,862 Gates, AD=334), SPECK-128/192, SPECK-128/256 & Single Round

Twenty verified straight-line Boolean circuits strictly over the 2-input gate basis `{AND, XOR, XNOR}` (**zero `NOT` gates, zero constant-`1` wire, zero dead gates**) implementing the **SPECK-128** lightweight ARX block cipher family (Ray Beaulieu, Douglas Shors, Jason Smith, Stefan Treatman-Clark, Bryan Weeks, & Louis Wingers, IACR ePrint 2013/404):

- **SPECK-128/128 Encryption (`256 -> 128`, 32 rounds, full key schedule):** From **`25,862` gates (`3,969` ANDs, `GD = 3,004`)** through Brent-Kung (`35,761`g, `AD = 259`) and compact arrival-time DP (**`45,052`g, `21,131`A, `AD = 161`**) down to **`AD = 161` (`GD = 320`, `5.03 AD/round`)** and **`GD = 308` (`9.625 GD/round`, `9.75x` shallower than `min_gate`)**.
- **SPECK-128/128 Decryption (`256 -> 128`, 32 rounds, full key schedule):** Matches Encryption down to the exact gate and AND count (**`25,862` gates, `3,969` ANDs, `0` NOT**) via the zero-NOT modular subtraction identity $a \boxminus b = \overline{\overline{a} \boxplus b}$, scaling down to **`AD = 334` (`GD = 648`)** and **`GD = 630` (`13.58x` shallower than `dec_min_gate`)**.
- **SPECK-128/192 Encryption (`320 -> 128`, 33 rounds, full key schedule):** From **`26,682` gates (`4,095` ANDs)** down to compact **`46,385`g (`21,682`A, `AD = 166`)** and **`GD = 329` (`AD = 166`)**.
- **SPECK-128/256 Encryption (`384 -> 128`, 34 rounds, full key schedule):** From **`27,502` gates (`4,221` ANDs)** down to compact **`47,790`g (`22,332`A, `AD = 170`)** and **`GD = 339` (`AD = 170`, exact `5.000 AD/round`)**.
- **SPECK-128 Single Round (`192 -> 128`, 1 round):** Pure **`{AND, XOR}`** (`0` XNOR, `0` NOT) from **`442` gates (`63` ANDs)** through Offset-1 Shifted-Sklansky (**`892`g, `AD = 6`, `GD = 13`**) down to **`GD = 12` (`1,375`g, `AD = 7`)**.

## Complete Circuit Table (`0` NOT, `0` dead gates)

All metrics below are generated programmatically from `circuits/index.json`:

| Circuit | I/O Bits | Total Gates | AND | XOR | XNOR | NOT | Gate Depth | AND-Depth | Notes |
| --- | :---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | --- |
| *Unoptimized 63-addition ripple decomposition (SPECK-128/128)* | `256 -> 128` | — | **3,969** | — | — | — | — | — | Exact `63 × 63` ANDs for 32 encryption + 31 key-schedule 64-bit additions |
| *Uniform-arrival 64-bit prefix bound (SPECK-128/128 Encryption)* | `256 -> 128` | — | — | — | — | — | — | **192** | `32 × ceil(log2(64)) = 32 × 6` AD for uniform-arrival 64-bit prefix adders |
| **`speck128_128_enc_min_gate`** | `256 -> 128` | **25,862** | **3,969** | 21,605 | 288 | **0** | **3,004** | **986** | Exact `63 × 63 = 3,969` ANDs (`0` extra gates for all 31 round constants; arrival-sorted ripple + carry-last `p ^ rk`) |
| **`speck128_128_enc_balanced_bk`** | `256 -> 128` | **35,761** | **14,427** | 21,117 | 217 | **0** | **459** | **259** | Brent-Kung parallel-prefix adders (`6.54x` lower GD, `3.81x` lower AD vs `min_gate`) |
| **`speck128_128_enc_shifted_sklansky`** | `256 -> 128` | **50,314** | **24,129** | 25,968 | 217 | **0** | **389** | **192** | Offset-1 Shifted-Sklansky uniform-arrival reference (`32 × 6.00 = 192` AD) |
| **`speck128_128_enc_min_ad_compact`** | `256 -> 128` | **45,052** | **21,131** | 23,704 | 217 | **0** | **417** | **161** | Compact `AD = 161` (`5.03 AD/round`, `-5,262` gates, `-2,998` ANDs & `-31` AD vs `shifted_sklansky`) |
| **`speck128_128_enc_min_ad`** | `256 -> 128` | **67,926** | **34,775** | 32,934 | 217 | **0** | **320** | **161** | Lowest `(AD, GD)` at `AD = 161` (`10.00 GD/round`, `9.39x` lower GD & `6.12x` lower AD vs `min_gate`) |
| **`speck128_128_enc_min_gd`** | `256 -> 128` | **67,827** | **34,874** | 32,736 | 217 | **0** | **308** | **164** | Lowest Gate Depth (`GD = 308`, `9.625 GD/round`, `9.75x` lower GD vs `min_gate`) via Fibonacci-asymmetric DP |
| **`speck128_128_dec_min_gate`** | `256 -> 128` | **25,862** | **3,969** | 17,540 | 4,353 | **0** | **8,553** | **2,815** | Exact `25,862` gates & `3,969` ANDs — identical to Encryption via zero-NOT $a \boxminus b = \overline{\overline{a} \boxplus b}$ |
| **`speck128_128_dec_balanced_bk`** | `256 -> 128` | **35,761** | **14,427** | 17,052 | 4,282 | **0** | **1,141** | **569** | Brent-Kung decryption + key schedule (identical `35,761`g / `14,427`A to Encryption) |
| **`speck128_128_dec_min_ad_compact`** | `256 -> 128` | **49,223** | **24,031** | 20,910 | 4,282 | **0** | **891** | **334** | Compact `AD = 334` (`-44` AD vs `63 × 6 = 378` uniform Shifted-Sklansky) |
| **`speck128_128_dec_min_ad`** | `256 -> 128` | **80,609** | **42,334** | 36,002 | 2,273 | **0** | **648** | **334** | Carry-last reassociated decryption at `AD = 334`, `GD = 648` |
| **`speck128_128_dec_min_gd`** | `256 -> 128` | **80,213** | **42,258** | 35,682 | 2,273 | **0** | **630** | **341** | Lowest decryption Gate Depth (`GD = 630`, `13.58x` shallower than `dec_min_gate`) |
| **`speck128_192_enc_min_gate`** | `320 -> 128` | **26,682** | **4,095** | 22,294 | 293 | **0** | **3,165** | **1,039** | Exact `65 × 63 = 4,095` ANDs (`0` extra gates for all 32 round constants) |
| **`speck128_192_enc_min_ad_compact`** | `320 -> 128` | **46,385** | **21,682** | 24,481 | 222 | **0** | **430** | **166** | Compact `AD = 166` (`5.03 AD/round`, `-32` AD vs `33 × 6 = 198` uniform bound) |
| **`speck128_192_enc_min_ad`** | `320 -> 128` | **71,025** | **36,554** | 34,249 | 222 | **0** | **329** | **166** | Arrival-time DP `AD = 166`, `GD = 329` (`9.97 GD/round`) |
| **`speck128_256_enc_min_gate`** | `384 -> 128` | **27,502** | **4,221** | 22,987 | 294 | **0** | **3,190** | **1,047** | Exact `67 × 63 = 4,221` ANDs (`0` extra gates for all 33 round constants) |
| **`speck128_256_enc_min_ad_compact`** | `384 -> 128` | **47,790** | **22,332** | 25,235 | 223 | **0** | **440** | **170** | Compact `AD = 170` (`5.000 AD/round`, `-34` AD vs `34 × 6 = 204` uniform bound) |
| **`speck128_256_enc_min_ad`** | `384 -> 128` | **73,176** | **37,655** | 35,298 | 223 | **0** | **339** | **170** | Arrival-time DP `AD = 170` (`5.000 AD/round`), `GD = 339` (`9.97 GD/round`) |
| **`speck128_round_min_gate`** | `192 -> 128` | **442** | **63** | 379 | 0 | **0** | **189** | **63** | Pure `{AND, XOR}` single round (`63` AND, `379` XOR, `0` XNOR, `0` NOT) |
| **`speck128_round_shifted_sklansky`** | `192 -> 128` | **892** | **383** | 509 | 0 | **0** | **13** | **6** | Pure `{AND, XOR}` Offset-1 Shifted-Sklansky (`AD = 6`, `GD = 13`, `0` XNOR, `0` NOT) |
| **`speck128_round_min_gd`** | `192 -> 128` | **1,375** | **718** | 657 | 0 | **0** | **12** | **7** | Pure `{AND, XOR}` Fibonacci-asymmetric single round (`GD = 12`, `AD = 7`, `0` XNOR, `0` NOT) |

> **Scope and prior-art note:** Neither the NIST Circuit Complexity Project (`usnistgov/Circuits`) nor the University of Bristol MPC-Circuits archive (`Bristol Fashion`) publishes a SPECK-128 Boolean circuit benchmark. Comparisons above are therefore stated strictly against the exact `63`-AND-per-addition ripple decomposition (`63 × 63 = 3,969` ANDs for 32-round SPECK-128/128, `65 × 63 = 4,095` for 33-round SPECK-128/192, `67 × 63 = 4,221` for 34-round SPECK-128/256), the uniform-arrival `ceil(log2(64)) = 6` AD/round Shifted-Sklansky bound (`192` AD for 32 rounds, `198` for 33, `204` for 34, `378` for serialized KS + decryption), and across the Pareto frontier inside this release. No claim of proven global gate-count or depth optimality is made.

## Algebraic Constructions

1. **Sub-Uniform `5.00 AD/Round` Steady-State Arrival Compression (`AD = 161` vs Uniform `192`, `AD = 170` = Exact `5.000 AD/Round` on 34-Round SPECK-128/256):**
   In SPECK-128 round $i$, $x_{i+1} = (\mathrm{ROR}_{64}(x_i, 8) \boxplus y_i) \oplus k_i$ and $y_{i+1} = \mathrm{ROL}_{64}(y_i, 3) \oplus x_{i+1}$. Because $\mathrm{ROL}_{64}(y_i, 3)$ acts on the *previous* round's state $y_i$ (which arrived a full round earlier than $x_{i+1}$), it never delays $y_{i+1}$: every bit satisfies $\mathrm{AD}(y_{i+1}[j]) = \mathrm{AD}(x_{i+1}[j])$ with **zero high-bit wraparound into low bit positions of $y_{i+1}$**. Meanwhile $\mathrm{ROR}_{64}(x_{i+1}, 8)$ places the early low bits $x_{i+1}[0..7]$ at upper positions $56..63$ and shifts $x_{i+1}[8..31]$ into low positions $0..23$. An exact $O(63^3)$ arrival-time interval dynamic program over prefix split points $m \in [l, r-1]$ exploits this asymmetric arrival profile to advance every steady-state round by **`5` AND-depth** instead of the uniform-arrival bound `6 = ceil(log2(64))` — achieving **`AD = 161`** on 32-round SPECK-128/128 (`-31` AD vs `192`, `6.12x` lower than `min_gate`), **`AD = 166`** on 33-round SPECK-128/192 (`-32` AD vs `198`), and **`AD = 170`** on 34-round SPECK-128/256 (`-34` AD vs `204`, exact `5.000 AD/round`). Moreover, allowing GD slack among AD-optimal prefix splits (`min_ad_compact`) preserves exact **`AD = 161`** in only **`45,052` gates (`21,131` ANDs)** — strictly beating uniform Offset-1 Shifted-Sklansky (`50,314`g, `24,129`A, `AD = 192`) by **`-5,262` total gates**, **`-2,998` ANDs (`-12.4%`)**, and **`-31` AD** simultaneously.
2. **Parallel Key-Schedule Alignment (`0` Key-Schedule Stall on Encryption):**
   Because round key $k_i$ is XORed *after* round $i$'s modular addition $\mathrm{ROR}_{64}(x_i, 8) \boxplus y_i$ and obeys the identical $(\alpha=8, \beta=3)$ ARX recurrence ($l_{i+m-1} = (k_i \boxplus \mathrm{ROR}_{64}(l_i, 8)) \oplus i$, $k_{i+1} = \mathrm{ROL}_{64}(k_i, 3) \oplus l_{i+m-1}$), every round key $k_i$ finishes one full round (`5` AD / `10` GD) ahead of round $i$'s sum word — eliminating key-schedule critical-path stalls across all 32–34 rounds (and allowing `ks_carry_last = False` inside `min_ad` and `min_gd` to trim ~`1,770`–`2,000` XOR gates at zero depth cost).
3. **Carry-Last Triple-Fused Reassociation & Fibonacci-Asymmetric Prefix Trees (`GD = 308`, `9.625 GD/Round`):**
   Let $p_i[j] = x_i[(j+8)\bmod 64] \oplus y_i[j]$ and let $c_i[j]$ denote the carry into bit $j$. Since $p_i[j]$, $k_i[j]$, and $\mathrm{ROL}_{64}(y_i, 3)[j]$ are all ready before $c_i[j]$, precomputing $pk_i[j] = p_i[j] \oplus k_i[j]$ and $pw_i[j] = pk_i[j] \oplus \mathrm{ROL}_{64}(y_i, 3)[j]$ off the critical path lets *both* $x_{i+1}[j] = pk_i[j] \oplus c_i[j]$ and $y_{i+1}[j] = pw_i[j] \oplus c_i[j]$ finish at `+1` GD after $c_i[j]$ (saving `2` GD/round = `-64` GD over sequential `s -> x' -> y'`). Furthermore, because prefix generate merge $G_{r:l} = G_{r:m+1} \oplus (P_{r:m+1} \land G_{m:l})$ satisfies $\mathrm{GD}(G_{r:l}) = \max(\mathrm{GD}(G_{r:m+1}) + 1,\; \max(\mathrm{GD}(P_{r:m+1}), \mathrm{GD}(G_{m:l})) + 2)$, minimizing `(GD, AD)` in the interval DP automatically constructs Fibonacci-asymmetric prefix trees reaching **`GD = 308`** (`9.625 GD/round`) on full SPECK-128/128 Encryption and **`GD = 12`** on a single 64-bit round.
4. **Zero-Cost Round-Constant Folding & Exact Zero-NOT Decryption Identity ($a \boxminus b = \overline{\overline{a} \boxplus b}$):**
   Every key-schedule round-counter bit `i` ($0 \le i \le T-2$) folds directly into `XOR <-> XNOR` flips on the key-schedule sum outputs at **exactly `0` extra gates, `0` extra depth, `0` NOT gates, and `0` constant-`1` wire** (hitting exact `32 × 442 + 31 × 378 = 25,862` gates for SPECK-128/128, `33 × 442 + 32 × 378 = 26,682` for SPECK-128/192, and `34 × 442 + 33 × 378 = 27,502` for SPECK-128/256). For SPECK-128/128 Decryption, rewriting $(x \oplus k_i) \boxminus y = \overline{\overline{x \oplus k_i} \boxplus y}$ materializes $u_j = \mathrm{XNOR}(x_j, k_{i,j})$ directly in positive polarity and flips the post-carry sum `XOR` to `XNOR`, achieving **exact `25,862` gates and `3,969` ANDs** (identical to Encryption down to the single gate!) and enabling carry-last reassociation across decryption rounds (`GD = 648` at `AD = 334`, and `GD = 630` in `dec_min_gd`).

## Specification & Bit-Order Convention

- **Parameters (Beaulieu et al., ePrint 2013/404):** Word size $n = 64$, rotations $(\alpha, \beta) = (8, 3)$, rounds $T = 32$ (`128/128`, $m=2$), $T = 33$ (`128/192`, $m=3$), $T = 34$ (`128/256`, $m=4$).
- **Word & bit ordering:** Every 64-bit word is ordered **LSB-first** (`bit 0` = least significant bit `1 << 0`, `bit 63` = `1 << 63`), matching the standard little-endian byte stream layout:
  - **Encryption inputs (`p1..p128`, `k1..k{64m}`):** `p1..p64` = right plaintext word $y_0$, `p65..p128` = left plaintext word $x_0$; `k1..k64` = $k_0$, `k65..k128` = $l_0$ (plus `k129..k192` = $l_1$ for `128/192`, `k193..k256` = $l_2$ for `128/256`).
  - **Encryption outputs (`y1..y128`):** `y1..y64` = right ciphertext word $y_T$, `y65..y128` = left ciphertext word $x_T$.
  - **Decryption inputs (`c1..c128`, `k1..k128`) & outputs (`y1..y128`):** `c1..c64` = $y_T$, `c65..c128` = $x_T$, `k1..k64` = $k_0$, `k65..k128` = $l_0$; outputs `y1..y64` = $y_0$, `y65..y128` = $x_0$.
  - **Single-round inputs (`p1..p128`, `k1..k64`) & outputs (`y1..y128`):** `p1..p64` = $y$, `p65..p128` = $x$, `k1..k64` = round key $rk$; outputs `y1..y64` = $y'$, `y65..y128` = $x'$.

## Verification & Reproducibility

Every circuit is verified by the bundled zero-dependency Python verifier against all three official Beaulieu et al. (ePrint 2013/404, Appendix C) test vectors (`SPECK-128/128`, `SPECK-128/192`, `SPECK-128/256`, both encryption and decryption), `256` bitsliced vectors (including cross-mode equivalence and `Dec(Enc(pt, k), k) == pt` invertibility), exact gate/depth/dead-gate tallies, filename/index SHA-256 parity, and a last-gate must-fail mutation control:

```bash
sha256sum -c SHA256SUMS
python3 verify_speck128_circuits.py
```

## References

- **R. Beaulieu, D. Shors, J. Smith, S. Treatman-Clark, B. Weeks, & L. Wingers** (2013), *The SIMON and SPECK Families of Lightweight Block Ciphers*, IACR Cryptology ePrint Archive, Report 2013/404.
- **R. Beaulieu, D. Shors, J. Smith, S. Treatman-Clark, B. Weeks, & L. Wingers** (2015), *The SIMON and SPECK Lightweight Block Ciphers*, Proc. 52nd ACM/EDAC/IEEE Design Automation Conference (DAC 2015), pp. 1–6.
- **J. Boyar, R. Peralta, & D. Pochuev** (2000), *On the multiplicative complexity of Boolean functions over the basis $(\wedge, \oplus, 1)$*, Theoretical Computer Science, 235(1):43–57.
- **J. Sklansky** (1960), *Conditional-Sum Addition Logic*, IRE Transactions on Electronic Computers, EC-9(2):226–231.
- **R. P. Brent & H. T. Kung** (1982), *A Regular Layout for Parallel Adders*, IEEE Transactions on Computers, C-31(3):260–264.
- **N. P. Smart et al.**, *Bristol Fashion MPC Circuits*; **NIST Circuit Complexity Project** (`usnistgov/Circuits`).

## License

MIT License — see [LICENSE](LICENSE).

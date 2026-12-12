#!/usr/bin/env python3
"""
Zero-dependency independent verifier for VerifyHash SPECK-128 Boolean circuits
(SPECK-128/128 Enc & Dec, SPECK-128/192 Enc, SPECK-128/256 Enc, and SPECK-128 Single Round).

Checks every circuit for:
  1. SHA-256 integrity, filename tag parity, and exact circuits/index.json match
  2. Strictly 2-input {AND, XOR, XNOR} basis (0 NOT gates), acyclic topology, 0 dead gates
  3. Exact gate count, AND/XOR/XNOR tallies, Gate-Depth (GD), and AND-Depth (AD)
  4. Official Beaulieu et al. (IACR ePrint 2013/404, Appendix C) KATs for SPECK-128/128,
     SPECK-128/192, and SPECK-128/256 (Enc + Dec) + 256-vector bitsliced evaluation
  5. Cross-mode functional equivalence across all Pareto points and Enc/Dec invertibility
  6. Last-gate must-fail mutation negative control
"""
import hashlib
import json
import os
import random
import re

MASK64 = (1 << 64) - 1
TAG_RE = re.compile(r"_g(\d+)_a(\d+)_gd(\d+)_ad(\d+)\.slp$")


def ror64(x, r):
    return ((x >> r) | ((x << (64 - r)) & MASK64)) & MASK64


def rol64(x, r):
    return (((x << r) & MASK64) | (x >> (64 - r))) & MASK64


def speck128_key_schedule(key_words, rounds):
    k = key_words[0]
    l_list = list(key_words[1:])
    rks = [k]
    for i in range(rounds - 1):
        new_l = ((k + ror64(l_list[i], 8)) & MASK64) ^ i
        k = rol64(k, 3) ^ new_l
        l_list.append(new_l)
        rks.append(k)
    return rks


def speck128_round(x, y, rk):
    x = ((ror64(x, 8) + y) & MASK64) ^ rk
    y = rol64(y, 3) ^ x
    return x, y


def speck128_enc(pt_y, pt_x, key_words, rounds):
    rks = speck128_key_schedule(key_words, rounds)
    x, y = pt_x, pt_y
    for rk in rks:
        x, y = speck128_round(x, y, rk)
    return y, x


def speck128_dec(ct_y, ct_x, key_words, rounds):
    rks = speck128_key_schedule(key_words, rounds)
    x, y = ct_x, ct_y
    for rk in reversed(rks):
        y = ror64(x ^ y, 3)
        x = rol64(((x ^ rk) - y) & MASK64, 8)
    return y, x


def check_official_kats():
    # Beaulieu et al. (ePrint 2013/404, Appendix C):
    # SPECK-128/128 (T=32)
    k128 = [0x0706050403020100, 0x0F0E0D0C0B0A0908]
    pt128 = (0x7469206564616D20, 0x6C61766975716520)
    ct128 = (0x7860FEDF5C570D18, 0xA65D985179783265)
    assert speck128_enc(pt128[0], pt128[1], k128, 32) == ct128
    assert speck128_dec(ct128[0], ct128[1], k128, 32) == pt128

    # SPECK-128/192 (T=33)
    k192 = [0x0706050403020100, 0x0F0E0D0C0B0A0908, 0x1716151413121110]
    pt192 = (0x43206F7420746E65, 0x7261482066656968)
    ct192 = (0xF9BC185DE03C1886, 0x1BE4CF3A13135566)
    assert speck128_enc(pt192[0], pt192[1], k192, 33) == ct192
    assert speck128_dec(ct192[0], ct192[1], k192, 33) == pt192

    # SPECK-128/256 (T=34)
    k256 = [0x0706050403020100, 0x0F0E0D0C0B0A0908, 0x1716151413121110, 0x1F1E1D1C1B1A1918]
    pt256 = (0x202E72656E6F6F70, 0x65736F6874206E49)
    ct256 = (0x4EEEB48D9C188F43, 0x4109010405C0F53E)
    assert speck128_enc(pt256[0], pt256[1], k256, 34) == ct256
    assert speck128_dec(ct256[0], ct256[1], k256, 34) == pt256


def parse_slp(path):
    gates = []
    in_slp = False
    with open(path) as f:
        for line in f:
            s = line.strip()
            if s == "begin SLP":
                in_slp = True
                continue
            if s == "end SLP":
                break
            if not in_slp or not s or s.startswith("#"):
                continue
            op, out, a, b = s.split()
            assert op in ("AND", "XOR", "XNOR"), f"Forbidden op {op}"
            gates.append((op, out, a, b))
    return gates


def make_test_vectors(kind, rounds, m_words, nvec=256):
    rng = random.Random(20261212)
    in_words = []
    out_words = []
    if kind == "round":
        kats = [
            (0, 0, 0),
            (0x7469206564616D20, 0x6C61766975716520, 0x0706050403020100),
            (MASK64, MASK64, MASK64),
        ]
        for py, px, rk in kats:
            nx, ny = speck128_round(px, py, rk)
            in_words.append([py, px, rk])
            out_words.append([ny, nx])
        while len(in_words) < nvec:
            py, px, rk = rng.getrandbits(64), rng.getrandbits(64), rng.getrandbits(64)
            nx, ny = speck128_round(px, py, rk)
            in_words.append([py, px, rk])
            out_words.append([ny, nx])
        return in_words, out_words

    if m_words == 2:
        kat_pt = (0x7469206564616D20, 0x6C61766975716520)
        kat_ct = (0x7860FEDF5C570D18, 0xA65D985179783265)
        kat_k = [0x0706050403020100, 0x0F0E0D0C0B0A0908]
    elif m_words == 3:
        kat_pt = (0x43206F7420746E65, 0x7261482066656968)
        kat_ct = (0xF9BC185DE03C1886, 0x1BE4CF3A13135566)
        kat_k = [0x0706050403020100, 0x0F0E0D0C0B0A0908, 0x1716151413121110]
    else:
        kat_pt = (0x202E72656E6F6F70, 0x65736F6874206E49)
        kat_ct = (0x4EEEB48D9C188F43, 0x4109010405C0F53E)
        kat_k = [0x0706050403020100, 0x0F0E0D0C0B0A0908, 0x1716151413121110, 0x1F1E1D1C1B1A1918]

    if kind == "enc":
        in_words.append([kat_pt[0], kat_pt[1]] + kat_k)
        out_words.append([kat_ct[0], kat_ct[1]])
        for py, px, kw in [(0, 0, [0] * m_words), (MASK64, MASK64, [MASK64] * m_words)]:
            oy, ox = speck128_enc(py, px, kw, rounds)
            in_words.append([py, px] + kw)
            out_words.append([oy, ox])
        while len(in_words) < nvec:
            py, px = rng.getrandbits(64), rng.getrandbits(64)
            kw = [rng.getrandbits(64) for _ in range(m_words)]
            oy, ox = speck128_enc(py, px, kw, rounds)
            in_words.append([py, px] + kw)
            out_words.append([oy, ox])
    else:
        in_words.append([kat_ct[0], kat_ct[1]] + kat_k)
        out_words.append([kat_pt[0], kat_pt[1]])
        for cy, cx, kw in [(0, 0, [0] * m_words), (MASK64, MASK64, [MASK64] * m_words)]:
            oy, ox = speck128_dec(cy, cx, kw, rounds)
            in_words.append([cy, cx] + kw)
            out_words.append([oy, ox])
        while len(in_words) < nvec:
            # Use encrypt outputs so Enc/Dec invertibility is also tested directly
            py, px = rng.getrandbits(64), rng.getrandbits(64)
            kw = [rng.getrandbits(64) for _ in range(m_words)]
            cy, cx = speck128_enc(py, px, kw, rounds)
            in_words.append([cy, cx] + kw)
            out_words.append([py, px])
    return in_words, out_words


def verify_circuit(entry, base_dir):
    slp_path = os.path.join(base_dir, "circuits", entry["file"])
    raw = open(slp_path, "rb").read()
    sha = hashlib.sha256(raw).hexdigest()
    assert sha == entry["sha256"], f"SHA-256 mismatch for {entry['file']}"

    m = TAG_RE.search(entry["file"])
    assert m, f"Missing metric tag in filename {entry['file']}"
    fn_tot, fn_and, fn_gd, fn_ad = (int(m.group(i)) for i in range(1, 5))

    gates = parse_slp(slp_path)
    kind = entry["kind"]
    rounds = entry["rounds"]
    m_words = entry["key_words"]

    if kind == "dec":
        in_names = [f"c{i}" for i in range(1, 129)] + [f"k{i}" for i in range(1, 64 * m_words + 1)]
    elif kind == "round":
        in_names = [f"p{i}" for i in range(1, 129)] + [f"k{i}" for i in range(1, 65)]
    else:
        in_names = [f"p{i}" for i in range(1, 129)] + [f"k{i}" for i in range(1, 64 * m_words + 1)]
    out_names = [f"y{i}" for i in range(1, 129)]

    assert len(in_names) == entry["inputs"]
    assert len(out_names) == entry["outputs"]

    defined = set(in_names)
    gd_map = {n: 0 for n in in_names}
    ad_map = {n: 0 for n in in_names}
    counts = {"AND": 0, "XOR": 0, "XNOR": 0}
    producers = {}
    for op, out, a, b in gates:
        assert a in defined and b in defined, f"Undefined operand in {entry['file']}: {op} {out} {a} {b}"
        assert out not in defined, f"Redefined wire {out} in {entry['file']}"
        defined.add(out)
        counts[op] += 1
        gd_map[out] = max(gd_map[a], gd_map[b]) + 1
        ad_map[out] = max(ad_map[a], ad_map[b]) + (1 if op == "AND" else 0)
        producers[out] = (a, b)

    # Dead-gate audit
    live = set(out_names)
    for o in out_names:
        assert o in producers, f"Missing output wire {o}"
    for op, out, a, b in reversed(gates):
        if out in live:
            live.add(a)
            live.add(b)
    dead = sum(1 for _, out, _, _ in gates if out not in live)
    assert dead == 0, f"{dead} dead gates in {entry['file']}"

    tot = len(gates)
    gd = max(gd_map[o] for o in out_names)
    ad = max(ad_map[o] for o in out_names)
    assert tot == entry["total_gates"] == fn_tot
    assert counts["AND"] == entry["and_gates"] == fn_and
    assert counts["XOR"] == entry["xor_gates"]
    assert counts["XNOR"] == entry["xnor_gates"]
    assert entry["not_gates"] == 0
    assert gd == entry["gate_depth"] == fn_gd
    assert ad == entry["and_depth"] == fn_ad
    if kind == "round":
        assert counts["XNOR"] == 0, f"Single-round circuit {entry['file']} must have 0 XNOR"

    # Bitsliced evaluation on 256 vectors (official KATs + edge cases + random)
    in_words, out_words = make_test_vectors(kind, rounds, m_words, nvec=256)
    nvec = len(in_words)
    all_ones = (1 << nvec) - 1
    env = {n: 0 for n in in_names}
    for v_idx, words in enumerate(in_words):
        bit = 1 << v_idx
        for wi, w in enumerate(words):
            base = wi * 64
            for j in range(64):
                if (w >> j) & 1:
                    env[in_names[base + j]] |= bit

    for op, out, a, b in gates:
        va, vb = env[a], env[b]
        if op == "AND":
            env[out] = va & vb
        elif op == "XOR":
            env[out] = va ^ vb
        else:
            env[out] = (va ^ vb) ^ all_ones

    got_vecs = []
    for v_idx, exp_words in enumerate(out_words):
        got_w = []
        for wi, ew in enumerate(exp_words):
            base = wi * 64
            gw = 0
            for j in range(64):
                if (env[out_names[base + j]] >> v_idx) & 1:
                    gw |= 1 << j
            assert gw == ew, f"Eval mismatch on {entry['file']} vec {v_idx} word {wi}: {hex(gw)} != {hex(ew)}"
            got_w.append(gw)
        got_vecs.append(tuple(got_w))

    # Last-gate must-fail mutation control
    mut_op, mut_out, mut_a, mut_b = gates[-1]
    assert mut_out in live
    mut_env = dict(env)
    va, vb = mut_env[mut_a], mut_env[mut_b]
    if mut_op == "AND":
        mut_env[mut_out] = (va & vb) ^ all_ones
    elif mut_op == "XOR":
        mut_env[mut_out] = (va ^ vb) ^ all_ones
    else:
        mut_env[mut_out] = va ^ vb
    mut_diff = any(mut_env[o] != env[o] for o in out_names)
    assert mut_diff, f"Mutation negative control failed to alter output on {entry['file']}"

    return got_vecs


def main():
    base_dir = os.path.dirname(os.path.abspath(__file__))
    check_official_kats()
    idx_path = os.path.join(base_dir, "circuits", "index.json")
    index = json.load(open(idx_path))
    circuits = index["circuits"]
    assert len(circuits) > 0

    by_variant = {}
    for entry in circuits:
        got_vecs = verify_circuit(entry, base_dir)
        key = (entry["kind"], entry["rounds"], entry["key_words"])
        if key in by_variant:
            assert by_variant[key] == got_vecs, f"Cross-mode mismatch for {entry['name']}"
        else:
            by_variant[key] = got_vecs
        print(
            f"[PASS] {entry['name']:<34} | {entry['total_gates']:>6}g "
            f"({entry['and_gates']:>5}A, {entry['xor_gates']:>5}X, {entry['xnor_gates']:>4}XN, 0N) | "
            f"GD={entry['gate_depth']:>4} AD={entry['and_depth']:>4} | 256/256 vecs + neg-ctrl OK"
        )

    print(f"\nALL {len(circuits)}/{len(circuits)} SPECK-128 CIRCUITS VERIFIED (0 NOT, 0 dead gates, KATs + 256 vecs + neg-ctrl PASS)")


if __name__ == "__main__":
    main()

#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
verify_equations.py

Zero-dependency verification and audit script for:
"Samuel – Navier Stokes Equation Solution 2 and Relation with Riemann Hypotesis Equation"

Author: Samuel Hasiholan Omega, S. Tr. T. (Samuel Hasiholan Omega Purba, S. Tr. T.)
Affiliation: Teknik Elektro, Prodi Teknik Robotika dan Kecerdasan Buatan, Politeknik Negeri Batam
Closing Attribution: Founder & C.E.O : BeruangLaut.ID
License: MIT License (Copyright (c) 2026 Samuel Hasiholan Omega, S. Tr. T.)

Verifies:
  1. File integrity (exact byte sizes and SHA-256 digests) of the primary assets
     (accepting both LF and CRLF checkouts for text asset LICENSE).
  2. Algebraic consistency of Branch A (E01-E12), Branch B (E13, E19-E21),
     Einstein Field Equations (E22-E25, c = 1), and Heisenberg Uncertainty
     Principle (E26-E33), including negative and positive I_zeta sign cases.
  3. Transparent numerical checks for audit findings T-01, T-04, T-05, T-07,
     T-08, T-10, and T-11 without modifying any manuscript equation.
  4. Direct OOXML structure verification of the .docx manuscript (54 equations,
     P006-P113) and Markdown/LaTeX block parity in README.md.

Usage:
  python verify_equations.py
"""

import hashlib
import math
import os
import re
import sys
import xml.etree.ElementTree as ET
import zipfile

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

DOCX_NAME = (
    "Samuel – Navier Stokes Equation Solution 2 "
    "and Relation with Riemann Hypotesis Equation.docx"
)
PDF_NAME = (
    "Samuel – Navier Stokes Equation Solution 2 "
    "and Relation with Riemann Hypotesis Equation.pdf"
)
LICENSE_NAME = "LICENSE"
README_NAME = "README.md"
AVATAR_NAME = "avatar_profile.png"

EXPECTED_FILES = {
    DOCX_NAME: [
        (
            "binary",
            28033,
            "70CD018E2D7C2F5318CCB4B1AB4F123F0432908456D307FD5918D8D1EE815629",
        ),
    ],
    PDF_NAME: [
        (
            "binary",
            303623,
            "ACF060B256FD0696D2AED1CE343B66B04801ED1F25EDAC54A2FE7EEFAF8132F3",
        ),
    ],
    LICENSE_NAME: [
        (
            "LF",
            1090,
            "A20661B3F60D65EB52B9F6AD7D07F4341B9C64FD24EB26C0642B457CE3DDBEE8",
        ),
        (
            "CRLF",
            1111,
            "D74AB4BE6ADAB351012D2F3EAD821954B8C0411412CB2B8D3340F4ABED341382",
        ),
    ],
    AVATAR_NAME: [
        (
            "binary",
            155730,
            "474176517975A1665CFB25DFBB38BF21F27A9C23F65496538B8068D7515051CA",
        ),
    ],
}

TOL = 1e-12
NS = {
    "w": "http://schemas.openxmlformats.org/wordprocessingml/2006/main",
    "m": "http://schemas.openxmlformats.org/officeDocument/2006/math",
}


def sha256_file(path):
    digest = hashlib.sha256()
    with open(path, "rb") as handle:
        for chunk in iter(lambda: handle.read(65536), b""):
            digest.update(chunk)
    return digest.hexdigest().upper()


def sine_integral_taylor(z, terms=20):
    """Evaluate Si(z) = int_0^z (sin(x)/x) dx via convergent Maclaurin series."""
    total = 0.0
    for k in range(terms):
        power = 2 * k + 1
        total += ((-1) ** k) * (z ** power) / (power * math.factorial(power))
    return total


def check_assets():
    print("[1/6] Repository Asset Integrity (Byte Size & SHA-256)")
    ok = True
    for name, expected_variants in EXPECTED_FILES.items():
        path = os.path.join(BASE_DIR, name)
        if not os.path.isfile(path):
            print(f"  [FAIL] Missing file: {name}")
            ok = False
            continue
        actual_size = os.path.getsize(path)
        actual_hash = sha256_file(path)
        matched_variant = next(
            (
                (label, exp_size, exp_hash)
                for label, exp_size, exp_hash in expected_variants
                if actual_size == exp_size and actual_hash == exp_hash
            ),
            None,
        )
        status = "PASS" if matched_variant is not None else "FAIL"
        variant_note = (
            f" [{matched_variant[0]}]"
            if matched_variant is not None and matched_variant[0] != "binary"
            else ""
        )
        print(f"  [{status}] {name}{variant_note} | {actual_size:,} bytes | {actual_hash[:16]}...")
        if matched_variant is None:
            for label, exp_size, exp_hash in expected_variants:
                prefix = f"Expected ({label})" if label != "binary" else "Expected"
                print(f"         {prefix}: {exp_size:,} bytes | {exp_hash}")
            ok = False
    return ok


def check_branch_a():
    print("\n[2/6] Branch A: Perimeter Difference & pi-sigma Coupling (E01-E12)")
    ok = True
    max_res = 0.0
    ratio_res = abs((8.0 / 30.0) - (4.0 / 15.0))
    max_res = max(max_res, ratio_res)

    for a in (0.5, 1.0, 7.5):
        delta_p = (4.0 - math.pi) * a
        pi_from_p = ((4.0 * a) - delta_p) / a
        max_res = max(max_res, abs(pi_from_p - math.pi))

        for i_zeta in (-0.25, -1.0 / 12.0, 0.35, 2.0):
            sigma = ((8.0 * math.pi) / 30.0) * i_zeta
            pi_sigma = (0.25 * 15.0 * sigma) * (i_zeta ** -1)
            delta_p_back = (4.0 - pi_sigma) * a
            max_res = max(
                max_res,
                abs(pi_sigma - math.pi),
                abs(delta_p_back - delta_p),
            )

    passed = max_res < TOL
    ok = ok and passed
    print(f"  [{'PASS' if passed else 'FAIL'}] E01-E12 max residual = {max_res:.3e}")
    print(f"  [INFO] 8/30 = 4/15 = {4.0 / 15.0:.15f}; 4^(-1) * 15 = {0.25 * 15.0:.2f}")
    return ok


def check_branch_b_and_t01():
    print("\n[3/6] Branch B: Area Difference & Compact I_zeta (E13-E21, Audit T-01)")
    ok = True
    max_res = 0.0

    for m in (0.5, 2.0, 5.0):
        delta_l = (1.0 - (math.pi * 0.25)) * (m ** 2)
        rhs_e15 = ((m ** 2) - delta_l) / (m ** 2)
        # Check exact inversion E19 -> E13 yielding E20/E21
        for i_zeta in (-1.0 / 12.0, 1.5):
            sigma = ((8.0 * math.pi) / 30.0) * i_zeta
            delta_l_e21 = (1.0 - ((4.0 ** -2) * 15.0 * sigma * (i_zeta ** -1))) * (m ** 2)
            max_res = max(max_res, abs(delta_l_e21 - delta_l))
        # Check E15 audit: missing factor of 4
        max_res = max(max_res, abs((4.0 * rhs_e15) - math.pi))

    passed = max_res < TOL
    ok = ok and passed
    rhs_unit = 1.0 - (1.0 - math.pi * 0.25)
    print(f"  [{'PASS' if passed else 'FAIL'}] E13, E19-E21 max residual = {max_res:.3e}")
    print(f"  [INFO] 4^(-2) * 15 = 15/16 = {15.0 / 16.0:.4f}; 1 - pi/4 = {1.0 - math.pi / 4.0:.15f}")
    print(
        f"  [AUDIT T-01] E15 RHS (m^2 - Delta_L)/m^2 = {rhs_unit:.15f} (= pi/4), "
        f"not pi = {math.pi:.15f}"
    )
    return ok


def check_einstein_and_heisenberg():
    print("\n[4/6] Einstein (E22-E25, c=1) & Heisenberg (E26-E33)")
    h = 6.62607015e-34
    hbar = h / (2.0 * math.pi)
    g_const = 6.67430e-11
    t_mn = 1.23e4

    max_ein = 0.0
    max_hei = 0.0
    for i_zeta in (-0.5, -1.0 / 12.0, 0.25, 3.0):
        sigma = ((8.0 * math.pi) / 30.0) * i_zeta
        # Einstein: 8 * 4^-1 * 15 = 30
        g_std = 8.0 * math.pi * g_const * t_mn
        g_e25 = ((30.0 * sigma) * (i_zeta ** -1)) * g_const * t_mn
        max_ein = max(max_ein, abs(g_std - g_e25))

        # Heisenberg: h / (4*pi) = h * (15*sigma)^-1 * I_zeta
        bound_std = hbar / 2.0
        bound_e33 = h * ((15.0 * sigma) ** -1) * i_zeta
        max_hei = max(max_hei, abs(bound_std - bound_e33) / bound_std)

    ein_ok = (8.0 * 0.25 * 15.0 == 30.0) and (max_ein < TOL)
    hei_ok = (4.0 * 0.25 * 15.0 == 15.0) and (max_hei < TOL)
    print(
        f"  [{'PASS' if ein_ok else 'FAIL'}] E22-E25 (8 * 4^-1 * 15 = 30) "
        f"max residual = {max_ein:.3e}"
    )
    print(
        f"  [{'PASS' if hei_ok else 'FAIL'}] E26-E33 (4 * 4^-1 * 15 = 15) "
        f"max relative residual = {max_hei:.3e}"
    )
    print("  [INFO] Sign check: sigma = (4*pi/15)*I_zeta shares I_zeta's sign, preserving h/(4*pi) > 0.")
    return ein_ok and hei_ok


def check_zeta_and_dirichlet_audit():
    print("\n[5/6] Numerical Audit Checks: T-05, T-08, T-10, T-11")
    # T-05: d/dt(m^2) + (d/dt(m^{m+2}))/m^m at m=2, dm/dt=1 vs m^2=4
    m, m_dot = 2.0, 1.0
    rhs_t05 = (2.0 * m * m_dot) + ((m ** 2) * m_dot * (math.log(m) + 1.0 + (2.0 / m)))
    print(
        f"  [AUDIT T-05] At m=2, dm/dt=1: d/dt(m^2) + d/dt(m^(m+2))/m^m = "
        f"{rhs_t05:.6f} != m^2 = {m ** 2:.1f} (and = 0 if dm/dt = 0)"
    )

    # T-08: Dirichlet series zeta(s) for real s > 1
    z2 = sum(1.0 / (n ** 2) for n in range(1, 20001))
    z4 = sum(1.0 / (n ** 4) for n in range(1, 5001))
    z2_exact = (math.pi ** 2) / 6.0
    z4_exact = (math.pi ** 4) / 90.0
    ok = (abs(z2 - z2_exact) < 1e-4) and (abs(z4 - z4_exact) < 1e-10)
    print(
        f"  [AUDIT T-08] zeta(2) = {z2:.6f} (exact pi^2/6 = {z2_exact:.6f}), "
        f"zeta(4) = {z4:.12f} (exact pi^4/90 = {z4_exact:.12f})"
    )
    print("               Both finite & > 1 for Re(s) > 1; zeta(-1) = -1/12 is analytic continuation at s = -1.")

    # T-10 & T-11: Sine integral Si(-1/12)
    si_val = sine_integral_taylor(-1.0 / 12.0)
    sin_si = math.sin(si_val)
    two_sin_si = 2.0 * sin_si
    print(f"  [AUDIT T-10] Si(-1/12)        = {si_val:.15f} (vs Si(inf) = pi/2 = {math.pi / 2.0:.15f})")
    print(f"  [AUDIT T-10] sin(Si(-1/12))   = {sin_si:.15f} (vs sin(pi/2) = 1.0)")
    print(f"  [AUDIT T-11] 2*sin(Si(-1/12)) = {two_sin_si:.15f} (vs 2*sin(pi/2) = 2.0, pi = {math.pi:.15f})")
    return ok


def check_docx_and_readme_sync():
    print("\n[6/6] OOXML Manuscript (P006-P113) & README.md Parity")
    docx_path = os.path.join(BASE_DIR, DOCX_NAME)
    readme_path = os.path.join(BASE_DIR, README_NAME)
    ok = True

    with zipfile.ZipFile(docx_path) as archive:
        root = ET.fromstring(archive.read("word/document.xml"))
    body = root.find("w:body", NS)
    math_indices = []
    for idx, child in enumerate(body):
        if child.findall(".//m:oMath", NS) or child.findall(".//m:oMathPara", NS):
            math_indices.append(idx)

    count_ok = len(math_indices) == 54 and math_indices[0] == 6 and math_indices[-1] == 113
    ok = ok and count_ok
    print(
        f"  [{'PASS' if count_ok else 'FAIL'}] OOXML equations found: {len(math_indices)} "
        f"(first=P{math_indices[0]:03d}, last=P{math_indices[-1]:03d})"
    )

    p074_txt = "".join(body[74].itertext())
    p087_txt = "".join(body[87].itertext())
    p113_xml = ET.tostring(body[113], encoding="unicode")
    has_p074_pp = "+ +" in p074_txt
    has_p087_pp = "+ +" in p087_txt
    # In P113 XML, both sin(x)/x fractions should contain <m:t>sin</m:t> and <m:t>x</m:t>
    sin_x_count = len(re.findall(r"<[^>]*t[^>]*>sin</[^>]*t>", p113_xml))
    x_den_count = len(re.findall(r"<[^>]*t[^>]*>x</[^>]*t>", p113_xml))
    print(
        f"  [AUDIT T-04/T-07] P074 has '++': {has_p074_pp}; P087 has '++': {has_p087_pp}"
    )
    print(
        f"  [AUDIT T-11] P113 OOXML intact: 'sin' tokens = {sin_x_count}, 'x' tokens = {x_den_count}"
    )

    if os.path.isfile(readme_path):
        with open(readme_path, encoding="utf-8") as handle:
            readme = handle.read()
        lines = readme.splitlines()
        # Count display math fenced blocks (```math ... ```) and forbid bare $$
        math_fence_count = 0
        bare_dd_count = 0
        sec3 = re.findall(r"\*\*`\((E\d{2})\)`\s*—", readme)
        expected = [f"E{n:02d}" for n in range(1, 55)]
        has_avatar = "./avatar_profile.png" in readme
        disallowed_pattern = re.compile(
            r"\\(?:operatorname\*?|DeclareMathOperator\*?|newcommand|renewcommand|"
            r"providecommand|def|edef|gdef|xdef|let|newenvironment|renewenvironment|"
            r"usepackage|require|input|include|href|url|htmlId|htmlClass|htmlStyle|"
            r"htmlData|cssId|class|style|bbox|colorbox|fcolorbox|phantom|hphantom|"
            r"vphantom|raisebox|mathop)(?![A-Za-z])"
        )
        valid_delim_re = re.compile(
            r"(?:\(|\)|\[|\]|\\\{|\\\}|\||\\lVert|\\rVert|\\vert|\\Vert|\.|"
            r"\\langle|\\rangle|\\lfloor|\\rfloor|\\lceil|\\rceil|/)"
        )
        disallowed_hits = []
        bad_inline_ws = []
        gfm_syntax_hits = []
        delim_hits = []
        in_math_fence = False
        in_other_code = False
        adj_punct_re = re.compile(r"\$[–—/\-]\$")
        em_math_re = re.compile(r"(?<!\*)\*(?!\*)[^*\n]*\$[^*\n]*\*(?!\*)")
        paren_close_re = re.compile(r"(?<!`)\)\$\)")

        def audit_math_expr(lineno, expr):
            for mm in disallowed_pattern.finditer(expr):
                disallowed_hits.append((lineno, mm.group(0)))
            lc = len(re.findall(r"\\left(?![A-Za-z])", expr))
            rc = len(re.findall(r"\\right(?![A-Za-z])", expr))
            if lc != rc:
                delim_hits.append((lineno, f"unbalanced left/right ({lc}/{rc})"))
            for dm in re.finditer(r"\\(?:left|right)(?![A-Za-z])\s*(.{0,10})", expr):
                if not valid_delim_re.match(dm.group(1)):
                    delim_hits.append((lineno, f"invalid delimiter after \\left/\\right: {dm.group(1)!r}"))
            tmp = expr.replace("\\{", "").replace("\\}", "")
            if tmp.count("{") != tmp.count("}"):
                delim_hits.append((lineno, f"unbalanced braces ({tmp.count('{')}/{tmp.count('}')})"))

        for lineno, line in enumerate(lines, 1):
            stripped = line.strip()
            if in_math_fence:
                if stripped == "```":
                    in_math_fence = False
                else:
                    audit_math_expr(lineno, line)
                continue
            if in_other_code:
                if stripped.startswith("```"):
                    in_other_code = False
                continue
            if stripped == "```math":
                in_math_fence = True
                math_fence_count += 1
                continue
            if stripped.startswith("```"):
                in_other_code = True
                continue
            if stripped == "$$":
                bare_dd_count += 1
                gfm_syntax_hits.append((lineno, "bare-$$-use-math-fence"))
                continue

            # Validate $`...`$ spans first, then mask them out
            for bm in re.findall(r"\$`([^`]+)`\$", line):
                audit_math_expr(lineno, bm)
            masked_line = re.sub(r"\$`[^`]+`\$", "MATH", line)
            if adj_punct_re.search(masked_line):
                gfm_syntax_hits.append((lineno, "adjacent-math-punct"))
            if paren_close_re.search(masked_line):
                gfm_syntax_hits.append((lineno, "paren-before-close-paren"))
            cleaned_em = re.sub(r"`[^`]*`", "", masked_line)
            if em_math_re.search(cleaned_em):
                gfm_syntax_hits.append((lineno, "math-inside-em"))
            for seg in re.findall(r"(?<!\\)\$([^$]+)(?<!\\)\$", cleaned_em):
                if seg.startswith(" ") or seg.endswith(" "):
                    bad_inline_ws.append((lineno, seg[:40]))
                if re.search(r"\\[^A-Za-z]", seg):
                    gfm_syntax_hits.append((lineno, f"backslash-punct-in-plain-inline: {seg[:35]}"))
                audit_math_expr(lineno, seg)

        # Also validate Mermaid and rich-display code fences (prevent "Unable to render rich display")
        rich_display_hits = []
        mermaid_blocks = 0
        reserved_ids = {"end", "subgraph", "class", "style", "click", "default", "graph"}
        unsupported_rich = {
            "geojson", "topojson", "stl", "plantuml", "dot", "graphviz",
            "vega", "vega-lite", "latex", "katex",
        }
        in_mermaid = False
        in_other = False
        in_m = False
        mermaid_buf = []
        mermaid_start = 0
        for lineno, line in enumerate(lines, 1):
            st = line.strip()
            if in_m:
                if st == "```":
                    in_m = False
                continue
            if in_mermaid:
                if st == "```":
                    in_mermaid = False
                    # Check labels and syntax rules inside Mermaid block
                    for off, ml in enumerate(mermaid_buf):
                        ml_no = mermaid_start + off
                        if any(ord(ch) > 127 for ch in ml):
                            rich_display_hits.append((ml_no, "mermaid-non-ascii"))
                        if any(q in ml for q in ("\u201c", "\u201d", "\u2018", "\u2019")):
                            rich_display_hits.append((ml_no, "mermaid-smart-quote"))
                        if ml.count('"') % 2 != 0:
                            rich_display_hits.append((ml_no, "mermaid-unbalanced-quote"))
                        for lbl in re.findall(r'"([^"]*)"', ml):
                            if re.search(r"<[^>]+>", lbl):
                                rich_display_hits.append((ml_no, f"mermaid-html-tag: {lbl[:30]}"))
                            if re.search(r"[|&<>^;#]", lbl):
                                rich_display_hits.append((ml_no, f"mermaid-unsafe-char: {lbl[:30]}"))
                        for nid in re.findall(r"^\s*([A-Za-z_][A-Za-z0-9_]*)\s*\[", ml):
                            if nid.lower() in reserved_ids:
                                rich_display_hits.append((ml_no, f"mermaid-reserved-id: {nid}"))
                    mermaid_buf = []
                else:
                    mermaid_buf.append(line)
                continue
            if in_other:
                if st.startswith("```"):
                    in_other = False
                continue
            if st == "```math":
                in_m = True
                continue
            if st == "```mermaid":
                in_mermaid = True
                mermaid_blocks += 1
                mermaid_start = lineno + 1
                continue
            if st.startswith("```"):
                lang = st[3:].strip().lower()
                if lang in unsupported_rich:
                    rich_display_hits.append((lineno, f"unsupported-rich-fence: {lang}"))
                in_other = True
        if in_mermaid or in_m or in_other:
            rich_display_hits.append((len(lines), "unclosed-code-fence"))

        rich_ok = len(rich_display_hits) == 0
        macros_ok = (
            (len(disallowed_hits) == 0)
            and (len(bad_inline_ws) == 0)
            and (len(gfm_syntax_hits) == 0)
            and (len(delim_hits) == 0)
            and (bare_dd_count == 0)
            and rich_ok
        )
        readme_ok = (math_fence_count == 54) and (sec3 == expected) and has_avatar and macros_ok
        ok = ok and readme_ok
        print(
            f"  [{'PASS' if readme_ok else 'FAIL'}] README.md parity: "
            f"{math_fence_count} ```math display blocks, {len(sec3)}/54 labeled equations, "
            f"avatar embedded={has_avatar}"
        )
        print(
            f"  [{'PASS' if macros_ok else 'FAIL'}] GitHub MathJax safety: "
            f"{len(disallowed_hits)} disallowed macros, "
            f"{len(bad_inline_ws)} padded inline-$ spans, "
            f"{len(gfm_syntax_hits)} GFM delimiter/escape traps, "
            f"{len(delim_hits)} \\left/\\right/brace errors"
        )
        print(
            f"  [{'PASS' if rich_ok else 'FAIL'}] Mermaid & rich-display safety: "
            f"{mermaid_blocks} mermaid block(s), {len(rich_display_hits)} hazard(s)"
        )
        for label, bucket in [
            ("Disallowed hits", disallowed_hits),
            ("Padded inline-$ hits", bad_inline_ws),
            ("GFM trap hits", gfm_syntax_hits),
            ("Delimiter hits", delim_hits),
            ("Rich-display hits", rich_display_hits),
        ]:
            if bucket:
                print(f"         {label}: {bucket[:10]}")
    else:
        print("  [WARN] README.md not found in script directory")

    return ok


def main():
    print("=" * 72)
    print("Verification & Audit: Samuel – Navier Stokes Equation Solution 2")
    print("                      and Relation with Riemann Hypotesis Equation")
    print("=" * 72)

    results = [
        check_assets(),
        check_branch_a(),
        check_branch_b_and_t01(),
        check_einstein_and_heisenberg(),
        check_zeta_and_dirichlet_audit(),
        check_docx_and_readme_sync(),
    ]

    print("\n" + "=" * 72)
    if all(results):
        print("OVERALL STATUS: PASS (integrity & algebraically consistent checks verified;")
        print("                manuscript audit findings T-01..T-11 reported explicitly)")
        print("“Don’t doubt to be Great!”")
        return 0
    print("OVERALL STATUS: FAIL (see [FAIL] items above)")
    return 1


if __name__ == "__main__":
    sys.exit(main())

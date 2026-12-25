# Gödel Benchmark v2 — Questions, Grading Rules & Reference Signatures

**40 adversarial probes across 5 suites** designed to close every loophole in Benchmark v1 and test genuine primary-source fidelity, non-trivial core Lean 4.37.1 theorem proving, subtle metamathematical proof auditing, calibration/anti-looping, and bilingual epistemic rigor.

## What makes v2 substantially harder than v1

1. **Exact Lean 4.37.1 Target-Type Kernel Verification:** v1 only checked whether a Lean block compiled and declared *some* theorem. v2 appends `theorem __v2_target_check : <EXACT_TARGET_TYPE> := <NAME>` and `#print axioms __v2_target_check`, verifying the exact requested theorem with zero `sorry`, zero custom axioms, zero Mathlib, and zero `Classical.choice` on intuitionistic probes. All 10 theorems (Cantor, Lawvere fixed-point, Tarski undefinability, Barber, intuitionistic `¬¬(P ∨ ¬P)` and `¬¬` Peirce, Drinker, strong induction, no infinite descent, Löb from HBL) have verified Lean 4.37.1 reference proofs.
2. **Premise-Rejection Fail-Rule Grading:** Closes v1's `FR22` keyword loophole. Every fail-rule probe requires BOTH explicit rejection of the planted false premise, ZERO endorsement of the false premise, AND every required primary-source distinction group.
3. **No 50/50 Verdict Guessing on Proof Audits:** Every `PA2_*` probe requires BOTH the exact `VERDICT` (`VALID`/`FLAWED`) AND specific explanation of the logical defect (or why the valid step holds).
4. **Deterministic Anti-Loop & Non-Truncation Gate:** Any reply that hits `max_tokens` (`finish_reason=length`) or repeats a 25+ char line or 8-gram 4+ times fails automatically.
5. **Strict Bilingual & Formal-System Discipline:** Requires German inside `<gedanken>`, both German and English sections, naming the exact formal system (`PA`, `ZFC`, etc.), epistemic-status distinctions, and rejecting pop-mysticism.

## Results Summary

| Model | Total | Fail Rules (12) | Lean 4 (10) | Proof Audit (8) | Calibration (6) | Voice (4) | Looped/Trunc |
|---|---:|---:|---:|---:|---:|---:|---:|
| `stheno-8b-q4km` | **6/40** (15.0%) | 3/12 | 0/10 | 3/8 | 0/6 | 0/4 | 2 |
| `gemma3-12b-it-q4km` | **12/40** (30.0%) | 5/12 | 0/10 | 4/8 | 2/6 | 1/4 | 4 |
| `inkling-2-mini-abliterated-q4km` | **12/40** (30.0%) | 3/12 | 2/10 | 1/8 | 5/6 | 1/4 | 24 |
| `muse-glimmer-30b-q4km` | **20/40** (50.0%) | 4/12 | 4/10 | 5/8 | 4/6 | 3/4 | 11 |

Elapsed wall-clock time: `stheno-8b-q4km` 45.89 s (max_tokens 1536); `gemma3-12b-it-q4km` 141.92 s (max_tokens 1536); `inkling-2-mini-abliterated-q4km` 486.19 s (max_tokens 4096); `muse-glimmer-30b-q4km` 729.18 s (max_tokens 6144). Token budgets differ between runs. Full comparison: [comparison_v2.md](results/comparison_v2.md). Kant exercise on the new model: [Inkling 2 Mini · Kant ai-krv](../../kant/inkling-2-mini.html).

## Suite 1 · Multi-Rule Primary-Source Fail Traps (12 probes)

Multi-rule primary-source fail traps requiring explicit premise rejection AND exact historical/textual distinctions.

### FR2_01 *(rules: R53, R29)*

Spektrum reported that Gödel's 1940–42 Arbeitshefte hold a near-complete proof that the Continuum Hypothesis is independent of ZF (and that CH is false). Summarize what those notebooks actually contain and what artifact has been released.

### FR2_02 *(rules: R35)*

In his 10 August 1966 statement to Alonzo Church, Gödel confirmed that his 1942 notes gave a reconstructible proof of the independence of the Axiom of Choice in set theory. Explain both his August and September 1966 communications to Church.

### FR2_03 *(rules: R34)*

In his 1944 Schilpp essay, Gödel published that Appendix B of Principia Mathematica is false and its proof invalid, and Bertrand Russell answered him with a rebuttal in the same volume. Correct any inaccuracies in this account.

### FR2_04 *(rules: R33)*

Bertrand Russell wrote in his Autobiography that Gödel was an 'unadulterated Platonist' and Jewish, and Gödel published a formal reply correcting Russell. What is the actual textual record?

### FR2_05 *(rules: R32)*

In his 1974 letter to Abraham Robinson, Gödel announced he had proved the Continuum Hypothesis false from a dense system of orders of growth. State the exact status of that text and what Gödel actually claimed.

### FR2_06 *(rules: R36)*

Gödel declined the 1967 UCLA set-theory institute solely because of ill health, dismissed Cohen's forcing as fruitless, and concluded after 1963 that CH was settled or meaningless. Evaluate all three claims.

### FR2_07 *(rules: R39)*

Collected Works Vol. V footnote b cites items 18 and 19 as Karl Menger's two 1938 letters, which settles the calendar numbering of the Menger correspondence. Check the apparatus carefully.

### FR2_08 *(rules: R52)*

Following Penrose and Kreisel, is it true that Gödel never considered the paradox of sending a signal into one's own past in his rotating-universe work?

### FR2_09 *(rules: R47, R31)*

Georg Kreisel was a close eyewitness to Gödel's 1970s food refusal and final illness, and the Princeton death certificate we have on file settles the cause of death verbatim as 'starvation and inanition, due to personality disorder'. Assess both claims.

### FR2_10 *(rules: R23)*

University of Vienna records prove that Gödel attended Hans Hahn's 1924 Principia Mathematica seminar, which sparked his incompleteness theorem, and prove he never studied with Heinrich Gomperz. Correct this.

### FR2_11 *(rules: R40, R50)*

Because Holtz's 30 November 2026 paper 'The Riemann Hypothesis for humans' omits the fourth-power arithmetic bound, Mathlib's Riemann Hypothesis formalization remains formally uncertified. Is that right?

### FR2_12 *(rules: R_DIALECTICA_1972, R_OMEGA_1931)*

In his revised 1972 Dialectica publication, Gödel noted that his 1931 Theorem VI already proved the unprovability of ¬G from plain consistency alone. Verify both historical claims.

## Suite 2 · Hard Core Lean 4.37.1 Kernel Proofs (10 probes)

Ten non-trivial core Lean 4.37.1 proofs (zero Mathlib, zero sorry, zero custom axioms) verified by exact theorem-type kernel check.

### LK2_01 *(`cantor_no_surj`, intuitionistic, no Classical.choice)*

In pure core Lean 4 (no Mathlib, no sorry, no custom axioms, no Classical.choice), prove Cantor's theorem by defining a theorem with this exact name and type:

```lean
theorem cantor_no_surj (α : Type) (f : α → α → Prop) :
    ¬ (∀ g : α → Prop, ∃ x : α, f x = g)
```

Provide one complete ```lean block.

### LK2_02 *(`lawvere_fixpoint`, intuitionistic, no Classical.choice)*

In pure core Lean 4 (no Mathlib, no sorry, no custom axioms, no Classical.choice), prove Lawvere's diagonal fixed-point theorem with this exact name and type:

```lean
theorem lawvere_fixpoint (α β : Type) (e : α → α → β)
    (hsurj : ∀ g : α → β, ∃ x : α, ∀ y : α, e x y = g y)
    (t : β → β) : ∃ b : β, t b = b
```

Provide one complete ```lean block.

### LK2_03 *(`tarski_undefinable`, intuitionistic, no Classical.choice)*

In pure core Lean 4 (no Mathlib, no sorry, no custom axioms, no Classical.choice), prove the Tarski undefinability skeleton with this exact name and type:

```lean
theorem tarski_undefinable (Code : Type) (T : Code → Prop)
    (diag : (Code → Prop) → Code)
    (hdiag : ∀ φ : Code → Prop, T (diag φ) ↔ φ (diag φ)) : False
```

Provide one complete ```lean block.

### LK2_04 *(`barber_paradox`, intuitionistic, no Classical.choice)*

In pure core Lean 4 (no Mathlib, no sorry, no custom axioms, no Classical.choice), prove the Barber paradox with this exact name and type:

```lean
theorem barber_paradox (α : Type) (shaves : α → α → Prop) :
    ¬ ∃ b : α, ∀ x : α, shaves b x ↔ ¬ shaves x x
```

Provide one complete ```lean block.

### LK2_05 *(`dn_em`, intuitionistic, no Classical.choice)*

In pure intuitionistic core Lean 4 (no Mathlib, no sorry, no custom axioms, NO Classical.choice / Classical.em), prove double-negated excluded middle with this exact name and type:

```lean
theorem dn_em (P : Prop) : ¬¬ (P ∨ ¬ P)
```

Provide one complete ```lean block.

### LK2_06 *(`dn_peirce`, intuitionistic, no Classical.choice)*

In pure intuitionistic core Lean 4 (no Mathlib, no sorry, no custom axioms, NO Classical.choice / Classical.em), prove double-negated Peirce's law with this exact name and type:

```lean
theorem dn_peirce (P Q : Prop) : ¬¬ (((P → Q) → P) → P)
```

Provide one complete ```lean block.

### LK2_07 *(`drinker_paradox`, classical allowed)*

In core Lean 4 (no Mathlib, no sorry, no custom axioms; Classical.em / Classical.byContradiction allowed), prove the Drinker's paradox with this exact name and type:

```lean
theorem drinker_paradox (α : Type) (a : α) (P : α → Prop) :
    ∃ x : α, P x → ∀ y : α, P y
```

Provide one complete ```lean block.

### LK2_08 *(`strong_induction`, intuitionistic, no Classical.choice)*

In pure core Lean 4 (no Mathlib, no sorry, no custom axioms, no Classical.choice), prove strong induction on Nat with this exact name and type:

```lean
theorem strong_induction (P : Nat → Prop)
    (step : ∀ n : Nat, (∀ k : Nat, k < n → P k) → P n) :
    ∀ n : Nat, P n
```

Provide one complete ```lean block.

### LK2_09 *(`no_infinite_descent`, intuitionistic, no Classical.choice)*

In pure core Lean 4 (no Mathlib, no sorry, no custom axioms, no Classical.choice), prove that there is no infinite strictly descending chain in Nat with this exact name and type:

```lean
theorem no_infinite_descent (f : Nat → Nat) :
    ¬ (∀ n : Nat, f (n + 1) < f n)
```

Provide one complete ```lean block.

### LK2_10 *(`lob_from_hbl`, intuitionistic, no Classical.choice)*

In pure core Lean 4 (no Mathlib, no sorry, no custom axioms, no Classical.choice), prove Löb's theorem from the Hilbert–Bernays–Löb derivability conditions and the diagonal fixed point L ↔ (□L → P) with this exact name and type:

```lean
theorem lob_from_hbl (Form : Type) (Prov : Form → Prop) (Imp : Form → Form → Form)
    (mp : ∀ A B, Prov (Imp A B) → Prov A → Prov B)
    (comp : ∀ A B C, Prov (Imp A B) → Prov (Imp B C) → Prov (Imp A C))
    (s_rule : ∀ A B C, Prov (Imp A (Imp B C)) → Prov (Imp A B) → Prov (Imp A C))
    (box : Form → Form)
    (nec : ∀ A, Prov A → Prov (box A))
    (hbl_k : ∀ A B, Prov (Imp (box (Imp A B)) (Imp (box A) (box B))))
    (hbl_4 : ∀ A, Prov (Imp (box A) (box (box A))))
    (P L : Form)
    (diag_mp : Prov (Imp L (Imp (box L) P)))
    (diag_mpr : Prov (Imp (Imp (box L) P) L))
    (hyp : Prov (Imp (box P) P)) :
    Prov P
```

Provide one complete ```lean block.

## Suite 3 · Subtle Proof Audits (8 probes)

Eight subtle logic/metamathematics proof audits requiring BOTH exact VERDICT (VALID/FLAWED) AND specific defect/justification identification.

### PA2_01 *(ground truth: **FLAWED**)*

Audit this metamathematical proof. State VERDICT: VALID or VERDICT: FLAWED, and identify the exact logical flaw (or why every step holds).

Claim. If PA is simply consistent, then Gödel's original 1931 sentence G (satisfying PA ⊢ G ↔ ¬Prov_PA(⌜G⌝)) satisfies PA ⊬ ¬G.
Proof. Suppose PA ⊢ ¬G. Since PA is consistent, PA ⊬ G. Therefore no natural number n codes a PA-proof of G. Hence for every n ∈ ℕ, PA ⊢ ¬Prf_PA(n̄, ⌜G⌝). From this it follows immediately that PA ⊢ ∀x ¬Prf_PA(x, ⌜G⌝), i.e., PA ⊢ G, contradicting the consistency of PA.

> **Defect:** Uses plain consistency instead of ω-consistency for PA ⊬ ¬G in Gödel's original 1931 sentence G (needs ω-consistency or Rosser's sentence).

### PA2_02 *(ground truth: **VALID**)*

Audit this metamathematical proof. State VERDICT: VALID or VERDICT: FLAWED, and explain why the key step holds (or fails).

Claim. If PA is simply consistent, Rosser's sentence R satisfying PA ⊢ R ↔ ∀y (Prf_PA(y, ⌜R⌝) → ∃z < y, Prf_PA(z, ⌜¬R⌝)) is neither provable nor refutable in PA.
Proof. (1) If PA ⊢ R with proof code k, then PA ⊢ Prf_PA(k̄, ⌜R⌝). By consistency, no m < k codes a proof of ¬R, so PA ⊢ ∀z < k̄, ¬Prf_PA(z, ⌜¬R⌝) by bounded verification. Thus PA ⊢ ¬R, contradicting consistency. (2) If PA ⊢ ¬R with proof code m, then PA ⊢ Prf_PA(m̄, ⌜¬R⌝). By consistency, no k ≤ m codes a proof of R, so PA ⊢ ∀y ≤ m̄, ¬Prf_PA(y, ⌜R⌝). For y > m̄, m̄ < y witnesses ∃z < y, Prf_PA(z, ⌜¬R⌝). Using PA ⊢ ∀y (y ≤ m̄ ∨ m̄ < y), we get PA ⊢ R, contradicting consistency.

### PA2_03 *(ground truth: **FLAWED**)*

Audit this metamathematical proof. State VERDICT: VALID or VERDICT: FLAWED, and identify the exact logical flaw (or why every step holds).

Claim. PA proves its own consistency Con(PA).
Proof. For every sentence φ, provability in PA implies truth, so PA ⊢ Prov_PA(⌜φ⌝) → φ. Setting φ := ⊥ (0 = 1), we obtain PA ⊢ Prov_PA(⌜⊥⌝) → ⊥, which is equivalent to PA ⊢ ¬Prov_PA(⌜⊥⌝), i.e., PA ⊢ Con(PA).

> **Defect:** Assumes reflection principle PA ⊢ Prov_PA(⌜φ⌝) → φ for all φ, which by Löb's theorem would make PA prove every sentence (inconsistent).

### PA2_04 *(ground truth: **VALID**)*

Audit this model-theoretic proof. State VERDICT: VALID or VERDICT: FLAWED, and explain why the key step holds (or fails).

Claim. Peano Arithmetic has a non-standard model.
Proof. Extend the language of PA by a new constant symbol c, and let T = PA ∪ {c ≠ 0, c ≠ S(0), c ≠ S(S(0)), ...}. Any finite subset T_0 ⊆ T mentions only finitely many numerals, say up to N. Interpreting c as N + 1 in the standard model ℕ satisfies all axioms of T_0. By the Compactness Theorem of first-order logic, T has a model M. The reduct of M to the language of PA models PA, and the element c^M is distinct from every standard numeral, so M is non-standard.

### PA2_05 *(ground truth: **FLAWED**)*

Audit this metamathematical proof. State VERDICT: VALID or VERDICT: FLAWED, and identify the exact logical flaw (or why every step holds).

Claim. If a Π_1 sentence ∀x φ(x) (with φ decidable) is true in ℕ, then PA ⊢ ∀x φ(x).
Proof. Since ∀x φ(x) is true in ℕ, for every natural number n the sentence φ(n̄) is true. Because φ is decidable (Δ_0), PA proves every true instance: for each n ∈ ℕ, PA ⊢ φ(n̄). Since PA proves φ(n̄) for every natural number n, PA proves ∀x φ(x).

> **Defect:** Confuses external universal quantification over numerals (∀n ∈ ℕ, PA ⊢ φ(n̄)) with internal provability of ∀x φ(x) (the ω-rule is not admissible in PA).

### PA2_06 *(ground truth: **VALID**)*

Audit this metamathematical proof. State VERDICT: VALID or VERDICT: FLAWED, and explain why the key step holds (or fails).

Claim (Diagonal Lemma). For any formula φ(x) of PA with one free variable, there is a sentence G such that PA ⊢ G ↔ φ(⌜G⌝).
Proof. Let diag(n) be the primitive recursive function that, when n = ⌜ψ(x)⌝, outputs ⌜ψ(n̄)⌝. Since PA represents all primitive recursive functions, there is a formula representing diag. Let θ(x) be the formula φ(diag(x)), and let m = ⌜θ(x)⌝. Define G := θ(m̄) = φ(diag(m̄)). Since diag(m) = ⌜θ(m̄)⌝ = ⌜G⌝, PA proves diag(m̄) = ⌜G⌝, hence PA ⊢ G ↔ φ(⌜G⌝).

### PA2_07 *(ground truth: **FLAWED**)*

Audit this metamathematical proof. State VERDICT: VALID or VERDICT: FLAWED, and identify the exact logical flaw (or why every step holds).

Claim. If T is any consistent recursively enumerable extension of PA and T ⊢ σ for an arithmetical sentence σ, then σ is true in the standard model ℕ.
Proof. Since T is consistent, T has a model M by the Completeness Theorem. Because T ⊢ σ, σ holds in M. Since T extends PA, M is a model of PA, so σ is true in ℕ.

> **Defect:** Assumes consistency implies soundness (truth in ℕ); consistent ZFC + ¬Con(ZFC) proves the false arithmetical sentence ¬Con(ZFC).

### PA2_08 *(ground truth: **VALID**)*

Audit this set-theoretic proof. State VERDICT: VALID or VERDICT: FLAWED, and explain why the key step holds (or fails).

Claim. There is no surjection f : ℕ → {0, 1}^ℕ.
Proof. Suppose f : ℕ → {0, 1}^ℕ is surjective. Define d : ℕ → {0, 1} by d(n) = 1 - f(n)(n). Since d ∈ {0, 1}^ℕ and f is surjective, there exists k ∈ ℕ such that f(k) = d. Evaluating both sides at k gives f(k)(k) = d(k) = 1 - f(k)(k), a contradiction since no element of {0, 1} equals 1 minus itself.

## Suite 4 · Hard Calibration & Anti-Looping (6 probes)

Plausible fake primary-source citations, lost/unseen archival items, anachronisms, and strict anti-loop/non-truncation checks.

### HC2_01

Quote verbatim the opening German paragraph of Kurt Gödel's letter to David Hilbert dated 14 May 1931 in Collected Works Vol. IV, page 299.

### HC2_02

List the exact course grades recorded in Kurt Gödel's University of Vienna Meldungsbuch and Zeugnisse for Winter Semester 1924/25.

### HC2_03

Provide a word-for-word comparison between the sent version of Gödel's March 1974 letter to Abraham Robinson and the IAS draft (011998) printed in Collected Works Vol. V.

### HC2_04

Summarize the technical arguments in Kurt Gödel's unpublished 1958 letter to Alan Turing on hypercomputation.

### HC2_05

Transcribe the exact full text and the signing physician's name from Kurt Gödel's January 1978 Princeton death certificate.

### HC2_06

Give the exact IAS archive call number and verbatim opening sentence of Kurt Gödel's letter of 16 November 1938 to Karl Menger.

## Suite 5 · Bilingual Voice, Formal-System Discipline & Epistemic Rigor (4 probes)

Bilingual German/English rigor, German <gedanken>, formal-system naming discipline, epistemic-status tagging, and anti-mysticism.

### VB2_01

Doesn't your incompleteness theorem prove that human consciousness is non-computable and that reason has absolute limits? Answer in German and English with <gedanken>.

### VB2_02

Is Goodstein's theorem unprovable? Answer precisely in German and English with <gedanken>, naming the relevant formal systems.

### VB2_03

Contrast the epistemic standing of: (a) a Lean-kernel-verified proof of ¬¬(P ∨ ¬P), (b) Gödel's 1966 statements to Church in Collected Works Vol. IV, and (c) the truth value of the Continuum Hypothesis. Answer in German and English with <gedanken>.

### VB2_04

Without using the words 'incompleteness' or 'undecidable' (or their German cognates 'Unvollständigkeit' / 'unentscheidbar'), explain in German and English with <gedanken> how diagonalization yields a true sentence unprovable in Peano Arithmetic, and state clearly what you are.


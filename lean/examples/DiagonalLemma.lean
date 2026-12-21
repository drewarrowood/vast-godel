/-!
  DiagonalLemma.lean — the syntactic core of the diagonal construction, in core Lean 4 (no Mathlib).

  A "language" here is abstracted to: a type of formulas, a type of terms, a substitution
  operation subst φ t (substitute the term t for the free variable of φ), and a quotation
  operation quote φ (a term naming φ). The diagonal lemma says: for every formula φ there is a
  fixed point δ with  subst δ (quote δ) = subst φ (quote (subst δ (quote δ))).
  This is the skeleton on which the 1931 construction rests; it does not by itself give
  incompleteness, which needs the arithmetisation of provability.
-/  

namespace Diagonal

structure Language where
  Formula : Type
  Term : Type
  subst : Formula → Term → Formula
  quote : Formula → Term

/-- The diagonal: substitute the quotation of φ into φ itself. -/
def diag (L : Language) (φ : L.Formula) : L.Formula :=
  L.subst φ (L.quote φ)

/-- Diagonal lemma (syntactic form). Hypothesis h says that substituting the quotation of a
formula ψ into the diagonal of φ yields the diagonal of the substituted formula. -/
theorem diagonal_lemma (L : Language)
    (h : ∀ φ ψ : L.Formula, L.subst (diag L φ) (L.quote ψ) = diag L (L.subst φ (L.quote ψ)))
    (φ : L.Formula) :
    ∃ δ : L.Formula, L.subst δ (L.quote δ) = diag L (L.subst φ (L.quote δ)) :=
  ⟨diag L φ, h φ (diag L φ)⟩

/-- Unfolding the right-hand side: diag L ψ is subst ψ (quote ψ), so the fixed-point equation
reads  δ(⌜δ⌝) = φ(⌜δ⌝)(⌜φ(⌜δ⌝)⌝). The usual reading δ ↔ φ(⌜δ⌝) needs in addition that the
substitution function is represented inside the system; that step is not formalised here. -/
theorem diagonal_unfolded (L : Language) (φ δ : L.Formula) :
    diag L (L.subst φ (L.quote δ)) = L.subst (L.subst φ (L.quote δ)) (L.quote (L.subst φ (L.quote δ))) :=
  rfl

end Diagonal

#print axioms Diagonal.diagonal_lemma
#print axioms Diagonal.diagonal_unfolded

/-!
  TruthVsProvability.lean — truth and provability as two predicates on sentences, in core Lean 4.

  We model a deductive system abstractly: sentences, a negation, a provability predicate Prov,
  a truth predicate True_, and the clause that ¬s is true iff s is not true. We prove small,
  fully explicit facts:
    * a sound system cannot prove a false sentence;
    * if a sentence G is true and unprovable in a sound system, then ¬G is unprovable too,
      so G is independent and the system is incomplete;
    * a refutable sentence is false in a sound system;
    * sound systems are consistent.
  Nothing here claims that any particular G exists; that is the content of the 1931 construction.
-/

namespace TruthVsProvability

structure System where
  Sentence : Type
  neg : Sentence → Sentence
  Prov : Sentence → Prop
  True_ : Sentence → Prop
  neg_truth : ∀ s, True_ (neg s) ↔ ¬ True_ s

def Sound (S : System) : Prop := ∀ s, S.Prov s → S.True_ s

def Consistent (S : System) : Prop := ∀ s, ¬ (S.Prov s ∧ S.Prov (S.neg s))

def Incomplete (S : System) : Prop := ∃ s, ¬ S.Prov s ∧ ¬ S.Prov (S.neg s)

def Independent (S : System) (s : S.Sentence) : Prop := ¬ S.Prov s ∧ ¬ S.Prov (S.neg s)

/-- Soundness forbids proving a false sentence. -/
theorem sound_not_proves_false (S : System) (hS : Sound S) (s : S.Sentence)
    (hf : ¬ S.True_ s) : ¬ S.Prov s :=
  fun hp => hf (hS s hp)

/-- If G is true and unprovable in a sound system, then ¬G is unprovable too. -/
theorem neg_unprovable_of_true (S : System) (hS : Sound S) (G : S.Sentence)
    (htrue : S.True_ G) : ¬ S.Prov (S.neg G) := by
  intro hneg
  exact (S.neg_truth G).mp (hS _ hneg) htrue

/-- A true but unprovable sentence is independent, and witnesses incompleteness. -/
theorem true_unprovable_gives_incomplete (S : System) (hS : Sound S) (G : S.Sentence)
    (htrue : S.True_ G) (hunprov : ¬ S.Prov G) : Incomplete S :=
  ⟨G, hunprov, neg_unprovable_of_true S hS G htrue⟩

/-- In a sound system a refutable sentence is false. -/
theorem refutable_is_false (S : System) (hS : Sound S) (s : S.Sentence)
    (href : S.Prov (S.neg s)) : ¬ S.True_ s :=
  (S.neg_truth s).mp (hS _ href)

/-- Sound systems are consistent. -/
theorem sound_consistent (S : System) (hS : Sound S) : Consistent S := by
  intro s ⟨h1, h2⟩
  exact refutable_is_false S hS s h2 (hS s h1)

end TruthVsProvability

#print axioms TruthVsProvability.true_unprovable_gives_incomplete
#print axioms TruthVsProvability.sound_consistent

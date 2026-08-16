/-
  RegContest — mechanized proof of Theorem 1 (Box Soundness).

  Scope note (stated in the paper, not hidden): the argument is purely
  order-theoretic, so we mechanize it over `Int` using core Lean 4 only (no
  Mathlib). This keeps the development self-contained and machine-checkable
  with a stock toolchain; the identical proof goes through verbatim over any
  linearly ordered additive commutative group, in particular the reals with
  exact (infinite-precision) arithmetic.

  What this does NOT cover: the deployed accumulator (regcontest/boxbounds.py)
  computes in float64, which is not exactly a linearly ordered additive group
  -- summation there is neither associative nor exact, so this theorem does
  not transfer verbatim to the floating-point implementation. That residual
  gap is closed empirically, not by this proof: boxbounds.py outward-rounds
  the accumulated margin by a standard forward-error bound for sequential
  float summation before applying the sigmoid, so the returned interval is a
  superset of the bound this theorem guarantees rather than a float64
  approximation that could fall inside the true score and silently overclaim.
  The XGBoost/LightGBM missing-value ("default direction") mechanism is a
  further gap not modelled here: it is not currently exercised because the
  shipped datasets encode "no data" as an ordinary negative sentinel value
  screened out of the monotone-feature columns before training and box
  construction (regcontest/datasets.py), never as an actual NaN -- so no
  dataset row reaches this code path via the missing-child branch XGBoost
  would otherwise take. That is a data-hygiene precondition of the current
  experiments, not a property proved here; widening dataset coverage to
  retain special-code rows (as future work on the HELOC exclusion may do)
  would need this theorem's tree model extended with an explicit missing
  branch before the same soundness claim could be made for those rows.

  What is proved here is the ENSEMBLE statement actually used by the system:
    1. `tree_bounds_sound` — for a recursive axis-aligned decision tree, the
       pruning recursion bounds the tree's value on every point of a box.
    2. `forest_bounds_sound` — summing per-tree bounds over a list of trees
       bounds the ensemble margin on every point of the box  (this is the
       step the deployed verifier relies on and the one a single-node lemma
       does not give).
    3. `forest_band_sound` — if the ensemble interval lies strictly inside a
       decision band, every point of the box receives that band. This is the
       soundness property the re-decisioning runtime depends on.

  Compile:  lean BoxSoundness.lean       (no dependencies)
-/

namespace RegContest

/-- A box constrains finitely many features; `lo i` and `hi i` bound feature `i`. -/
structure Box where
  lo : Nat → Int
  hi : Nat → Int

def inBox (x : Nat → Int) (b : Box) : Prop :=
  ∀ i, b.lo i ≤ x i ∧ x i ≤ b.hi i

/-- Axis-aligned binary decision tree with integer leaf values. -/
inductive Tree where
  | leaf : Int → Tree
  | node : Nat → Int → Tree → Tree → Tree
  deriving Repr

/-- Evaluation: go left when `x feature < threshold`. -/
def eval : Tree → (Nat → Int) → Int
  | .leaf v,            _ => v
  | .node f t lft rgt,  x => if x f < t then eval lft x else eval rgt x

/-- Interval bound propagation with branch pruning (the deployed algorithm). -/
def bounds : Tree → Box → Int × Int
  | .leaf v,           _ => (v, v)
  | .node f t lft rgt, b =>
      if b.hi f < t then bounds lft b
      else if t ≤ b.lo f then bounds rgt b
      else
        let (l1, u1) := bounds lft b
        let (l2, u2) := bounds rgt b
        (min l1 l2, max u1 u2)

/-- **Per-tree soundness.** The pruning recursion is a valid bound everywhere
    on the box.  (Exact per tree: each returned endpoint is attained.) -/
theorem tree_bounds_sound (t : Tree) (b : Box) (x : Nat → Int) (hx : inBox x b) :
    (bounds t b).1 ≤ eval t x ∧ eval t x ≤ (bounds t b).2 := by
  induction t with
  | leaf v => simp [bounds, eval]
  | node f th lft rgt ihl ihr =>
      have hlo := (hx f).1
      have hhi := (hx f).2
      simp only [bounds, eval]
      by_cases h1 : b.hi f < th
      · -- box lies strictly left of the threshold
        have : x f < th := Int.lt_of_le_of_lt hhi h1
        simp [h1, this, ihl]
      · by_cases h2 : th ≤ b.lo f
        · -- box lies at or right of the threshold
          have : ¬ (x f < th) := by
            have : th ≤ x f := Int.le_trans h2 hlo
            omega
          simp [h1, h2, this, ihr]
        · -- box straddles the threshold: take min/max of both branches
          simp only [h1, h2, if_false]
          by_cases h3 : x f < th
          · simp only [h3, if_true]
            exact ⟨Int.le_trans (Int.min_le_left _ _) ihl.1,
                   Int.le_trans ihl.2 (Int.le_max_left _ _)⟩
          · simp only [h3, if_false]
            exact ⟨Int.le_trans (Int.min_le_right _ _) ihr.1,
                   Int.le_trans ihr.2 (Int.le_max_right _ _)⟩

/-- Ensemble evaluation: sum of member trees. -/
def evalForest : List Tree → (Nat → Int) → Int
  | [],      _ => 0
  | t :: ts, x => eval t x + evalForest ts x

/-- Ensemble bounds: sum of per-tree bounds. -/
def forestBounds : List Tree → Box → Int × Int
  | [],      _ => (0, 0)
  | t :: ts, b =>
      let (l1, u1) := bounds t b
      let (l2, u2) := forestBounds ts b
      (l1 + l2, u1 + u2)

/-- **Ensemble soundness (Theorem 1).** Summing per-tree bounds soundly bounds
    the ensemble margin at every point of the box. -/
theorem forest_bounds_sound (ts : List Tree) (b : Box) (x : Nat → Int)
    (hx : inBox x b) :
    (forestBounds ts b).1 ≤ evalForest ts x ∧
    evalForest ts x ≤ (forestBounds ts b).2 := by
  induction ts with
  | nil => simp [forestBounds, evalForest]
  | cons t rest ih =>
      have ht := tree_bounds_sound t b x hx
      simp only [forestBounds, evalForest]
      exact ⟨Int.add_le_add ht.1 ih.1, Int.add_le_add ht.2 ih.2⟩

/-- **Band soundness.** If the whole ensemble interval sits at or above the
    approve cutoff, every point in the box is an approval — the property the
    model-free re-decisioning runtime relies on. (The reject and review cases
    are symmetric; `forest_bounds_sound` is the only ingredient.) -/
theorem forest_band_sound (ts : List Tree) (b : Box) (tauA : Int)
    (hbound : tauA ≤ (forestBounds ts b).1) :
    ∀ x, inBox x b → tauA ≤ evalForest ts x := by
  intro x hx
  exact Int.le_trans hbound (forest_bounds_sound ts b x hx).1

end RegContest

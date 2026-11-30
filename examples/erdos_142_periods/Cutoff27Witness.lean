import Std

namespace Cutoff27Witness

def occupied (x : Int) : Bool :=
  ([0, 1, 3, 4, 9, 10, 12, 13] : List Int).contains (x % 28)

theorem occupied_periodic (x : Int) : occupied (x + 28) = occupied x := by
  unfold occupied
  have eq : (x + 28) % 28 = x % 28 := by omega
  rw [eq]

theorem eight_per_period : ((List.range 28).filter (fun (i : Nat) => occupied (i : Int))).length = 8 := by
  decide

set_option maxRecDepth 10000 in
set_option maxHeartbeats 2000000 in
private theorem residue_check : ∀ a d : Fin 28, 0 < d.val →
    (occupied (a.val : Int) && occupied ((a.val : Int) + (d.val : Int))
      && occupied ((a.val : Int) + 2 * (d.val : Int))) = false := by
  decide

theorem avoids (x d : Int) (positive : 1 ≤ d) (bounded : d ≤ 27) :
    (occupied x && occupied (x + d) && occupied (x + 2*d)) = false := by
  have hx : ((x % 28).toNat : Int) = x % 28 := Int.toNat_of_nonneg (by omega)
  have hd : (d.toNat : Int) = d := Int.toNat_of_nonneg (by omega)
  let a : Fin 28 := ⟨(x % 28).toNat, by omega⟩
  let e : Fin 28 := ⟨d.toNat, by omega⟩
  have ha : (a.val : Int) = x % 28 := hx
  have he : (e.val : Int) = d := hd
  have h := residue_check a e (by dsimp [e]; omega)
  rw [ha, he] at h
  unfold occupied at h ⊢
  have h0 : (x % 28) % 28 = x % 28 := by omega
  have h1 : (x % 28 + d) % 28 = (x + d) % 28 := by omega
  have h2 : (x % 28 + 2*d) % 28 = (x + 2*d) % 28 := by omega
  simpa only [h0, h1, h2] using h

#print axioms occupied_periodic
#print axioms eight_per_period
#print axioms avoids

end Cutoff27Witness

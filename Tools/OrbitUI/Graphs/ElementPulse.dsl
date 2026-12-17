(event `self.ReceiveBeginPlay`
  (`self.SetLifeSpan` 0.40))

(event `Paint`
  (params (Rune :type Integer) (Diameter :type "Float (double-precision)"))
  (set `self.Kind` Rune)
  (set `self.Reach` Diameter)
  (bind shade (select `int` Rune :`0` (1 1 1) :`1` (0.53 0.13 1) :`2` (1 0.13 0.02)
    :`3` (0.03 0.58 1) :`4` (1 0.60 0.05) :`5` (0.01 1 0.53)))
  (`MeshComponent.SetVectorParameterValueOnMaterials` (`self.Halo`) "RuneTint" shade))

(event `self.ReceiveTick`
  (bind t (`KismetMathLibrary.FClamp` (/ (`self.GetGameTimeSinceCreation`) 0.4) 0.0 1.0))
  (bind radius (* (* (`self.Reach`) 0.01) (+ 0.38 (* 0.62 t))))
  (`self.SetActorScale3D` (`KismetMathLibrary.MakeVector` radius radius 1.0))
  (`MeshComponent.SetScalarParameterValueOnMaterials` (`self.Halo`) "Fade" (* (- 1.0 t) (`KismetMathLibrary.SelectFloat` 0.63 1.0 (> (`self.Reach`) 400.0)))))

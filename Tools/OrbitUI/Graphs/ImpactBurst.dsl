(event `self.ReceiveBeginPlay`
  (`self.SetLifeSpan` 0.32))

(event `self.ReceiveTick`
  (params (DeltaSeconds))
  (bind progress (`KismetMathLibrary.FClamp` (/ (`self.GetGameTimeSinceCreation`) 0.32) 0.0 1.0))
  (bind extent (+ 0.38 (* 1.97 progress)))
  (`SceneComponent.SetRelativeScale3D` (`self.Burst`) (`KismetMathLibrary.MakeVector` extent extent 1.0))
  (`MeshComponent.SetScalarParameterValueOnMaterials` (`self.Burst`) "Fade" (- 1.0 progress)))

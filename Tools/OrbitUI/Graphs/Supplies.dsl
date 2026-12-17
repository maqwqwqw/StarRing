(event `TimeSupplies`
  (params (Step :type "Float (double-precision)"))
  (if (`self.CombatReady`)
    (set `self.SurgeLeft` (`KismetMathLibrary.FMax` 0.0 (- (`self.SurgeLeft`) Step)))
    (set `self.TurboLeft` (`KismetMathLibrary.FMax` 0.0 (- (`self.TurboLeft`) Step)))
    (set `self.EchoLeft` (`KismetMathLibrary.FMax` 0.0 (- (`self.EchoLeft`) Step))))
  (set `self.SupplyNotice` (`KismetMathLibrary.FMax` 0.0 (- (`self.SupplyNotice`) Step))))

(event `GrantSupply`
  (params (Kind :type Integer) (Amount :type Integer))
  (if (and (> (`self.Health`) 0.0) (not (`self.RunFinished`)))
    (if (== Kind 0)
      (set `self.Coins` (+ (`self.Coins`) Amount))
      (else
        (set `self.SupplyCount` (+ 1 (`self.SupplyCount`)))
        (if (== Kind 1) (set `self.Shield` (`KismetMathLibrary.FMin` 35.0 (+ (`self.Shield`) 20.0))))
        (if (== Kind 2) (set `self.SurgeLeft` 8.0))
        (if (== Kind 3) (set `self.Health` (`KismetMathLibrary.FMin` 100.0 (+ (`self.Health`) 25.0))))
        (if (== Kind 4) (set `self.TurboLeft` 10.0))
        (if (and (== Kind 5) (not (`self.Sweeping`))) (`self.SweepField` true))
        (if (== Kind 6)
          (bind hostile (`GameplayStatics.GetAllActorsOfClass` "/Game/Blueprints/BP_EnemyShot.BP_EnemyShot_C"))
          (for shot hostile (`Actor.K2_DestroyActor` shot)))
        (if (== Kind 7) (set `self.EchoLeft` 10.0))
        (set `self.SupplyKind` Kind)
        (set `self.SupplyNotice` 1.5)
        (if (not (`self.Sweeping`))
          (bind fx (`|SpawnActorFromClass`
            :`Class` "/Game/Blueprints/BP_ElementPulse.BP_ElementPulse_C"
            :`SpawnTransform` (`KismetMathLibrary.MakeTransform` (`self.K2_GetActorLocation`) (`KismetMathLibrary.MakeRotator` 0.0 0.0 0.0))
            :`CollisionHandlingOverride` "AlwaysSpawn"))
          (`/Game/Blueprints/BP_ElementPulse.Paint` fx
            (select `int` Kind :`0` 4 :`1` 3 :`2` 2 :`3` 5 :`4` 4 :`5` 1 :`6` 3 :`7` 1)
            (`KismetMathLibrary.SelectFloat` 1600.0 320.0 (== Kind 6))))))))

(event `SweepField`
  (params (Salvage :type Boolean))
  (set `self.Sweeping` true)
  (bind items (`GameplayStatics.GetAllActorsOfClass` "/Game/Blueprints/BP_FieldPickup.BP_FieldPickup_C"))
  (for item items
    (if (and (`KismetSystemLibrary.IsValid` item) (not (`/Game/Blueprints/BP_FieldPickup.Taken` item))
             (or (not Salvage) (`self.CombatReady`) (== (`/Game/Blueprints/BP_FieldPickup.Kind` item) 0)))
      (set `/Game/Blueprints/BP_FieldPickup.Taken` item true)
      (if Salvage (`self.GrantSupply` (`/Game/Blueprints/BP_FieldPickup.Kind` item) (`/Game/Blueprints/BP_FieldPickup.Value` item)))
      (`Actor.K2_DestroyActor` item)))
  (set `self.Sweeping` false))

(event `ReleaseCargo`
  (params (Place :type "Vector Structure") (Money :type Integer) (Rare :type Boolean))
  (if (== (`self.Sector`) 0)
    (set `self.Coins` (+ (`self.Coins`) Money))
    (else
      (if (== (`self.Sector`) 4)
        (set `self.Coins` (+ (`self.Coins`) Money))
        (else (`self.Scatter` Place 0 Money)))
      (set `self.SupplyIndex` (+ (`self.SupplyIndex`) 1))
      (bind interval (`KismetMathLibrary.SelectInt` (`KismetMathLibrary.Max` 5 (/ (+ (`self.WaveQuota`) 3) 4)) 5 (== (`self.Sector`) 4)))
      (bind index (`KismetMathLibrary.SelectInt` (- (`self.EndlessKills`) (`self.WaveStartKills`)) (`self.SupplyIndex`) (== (`self.Sector`) 4)))
      (if (or Rare (== (mod index interval) 1))
        (set `self.SupplyRoll` (`KismetMathLibrary.RandomIntegerInRange` 1 7))
        (if (or (== (`self.SupplyIndex`) 1) (and (== (`self.SupplyRoll`) 7) (== (`self.MainRune`) 0)))
          (set `self.SupplyRoll` 4))
        (if (and (== (`self.SupplyRoll`) 3) (>= (`self.Health`) 100.0))
          (set `self.SupplyRoll` (`KismetMathLibrary.SelectInt` 1 2 (< (`self.Shield`) 35.0))))
        (if (and (== (`self.SupplyRoll`) 1) (>= (`self.Shield`) 35.0))
          (set `self.SupplyRoll` (`KismetMathLibrary.SelectInt` 3 4 (< (`self.Health`) 100.0))))
        (`self.Scatter` Place (`self.SupplyRoll`) 0)))))

(event `Scatter`
  (params (Place :type "Vector Structure") (Kind :type Integer) (Amount :type Integer))
  (bind item (`|SpawnActorFromClass`
    :`Class` "/Game/Blueprints/BP_FieldPickup.BP_FieldPickup_C"
    :`SpawnTransform` (`KismetMathLibrary.MakeTransform` Place (`KismetMathLibrary.MakeRotator` 0.0 0.0 0.0))
    :`Owner` self :`CollisionHandlingOverride` "AlwaysSpawn"))
  (set `/Game/Blueprints/BP_FieldPickup.Kind` item Kind)
  (set `/Game/Blueprints/BP_FieldPickup.Value` item Amount)
  (`/Game/Blueprints/BP_FieldPickup.Present` item)
  (if (== Kind 0) (`Actor.SetActorScale3D` item (0.58 0.58 0.58))))

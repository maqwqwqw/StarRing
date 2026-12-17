(event `self.ReceiveBeginPlay`
  (`self.SetActorHiddenInGame` true)
  (`self.SelectWeapon` 1)
  (`self.OpenPilot`)
  (bind camera (`GameplayStatics.GetActorOfClass` "/Script/Engine.CameraActor"))
  (if (`KismetSystemLibrary.IsValid` camera)
    (`PlayerController.SetViewTargetWithBlend` :`self` (`GameplayStatics.GetPlayerController` 0) :`NewViewTarget` camera)))

(event `LaunchFlight`
  (if (and (not (`self.InBattle`)) (== (`self.ProfilePanel`) 0))
  (set `self.InBattle` true)
  (`self.SetActorHiddenInGame` false)
  (bind left (`|SpawnActorFromClass`
    :`Class` "/Game/Blueprints/BP_Wingman.BP_Wingman_C"
    :`SpawnTransform` (`KismetMathLibrary.MakeTransform` (+ (`self.K2_GetActorLocation`) (-47 -117 0)) (`KismetMathLibrary.MakeRotator` 0.0 0.0 0.0))
    :`CollisionHandlingOverride` "AlwaysSpawn"))
  (`/Game/Blueprints/BP_Wingman.SetFormationOffset` left -117.0)
  (bind right (`|SpawnActorFromClass`
    :`Class` "/Game/Blueprints/BP_Wingman.BP_Wingman_C"
    :`SpawnTransform` (`KismetMathLibrary.MakeTransform` (+ (`self.K2_GetActorLocation`) (-47 117 0)) (`KismetMathLibrary.MakeRotator` 0.0 0.0 0.0))
    :`CollisionHandlingOverride` "AlwaysSpawn"))
  (`/Game/Blueprints/BP_Wingman.SetFormationOffset` right 117.0)))

(event `self.ReceiveTick`
  (params (DeltaSeconds))
  (if (and (`self.InBattle`) (> (`self.Health`) 0.0)
           (not (`self.RewardPending`)) (not (`self.RunFinished`)))
    (`self.TimeSupplies` DeltaSeconds)
    (if (`self.CombatReady`)
      (set `self.FlightTime` (+ (`self.FlightTime`) DeltaSeconds)))
    (if (and (== (`self.Nuclei`) 5) (`self.CombatReady`)) (`self.Resonate` DeltaSeconds))
    (bind current (`self.K2_GetActorLocation`))
    (bind input (`KismetMathLibrary.MakeVector` (`self.MoveForward`) (`self.MoveRight`) 0.0))
    (bind direction (`KismetMathLibrary.Normal` input))
    (bind proposed (+ current (* direction (* 610.0 DeltaSeconds))))
    (bind (proposed_x proposed_y proposed_z) (`KismetMathLibrary.BreakVector` proposed))
    (bind limit (- 390.0 (`self.Inset`)))
    (bind next (`KismetMathLibrary.MakeVector`
      (`KismetMathLibrary.FClamp` proposed_x -720.0 695.0)
      (`KismetMathLibrary.FClamp` proposed_y (- 0.0 limit) limit) 0.0))
    (`self.K2_SetActorLocation` next)
    (`self.K2_SetActorRotation` (`KismetMathLibrary.RInterpTo` (`self.K2_GetActorRotation`)
       (`KismetMathLibrary.MakeRotator` 0.0 0.0 (* 6.0 (`self.MoveRight`))) DeltaSeconds 10.0))
    (bind now (`GameplayStatics.GetTimeSeconds`))
    (if (>= now (`self.NextFire`))
      (bind baseDelay (`KismetMathLibrary.SelectFloat` 1.0
        (`KismetMathLibrary.SelectFloat` 0.16666667 0.25 (== (`self.Weapon`) 2)) (== (`self.Weapon`) 3)))
      (bind speed (+ (+ 1.0 (select `int` (`self.MainHaste`) :`0` 0.0 :`1` 0.06 :`2` 0.11 :`3` 0.15 :`4` 0.18 :`5` 0.2)) (* 0.08 (`KismetMathLibrary.Conv_IntToDouble` (`self.MainRate`)))))
      (set `self.NextFire` (+ now (/ baseDelay (* speed (`KismetMathLibrary.SelectFloat` 1.35 1.0 (> (`self.TurboLeft`) 0.0))))))
      (`self.FireOnce`))))

(event `FireOnce`
  (bind burst (`KismetMathLibrary.SelectFloat` 1.5 1.0 (or (> (`self.SurgeLeft`) 0.0) (< (`GameplayStatics.GetTimeSeconds`) (`self.BurstUntil`)))))
  (bind baseDamage (`KismetMathLibrary.SelectFloat` 60.0 (`KismetMathLibrary.SelectFloat` 10.0 15.0 (== (`self.Weapon`) 2)) (== (`self.Weapon`) 3)))
  (bind power (+ 1.0 (* 0.1 (`KismetMathLibrary.Conv_IntToDouble` (+ (`self.MainPower`) (`self.MainPlus`))))))
  (bind hit (* baseDamage (* burst power)))
  (bind form (`self.MainForm`))
  (if (and (== (`self.Weapon`) 2) (> form 0))
    (`self.MainBolt` 0.0 0.0 (* 6.0 hit) false)
    (if (== form 2)
      (`self.MainBolt` -6.0 -12.0 (* 3.0 hit) false)
      (`self.MainBolt` 6.0 12.0 (* 3.0 hit) false))
    (else
      (for lane (range (+ 1 (`self.MainCount`)))
        (bind offset (* 43.0 (- (`KismetMathLibrary.Conv_IntToDouble` lane) (* 0.5 (`KismetMathLibrary.Conv_IntToDouble` (`self.MainCount`))))))
        (`self.MainBolt` offset 0.0 hit (and (== lane 2) (== form 2) (== (`self.Weapon`) 3))))
      (if (and (== (`self.Weapon`) 1) (> form 0))
        (for n (range 4)
          (bind arc (* 10.0 (- (`KismetMathLibrary.Conv_IntToDouble` n) 1.5)))
          (`self.MainBolt` (* 4.0 arc) arc hit false))
        (if (== form 2)
          (for n (range 8)
            (`self.MainBolt` 0.0 (+ 40.0 (* 40.0 (`KismetMathLibrary.Conv_IntToDouble` n))) hit false)))))))

(event `MainBolt`
  (params (Shift :type "Float (double-precision)") (Angle :type "Float (double-precision)") (Impact :type "Float (double-precision)") (Split :type Boolean))
  (bind origin (+ (`self.K2_GetActorLocation`) (`KismetMathLibrary.MakeVector` 40.0 Shift 0.0)))
  (bind shot (`|SpawnActorFromClass`
    :`Class` "/Game/Blueprints/BP_PlayerShot.BP_PlayerShot_C"
    :`SpawnTransform` (`KismetMathLibrary.MakeTransform` origin (`KismetMathLibrary.MakeRotator` 0.0 0.0 Angle))
    :`Owner` self :`CollisionHandlingOverride` "AlwaysSpawn"))
  (set `/Game/Blueprints/BP_PlayerShot.BeamOffset` shot Shift)
  (set `/Game/Blueprints/BP_PlayerShot.BeamPeriod` shot (`KismetMathLibrary.FMax` 0.04 (- (`self.NextFire`) (`GameplayStatics.GetTimeSeconds`))))
  (set `/Game/Blueprints/BP_PlayerShot.ShotType` shot (`self.Weapon`))
  (set `/Game/Blueprints/BP_PlayerShot.Form` shot (`self.MainForm`))
  (set `/Game/Blueprints/BP_PlayerShot.SplitReady` shot Split)
  (set `/Game/Blueprints/BP_PlayerShot.Damage` shot Impact)
  (`/Game/Blueprints/BP_PlayerShot.ConfigureShot` shot))

(event `Key|Four`
  (:`Pressed` (`self.SetWingWeapon` 1)))

(event `Key|Five`
  (:`Pressed` (`self.SetWingWeapon` 2)))

(event `Key|Six`
  (:`Pressed` (`self.SetWingWeapon` 3)))

(event `SetWingWeapon`
  (params (Index :type Integer))
  (if (and (not (`self.InBattle`)) (== (`self.ProfilePanel`) 0))
    (set `self.WingWeapon` (`KismetMathLibrary.Clamp` Index 1 3))
    (elif (> (`self.NavMenu`) 0) (`self.TravelPick` (+ Index 3))
      (elif (> (`self.ElementStage`) 0) (`self.ForgeInput` (+ Index 3))))))

(event `Key|Q`
  (:`Pressed`
    (if (> (`self.ProfilePanel`) 0)
      (`self.SetPanel` (+ 1 (mod (+ (`self.ProfilePanel`) 3) 5)))
      (else (`self.ShowUpgrades` (+ 1 (mod (+ (`self.UpgradePage`) 1) 3)))))))

(event `Key|E`
  (:`Pressed`
    (if (> (`self.ProfilePanel`) 0)
      (`self.SetPanel` (+ 1 (mod (+ (`self.ProfilePanel`) 0) 5)))
      (else (`self.ShowUpgrades` (+ 1 (mod (`self.UpgradePage`) 3)))))))

(event `ShowUpgrades`
  (params (Page :type Integer))
  (if (and (`self.RewardPending`) (== (`self.NavMenu`) 0) (== (`self.Sector`) 0) (== (`self.ElementStage`) 0) (== (`self.RewardChoice`) 0))
    (set `self.UpgradePage` (`KismetMathLibrary.Clamp` Page 1 3))))

(event `SelectWeapon`
  (params (WeaponIndex :type Integer))
  (if (not (`self.InBattle`))
    (if (== (`self.ProfilePanel`) 0)
      (set `self.Weapon` (`KismetMathLibrary.Clamp` WeaponIndex 1 3))
      (else (`self.ChooseSkin` WeaponIndex)))
    (elif (and (`self.RewardPending`) (== (`self.RewardChoice`) 0))
      (if (> (`self.NavMenu`) 0)
        (`self.TravelPick` WeaponIndex)
        (elif (== (`self.ElementStage`) 0)
        (set `self.RewardChoice` (`KismetMathLibrary.Clamp` WeaponIndex 1 3))
        (else (`self.ForgeInput` WeaponIndex)))))))

(event `Key|Enter`
  (:`Pressed`
    (if (`self.InBattle`)
      (if (> (`self.NavMenu`) 0) (`self.TravelPick` 7) (else (`self.AutoSpend`)))
      (elif (> (`self.ProfilePanel`) 0) (`self.SetPanel` 0)
        (else (`self.LaunchFlight`))))))

(event `ForgeInput`
  (params (Pick :type Integer))
  (if (and (< (`self.Sector`) 4) (`self.RewardPending`) (>= Pick 1) (<= Pick 5))
    (if (== (`self.ElementStage`) 1)
      (set `self.MainRune` Pick)
      (set `self.ElementStage` 3)
      (elif (== (`self.ElementStage`) 2)
        (set `self.WingRune` Pick)
        (set `self.ElementStage` 3)
        (elif (== (`self.ElementStage`) 3)
          (if (== Pick 5)
            (`self.BuyPoint`)
            (else (`self.SpendPoint` Pick))))))))

(event `BuyPoint`
  (bind used (+ (+ (`self.MainA`) (`self.MainB`)) (+ (`self.WingA`) (`self.WingB`))))
  (bind limit (`KismetMathLibrary.SelectInt` 20 10 (> (`self.WingRune`) 0)))
  (if (and (== (`self.Sector`) 0) (== (`self.ElementStage`) 3) (>= (`self.Coins`) 50) (< (+ used (`self.RunePoints`)) limit))
    (set `self.Coins` (- (`self.Coins`) 50))
    (set `self.RunePoints` (+ (`self.RunePoints`) 1))))

(event `SpendPoint`
  (params (Pick :type Integer))
  (if (and (== (`self.ElementStage`) 3) (> (`self.RunePoints`) 0)
           (or (!= (`self.NodeType`) 1) (<= Pick 2))
           (or (!= (`self.NodeType`) 2) (>= Pick 3)))
    (if (and (== Pick 1) (< (`self.MainA`) 5) (> (`self.MainRune`) 0))
      (set `self.MainA` (+ (`self.MainA`) 1))
      (`self.FinishPoint`))
    (if (and (== Pick 2) (< (`self.MainB`) 5) (> (`self.MainRune`) 0))
      (set `self.MainB` (+ (`self.MainB`) 1))
      (`self.FinishPoint`))
    (if (and (== Pick 3) (< (`self.WingA`) 5) (> (`self.WingRune`) 0))
      (set `self.WingA` (+ (`self.WingA`) 1))
      (`self.FinishPoint`))
    (if (and (== Pick 4) (< (`self.WingB`) 5) (> (`self.WingRune`) 0))
      (set `self.WingB` (+ (`self.WingB`) 1))
      (`self.FinishPoint`))))

(event `AutoSpend`
  (if (== (`self.ElementStage`) 3)
    (for i (range 20)
      (if (== (`self.ElementStage`) 3)
        (if (and (!= (`self.NodeType`) 2) (> (`self.MainRune`) 0) (not (`self.MainEvolved`)))
          (`self.SpendPoint` (`KismetMathLibrary.SelectInt` 1 2 (<= (`self.MainA`) (`self.MainB`))))
          (else (`self.SpendPoint` (`KismetMathLibrary.SelectInt` 3 4 (<= (`self.WingA`) (`self.WingB`))))))
        (else (break))))))

(event `FinishPoint`
  (set `self.RunePoints` (- (`self.RunePoints`) 1))
  (if (and (== (`self.MainA`) 5) (== (`self.MainB`) 5) (not (`self.MainEvolved`)))
    (set `self.MainEvolved` true)
    (`self.Condense` (`self.MainRune`) 0.0))
  (if (and (== (`self.WingA`) 5) (== (`self.WingB`) 5) (not (`self.WingEvolved`)))
    (set `self.WingEvolved` true)
    (`self.Condense` (`self.WingRune`) 3.1415926))
  (if (or (<= (`self.RunePoints`) 0)
          (and (or (== (`self.NodeType`) 2) (`self.MainEvolved`) (== (`self.MainRune`) 0))
               (or (== (`self.NodeType`) 1) (`self.WingEvolved`) (== (`self.WingRune`) 0))))
    (set `self.RunePoints` 0)
    (set `self.ElementStage` 4)))

(event `Condense`
  (params (Rune :type Integer) (Phase :type "Float (double-precision)"))
  (set `self.EvolveKind` Rune)
  (set `self.EvolveUntil` -1.0)
  (bind stone (`|SpawnActorFromClass`
    :`Class` "/Game/Blueprints/BP_ElementStone.BP_ElementStone_C"
    :`SpawnTransform` (`KismetMathLibrary.MakeTransform` (`self.K2_GetActorLocation`) (`KismetMathLibrary.MakeRotator` 0.0 0.0 0.0))
    :`Owner` self :`CollisionHandlingOverride` "AlwaysSpawn"))
  (set `/Game/Blueprints/BP_ElementStone.Kind` stone Rune)
  (set `/Game/Blueprints/BP_ElementStone.WingStone` stone (> Phase 1.0))
  (set `/Game/Blueprints/BP_ElementStone.PhaseOffset` stone Phase)
  (`self.RecordRune` Rune 1)
  (if (== (`self.Sector`) 4) (`self.ArrangeOrbit`))
  (`self.LogRune` Rune 1))

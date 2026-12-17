(event `self.ReceiveTick`
  (bind player (cast `/Game/Blueprints/BP_PlayerAircraft` (`GameplayStatics.GetPlayerPawn` 0)))
  (if (and (`/Game/Blueprints/BP_PlayerAircraft.InBattle` player)
           (not (`/Game/Blueprints/BP_PlayerAircraft.RunFinished` player)))
    (if (<= (`/Game/Blueprints/BP_PlayerAircraft.Health` player) 0.0)
      (set `/Game/Blueprints/BP_PlayerAircraft.RunFinished` player true)
      (`/Game/Blueprints/BP_PlayerAircraft.Checkpoint` player)
      (bind enemies (`GameplayStatics.GetAllActorsOfClass` "/Game/Blueprints/BP_EnemyAircraft.BP_EnemyAircraft_C"))
      (for enemy enemies
        (`Actor.SetActorTickEnabled` :`self` enemy :`bEnabled` false))
      (`self.HaltFire`)
      (set `/Game/Blueprints/BP_PlayerAircraft.Inset` player 0.0)
      (`/Game/Blueprints/BP_PlayerAircraft.SweepField` player false)
      (bind cues (`GameplayStatics.GetAllActorsOfClass` "/Game/Blueprints/BP_FieldCue.BP_FieldCue_C"))
      (for cue cues (`Actor.K2_DestroyActor` cue))
      (elif (`/Game/Blueprints/BP_PlayerAircraft.RewardPending` player)
        (if (> (`/Game/Blueprints/BP_PlayerAircraft.Sector` player) 0)
          (`self.AdvanceTravel` player)
          (else
        (bind choice (`/Game/Blueprints/BP_PlayerAircraft.RewardChoice` player))
        (if (> choice 0)
          (`self.ApplyReward` player choice)
          (set `/Game/Blueprints/BP_PlayerAircraft.RewardChoice` player 0)
          (set `/Game/Blueprints/BP_PlayerAircraft.RunePoints` player
            (+ 3 (`/Game/Blueprints/BP_PlayerAircraft.RunePoints` player)))
          (set `/Game/Blueprints/BP_PlayerAircraft.ElementStage` player
            (`KismetMathLibrary.Min` 3 (`self.WaveNumber`)))
          (if (and (`/Game/Blueprints/BP_PlayerAircraft.MainEvolved` player)
                   (`/Game/Blueprints/BP_PlayerAircraft.WingEvolved` player))
            (set `/Game/Blueprints/BP_PlayerAircraft.RunePoints` player 0)
            (set `/Game/Blueprints/BP_PlayerAircraft.ElementStage` player 4)))
        (if (== (`/Game/Blueprints/BP_PlayerAircraft.ElementStage` player) 4)
          (set `/Game/Blueprints/BP_PlayerAircraft.ElementStage` player 0)
          (set `/Game/Blueprints/BP_PlayerAircraft.RewardPending` player false)
          (if (< (`/Game/Blueprints/BP_PlayerAircraft.EvolveUntil` player) 0.0)
            (set `/Game/Blueprints/BP_PlayerAircraft.EvolveUntil` player (+ (`GameplayStatics.GetTimeSeconds`) 1.27)))
          (set `self.NextWaveAt` (+ (`GameplayStatics.GetTimeSeconds`) 1.3))
          (`self.SetWingFire` true))))
        (else (`self.AdvanceWave` player))))))

(event `ApplyReward`
  (params (Player :type "/Game/Blueprints/BP_PlayerAircraft Object Reference") (Choice :type Integer))
  (if (== (`/Game/Blueprints/BP_PlayerAircraft.UpgradePage` Player) 1)
    (if (== Choice 1)
      (set `/Game/Blueprints/BP_PlayerAircraft.MainPower` Player
        (`KismetMathLibrary.Clamp` (+ 1 (`/Game/Blueprints/BP_PlayerAircraft.MainPower` Player)) 0 5)))
    (if (== Choice 2)
      (set `/Game/Blueprints/BP_PlayerAircraft.MainRate` Player
        (`KismetMathLibrary.Clamp` (+ 1 (`/Game/Blueprints/BP_PlayerAircraft.MainRate` Player)) 0 5)))
    (if (== Choice 3)
      (set `/Game/Blueprints/BP_PlayerAircraft.MainCount` Player
        (`KismetMathLibrary.Clamp` (+ 1 (`/Game/Blueprints/BP_PlayerAircraft.MainCount` Player)) 0 5))))
  (if (== (`/Game/Blueprints/BP_PlayerAircraft.UpgradePage` Player) 2)
    (if (== Choice 1)
      (set `/Game/Blueprints/BP_PlayerAircraft.WingPower` Player
        (`KismetMathLibrary.Clamp` (+ 1 (`/Game/Blueprints/BP_PlayerAircraft.WingPower` Player)) 0 5)))
    (if (== Choice 2)
      (set `/Game/Blueprints/BP_PlayerAircraft.WingRate` Player
        (`KismetMathLibrary.Clamp` (+ 1 (`/Game/Blueprints/BP_PlayerAircraft.WingRate` Player)) 0 5)))
    (if (== Choice 3)
      (set `/Game/Blueprints/BP_PlayerAircraft.WingCount` Player
        (`KismetMathLibrary.Clamp` (+ 1 (`/Game/Blueprints/BP_PlayerAircraft.WingCount` Player)) 0 5))))
  (if (== (`/Game/Blueprints/BP_PlayerAircraft.UpgradePage` Player) 3)
    (if (== Choice 1)
      (set `/Game/Blueprints/BP_PlayerAircraft.BurstUntil` Player -1.0)
      (elif (== Choice 2)
        (set `/Game/Blueprints/BP_PlayerAircraft.Health` Player
          (`KismetMathLibrary.FMin` 100.0 (+ (`/Game/Blueprints/BP_PlayerAircraft.Health` Player) 35.0)))
        (set `/Game/Blueprints/BP_PlayerAircraft.Shield` Player
          (`KismetMathLibrary.FMin` 35.0 (+ (`/Game/Blueprints/BP_PlayerAircraft.Shield` Player) 20.0)))
        (else
          (set `/Game/Blueprints/BP_PlayerAircraft.RunePoints` Player (+ 1 (`/Game/Blueprints/BP_PlayerAircraft.RunePoints` Player))))))))

(event `AdvanceWave`
  (params (Player :type "/Game/Blueprints/BP_PlayerAircraft Object Reference"))
  (bind foes (`GameplayStatics.GetAllActorsOfClass` "/Game/Blueprints/BP_EnemyAircraft.BP_EnemyAircraft_C"))
  (bind remaining (`KismetArrayLibrary.Array_Length` foes))
  (set `self.Kills` (`/Game/Blueprints/BP_PlayerAircraft.FlightKills` Player))
  (set `/Game/Blueprints/BP_PlayerAircraft.MissedComets` Player 0)
  (set `self.EnemyCount` (+ remaining (`self.Reserve`)))
  (if (> (`self.SpecialKind`) 0)
    (set `self.SpecialKind` 0)
    (for survivor foes
      (if (> (`/Game/Blueprints/BP_EnemyAircraft.Tactic` survivor) 0)
        (set `self.SpecialKind` (`/Game/Blueprints/BP_EnemyAircraft.Tactic` survivor))
        (break))))
  (if (== (`self.WaveNumber`) 6)
    (set `self.BossHealth` 0.0)
    (set `self.BossWard` 0.0)
    (for foe foes
      (if (`/Game/Blueprints/BP_EnemyAircraft.IsBoss` foe)
        (set `self.BossHealth` (+ (`self.BossHealth`) (`/Game/Blueprints/BP_EnemyAircraft.Health` foe)))
        (set `self.BossWard` (+ (`self.BossWard`) (`/Game/Blueprints/BP_EnemyAircraft.Ward` foe)))
        (set `self.SovereignPhase` (`/Game/Blueprints/BP_EnemyAircraft.CrownPhase` foe))
        (set `self.SovereignRune` (`/Game/Blueprints/BP_EnemyAircraft.Attune` foe))
        (if (`/Game/Blueprints/BP_EnemyAircraft.TwinRage` foe) (set `self.BossRage` true))))
    (`self.Tighten` Player))
  (if (== remaining 0)
    (if (> (`self.Reserve`) 0)
      (`self.StreamFleet` Player)
      (else
        (bind now (`GameplayStatics.GetTimeSeconds`))
        (if (== (`self.NextWaveAt`) 0.0)
          (set `self.NextWaveAt` (+ now 1.0)))
        (if (< (`self.NextWaveAt`) 0.0)
          (set `self.ClearCount` (`self.WaveNumber`))
          (if (== (`self.WaveNumber`) 6)
            (if (== (`/Game/Blueprints/BP_PlayerAircraft.Sector` Player) 0)
              (set `/Game/Blueprints/BP_PlayerAircraft.DrillMedal` Player 1))
            (if (== (`/Game/Blueprints/BP_PlayerAircraft.Sector` Player) 3)
              (set `/Game/Blueprints/BP_PlayerAircraft.VoyageMedal` Player 1)))
          (`/Game/Blueprints/BP_PlayerAircraft.Checkpoint` Player)
          (`self.HaltFire`)
          (set `/Game/Blueprints/BP_PlayerAircraft.CombatReady` Player false)
          (if (and (> (`/Game/Blueprints/BP_PlayerAircraft.Sector` Player) 0) (== (`self.PacksLeft`) 0))
            (`/Game/Blueprints/BP_PlayerAircraft.SweepField` Player true))
          (if (> (`/Game/Blueprints/BP_PlayerAircraft.Sector` Player) 0)
            (`self.FinishPack` Player)
            (else
          (set `/Game/Blueprints/BP_PlayerAircraft.BurstUntil` Player 0.0)
          (if (>= (`self.WaveNumber`) 6)
            (set `self.LevelClear` true)
            (set `/Game/Blueprints/BP_PlayerAircraft.RunFinished` Player true)
            (else
              (set `/Game/Blueprints/BP_PlayerAircraft.RewardChoice` Player 0)
              (set `/Game/Blueprints/BP_PlayerAircraft.RewardPending` Player true)))))
          (elif (>= now (`self.NextWaveAt`))
            (set `self.WaveNumber` (+ (`self.WaveNumber`) 1))
            (set `self.NextWaveAt` -1.0)
            (if (< (`/Game/Blueprints/BP_PlayerAircraft.BurstUntil` Player) 0.0)
              (set `/Game/Blueprints/BP_PlayerAircraft.BurstUntil` Player (+ now 8.0)))
            (set `/Game/Blueprints/BP_PlayerAircraft.FlightWaves` Player (+ 1 (`/Game/Blueprints/BP_PlayerAircraft.FlightWaves` Player)))
            (set `/Game/Blueprints/BP_PlayerAircraft.CombatReady` Player true)
            (if (== (`/Game/Blueprints/BP_PlayerAircraft.Sector` Player) 4)
              (set `self.Reserve` (`/Game/Blueprints/BP_PlayerAircraft.WaveQuota` Player))
              (`self.StreamFleet` Player)
              (else
                (`self.SpawnWave`)
                (if (> (`/Game/Blueprints/BP_PlayerAircraft.Sector` Player) 0) (`self.BuildFleet` Player))
                (if (== (`self.WaveNumber`) 6) (`/Game/Blueprints/BP_PlayerAircraft.PlayCue` Player 2))))))))))

(event `SetWingFire`
  (params (Enabled :type Boolean))
  (bind wings (`GameplayStatics.GetAllActorsOfClass` "/Game/Blueprints/BP_Wingman.BP_Wingman_C"))
  (for wing wings
    (set `/Game/Blueprints/BP_Wingman.FireEnabled` wing Enabled)))

(event `HaltFire`
  (`self.SetWingFire` false)
  (bind hostile (`GameplayStatics.GetAllActorsOfClass` "/Game/Blueprints/BP_EnemyShot.BP_EnemyShot_C"))
  (for shot hostile
    (`Actor.K2_DestroyActor` shot))
  (bind allied (`GameplayStatics.GetAllActorsOfClass` "/Game/Blueprints/BP_PlayerShot.BP_PlayerShot_C"))
  (for shot allied
    (`Actor.K2_DestroyActor` shot)))

(event `SpawnWave`
  (if (== (`self.WaveNumber`) 6)
    (set `self.EnemyCount` 3)
    (bind flagship (`|SpawnActorFromClass`
      :`Class` "/Game/Blueprints/BP_EnemyAircraft.BP_EnemyAircraft_C"
      :`SpawnTransform` (`KismetMathLibrary.MakeTransform` (675 0 0) (`KismetMathLibrary.MakeRotator` 0.0 0.0 0.0))
      :`CollisionHandlingOverride` "AlwaysSpawn"))
    (`/Game/Blueprints/BP_EnemyAircraft.ConfigureBoss` flagship)
    (set `self.BossMaxHealth` (`/Game/Blueprints/BP_EnemyAircraft.BossMaxHealth` flagship))
    (set `self.BossHealth` (`self.BossMaxHealth`))
    (for side (range 2)
      (bind escort (`|SpawnActorFromClass`
        :`Class` "/Game/Blueprints/BP_EnemyAircraft.BP_EnemyAircraft_C"
        :`SpawnTransform` (`KismetMathLibrary.MakeTransform`
          (`KismetMathLibrary.MakeVector` 710.0 (+ -270.0 (* 540.0 side)) 0.0)
          (`KismetMathLibrary.MakeRotator` 0.0 0.0 0.0))
        :`CollisionHandlingOverride` "AlwaysSpawn"))
      (set `/Game/Blueprints/BP_EnemyAircraft.Health` escort 115.0))
    (else
      (bind wave (`self.WaveNumber`))
      (bind count (select `int` wave :`0` 3 :`1` 3 :`2` 4 :`3` 5 :`4` 4 :`5` 5))
      (set `self.EnemyCount` count)
      (bind spacing (/ 850.0 (`KismetMathLibrary.Conv_IntToDouble` count)))
      (for lane (range count)
        (bind y (+ -425.0 (* (+ 0.5 lane) spacing)))
        (bind edge (`KismetMathLibrary.Abs` y))
        (bind stagger (* (mod lane 2) 142.0))
        (bind formation (select `int` wave
          :`0` 285.0 :`1` (+ 235.0 (* 0.54 edge))
          :`2` (+ 220.0 stagger) :`3` (- 410.0 (* 0.55 edge))
          :`4` (+ 310.0 (* 0.33 y)) :`5` (+ 195.0 (* 1.5 stagger))))
        (bind foe (`|SpawnActorFromClass`
          :`Class` "/Game/Blueprints/BP_EnemyAircraft.BP_EnemyAircraft_C"
          :`SpawnTransform` (`KismetMathLibrary.MakeTransform`
            (`KismetMathLibrary.MakeVector` (+ 660.0 (* (mod lane 2) 48.0)) y 0.0)
            (`KismetMathLibrary.MakeRotator` 0.0 0.0 0.0))
          :`CollisionHandlingOverride` "AlwaysSpawn"))
        (set `/Game/Blueprints/BP_EnemyAircraft.CruiseX` foe formation)
        (set `/Game/Blueprints/BP_EnemyAircraft.Health` foe
          (select `int` wave :`0` 40.0 :`1` 40.0 :`2` 50.0 :`3` 60.0 :`4` 105.0 :`5` 125.0))
        (set `/Game/Blueprints/BP_EnemyAircraft.Phase` foe (+ (* 0.72 lane) (* 1.3 wave)))))))

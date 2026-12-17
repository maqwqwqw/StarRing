"""Blueprint DSL builder for the portrait HUD. Its render area matches the orthographic camera."""
from pathlib import Path
import unreal as ue

def n(value):
    return str(float(value)) if isinstance(value,(int,float)) else value

def scale(value):
    return f"(* fit {n(value)})"

def xy(x,y):
    return f"(+ left {scale(x)}) (+ top {scale(y)})"

def draw(name,x,y,w,h,uv="0.0 0.0 1.0 1.0",rot=None,opacity=None):
    folder="Generated/StarRingV1" if name in ("WingmanDrone","PlayerFighter","HeavyCruiser","EnemyInterceptor") else "OrbitUI"
    path=f"/Game/Art/{folder}/T_{name}.T_{name}"
    tail=""
    if rot:
        tail+=f" :`Rotation` {rot} :`RotPivot` (struct :`X` 0.5 :`Y` 0.5)"
    if opacity:
        tail+=f" :`TintColor` (`KismetMathLibrary.MakeColor` 1.0 1.0 1.0 {opacity})"
    return f'(`self.DrawTexture` "{path}" {xy(x,y)} {scale(w)} {scale(h)} {uv}{tail})'

def prop(key,owner="player"):
    bp="PlayerAircraft" if owner=="player" else "WaveDirector"
    return f"(`/Game/Blueprints/BP_{bp}.{key}` {owner})"

def button(tag,x,y,w,h):
    pos=f"(`KismetMathLibrary.MakeVector2D` {xy(x,y)})"
    size=f"(`KismetMathLibrary.MakeVector2D` {scale(w)} {scale(h)})"
    return f"""(`self.AddHitBox` {pos} {size} "{tag}" true 1)
      (if (`KismetMathLibrary.EqualEqual_NameName` (`self.OrbitHover`) "{tag}")
         {draw("Focus",x,y,w,h)})"""

def livery(x,y,w):
    return " ".join(f"(if (== {prop('Livery')} {i}) {draw(name,x,y,w,w)})"
                    for i,name in enumerate(("PlayerFighter","PilotDawn","PilotEclipse")))

def journal_pages():
    pick=prop("ProfilePanel")
    def choose(test,t,f):
        return f"(`KismetMathLibrary.SelectInt` {t} {f} {test})"
    def rank(name):
        return f"(> {prop(name)} 0)"
    params='(params (player :type "/Game/Blueprints/BP_PlayerAircraft Object Reference") (fit :type "Float (double-precision)") (left :type "Float (double-precision)") (top :type "Float (double-precision)"))'
    nav=[draw("PilotBase",0,0,540,960),button("Log0",415,48,96,52),
         strip("PilotNav",f"(- {pick} 1)",25,132,490,62,5),
         strip("PilotFile",prop("FileStatus"),256,902,257,40,4)]
    def spread(name):
        return [draw("Pilot"+name,25,210,490,660)]
    record=spread("Record")+[livery(54,248,114),

           numeral("AllKills",199,358,1.72),numeral("AllBosses",359,358,1.72)]
    peak=prop("Peak")
    digits=[]
    for count in range(1,6):
        for pos in range(count):
            divisor=10**(count-1-pos)
            index=f"(mod (/ {peak} {divisor}) 10)"
            digits.append(f"(if (and (>= {peak} {0 if count==1 else 10**(count-1)}) (< {peak} {10**count})) {strip('PilotDigits',index,198+31*pos,259,32,60,10)})")
    record.extend(digits+[f"(if (>= {peak} 100000) {numeral('Peak',199,262,2.2,'1.0 0.78 0.37')})"])
    for i in range(9):
        col,row=i%3,i//3
        x,y=232+111*col,590+78*row
        record.append(f"(if (and (== {prop('TopMain')} {row+1}) (== {prop('TopWing')} {col+1})) {draw('PilotPair',x-53,y-36,106,72)})")
        value=prop("Best"+str(i+1))
        shift=f"(`KismetMathLibrary.SelectFloat` 7.0 (`KismetMathLibrary.SelectFloat` 14.0 21.0 (< {value} 100)) (< {value} 10))"
        origin=f"(- {n(x)} {shift})"
        record.append(f"(if (> {value} 0) {numeral('Best'+str(i+1),origin,y-15,1.55)} (else {draw('PilotDash',x-10,y-4,20,8)}))")
    books=spread("Elements")+[numeral("StoneEntries",339,226,1.42,"0.18 0.9 1.0"),
                              numeral("CoreEntries",455,226,1.42,"0.95 0.63 0.23")]
    for i in range(5):
        books.append(strip("PilotBook"+str(i),prop("Book"+str(i+1)),25,275+108*i,490,108,3))
    ships=[draw("CrownFoes",25,210,490,660),numeral("EnemyEntries",426,226,1.42,"0.18 0.9 1.0")]
    for i,name in enumerate(("EnemyInterceptor","EnemyInterceptor","Bastion","Phantom","Comet","Rift","HeavyCruiser","Devourer","VoidCore")):
        k="Foe"+str(i+1)
        x,y=27+i%3*163,271+i//3*159
        sprite=draw(name,x+44,y+23,74,74)
        if i==1:
            sprite=sprite[:-1]+" :`TintColor` (`KismetMathLibrary.MakeColor` 0.65 0.38 1.0 1.0))"
        ships.append(strip("PilotFoe"+str(i),choose(rank(k),1,0),x,y,162,159,2))
        ships.append(f"(if {rank(k)} {sprite} {numeral(k,x+111,y+12,1.1)})")
    ships.extend([strip("CrownEntry",choose(rank("Foe10"),1,0),25,748,490,80,2),
                  f"(if {rank('Foe10')} {draw('Sovereign',40,756,65,65)} {numeral('Foe10',442,771,1.38)})"])
    medals=spread("Medals")+[numeral("BadgeCount",450,226,1.42,"1.0 0.79 0.36")]
    achieved=(rank("AllKills"),rank("DrillMedal"),rank("StoneEntries"),rank("VoyageMedal"),f"(== {prop('StoneEntries')} 5)",rank("RingMedal"))
    for i,condition in enumerate(achieved):
        medals.append(strip("PilotMedal"+str(i),choose(condition,1,0),25+i%2*248,275+i//2*88,242,88,2))
    for i,ship in enumerate(("PlayerFighter","PilotDawn","PilotEclipse")):
        x=27+i*163
        unlocked=1 if not i else choose(rank("DrillMedal" if i==1 else "VoyageMedal"),1,0)
        state=choose(f"(== {prop('Livery')} {i})",2,unlocked)
        medals.extend([strip("PilotSkin"+str(i),state,x,614,162,194,3),
                       draw(ship,x+32,629,98,98),button("Paint"+str(i+1),x+4,618,154,186)])
    medals.append(strip("PilotHint",prop("SkinHint"),28,820,484,42,4))
    report=spread("History")+[strip("PilotMode",f"(- {prop('LastKind')} 1)",299,219,208,44,3),
                               numeral("LastDamageTotal",178,464,1.87,"1.0 0.79 0.38")]
    for i,key in enumerate(("Wave","Seconds","Kills","Bosses","Stones","Cores")):
        report.append(numeral("Last"+key,49+i%3*160,318+i//3*82,1.78))
    for i,key in enumerate(("Main","Wing","Rune")):
        report.append(numeral("Last"+key+"Hit",49+i*160,554,1.55))
    for i,side in enumerate(("LastMain","LastWing")):
        y=680+i*72
        idx=f"(- {prop(side)} 1)" if i==0 else f"(+ {prop(side)} 2)"
        report.append(strip("PilotWeapons",idx,36,y+5,160,52,6))
        rune=prop(side+"Rune")
        report.append(f"(if (> {rune} 0) {strip('RuneMini',f'(- {rune} 1)',186,y+15,48,32,5)})")
        for j,attr in enumerate(("Power","Rate","Count","Form")):
            report.append(numeral(side+attr,284+j*62,y+17,1.38))
    history=[f"(if (== {prop('LastKind')} 0) {draw('PilotEmpty',25,210,490,660)} (else {' '.join(report)}))"]
    events=[]
    for j,content in enumerate([record,books,ships,medals,history],1):
        nav.append(button("Log"+str(j),27+98*(j-1),136,94,54))
        nav.append(f"(if (== {pick} {j}) (`self.PilotPage{j}` player fit left top))")
        events.append(f"(event `PilotPage{j}` {params}\n  {' '.join(content)})")
    events.append(f"(event `ShowPilot` {params}\n  {' '.join(nav)})")
    return "\n"+"\n\n".join(events)

def pilot_clicks():
    clicks=[]
    for token,method,ids in (("Log","SetPanel",range(6)),("Paint","ChooseSkin",range(1,4))):
        for i in ids:
            clicks.append(f'(if (`KismetMathLibrary.EqualEqual_NameName` BoxName "{token}{i}") (`/Game/Blueprints/BP_PlayerAircraft.{method}` pilot {i}))')
    return "\n  ".join(clicks)

def hangar():
    lines=["(bind bob (* 4.8 (`KismetMathLibrary.Sin` (* now 2.2))))",
           "(bind drift (* 5.0 (`KismetMathLibrary.Sin` (+ (* now 2.2) 1.48))))",
           draw("Insignia",60,4,420,164),
           draw("OrbitDial",117,129,306,306,rot="(* now 7.0)")]
    for x in (248,292):
        lines.append(draw("Ion",x-25,"(+ 341.0 bob)",50,
            "(+ 91.0 (* 9.0 (`KismetMathLibrary.Sin` (* now 22.0))))"))
    for x in (128,412):
        for offset in (-22,22):
            lines.append(draw("Ion",x+offset-10,"(+ 354.0 drift)",20,52))
        lines.append(draw("WingmanDrone",x-36,"(+ 307.0 drift)",72,72))
    lines.append(livery(168,"(+ 172.0 bob)",204))
    for i,x in enumerate((22,420)):
        lines.extend([draw("PilotEntry"+str(i),x,188,98,62),button("Log"+str(1+3*i),x+2,190,94,58)])
    lines.append(draw("Hangar",0,392,540,568))
    for row,target in enumerate(("Weapon","WingWeapon")):
        for i,x in enumerate((29,194,359)):
            tile=str(i+row*3)
            y=465+187*row
            selected=draw("Equipped"+tile,x,y-3,152,132)
            standard=draw("Kit"+tile,x,y,152,132)
            lines.append(f"(if (== {prop(target)} {i+1}) {selected} (else {standard}))")
            lines.append(button(f"Choice{1+i+row*3}",x,y-1,152,132))
    lines.append(draw("NavLaunch",0,799,540,110))
    lines.append(button("Deploy",29,815,175,72))
    lines.append(button("Voyage",219,815,292,72))
    lines.append(strip("CrownSound",prop("Muted"),417,902,96,48,2))
    lines.append(button("Audio",420,906,90,40))
    lines.append(f"(if (>= {prop('FileStatus')} 2) {strip('PilotFile',prop('FileStatus'),142,386,257,40,4)})")
    return "\n    ".join(lines)

def strip(name,index,x,y,w,h,rows):
    # Each row on the atlas includes padding around the glyphs.
    row=f"(/ (`KismetMathLibrary.Conv_IntToDouble` {index}) {n(rows)})"
    return draw(name,x,y,w,h,f"0.0 {row} 1.0 {1.0/rows:.9f}")

def reward():
    lines=[]
    for page in range(3):
        content=[draw("Upgrade"+str(page),28,171,484,590)]
        if page<2:
            side=("Main","Wing")[page]
            for i,key in enumerate(("Power","Rate","Count")):
                content.append(strip("Progress"+str(i),prop(side+key),141,393+111*i,308,38,6))
        lines.append(f"(if (== {prop('UpgradePage')} {page+1}) {' '.join(content)})")
        x=63+142*page
        lines.append(button('Page'+str(page+1),x,276,130,44))
    for i in range(3):
        lines.append(button("Choice"+str(i+1),63,345+111*i,414,96))
    return "\n      ".join(lines)

def numeral(key,x,y,size=1.35,tint="1.0 1.0 1.0",owner="player"):
    col=f"(`KismetMathLibrary.MakeColor` {tint} 1.0)"
    return f"(`self.DrawText` (`KismetStringLibrary.Conv_IntToString` {prop(key,owner)}) {col} {xy(x,y)} null {scale(size)})"

def foundry():
    stage=prop("ElementStage")
    icons=" ".join(button("Rune"+str(i+1),59,266+102*i,422,90) for i in range(5))
    select=f"""(if (== {stage} 1)
        {draw("RunePick0",27,136,486,688)}
        (else {draw("RunePick1",27,136,486,688)}))
        {icons}"""
    lines=[draw("RuneForge",27,136,486,688),
           numeral("RunePoints",152,248,1.55,"0.18 0.89 1.0"),
           numeral("Coins",424,249,1.45,"1.0 0.71 0.19")]
    for i,side in enumerate(("Main","Wing")):
        y=286+208*i
        index=f"(- {prop(side+'Rune')} 1)"
        cards=[strip("RuneBranch",index,142,y,338,200,5)]
        for j,field in enumerate(("A","B")):
            line=y+50+72*j
            cards.append(strip("RuneLevel",prop(side+field),336,line+9,134,44,6))
            cards.append(button("Rune"+str(i*2+j+1),59,line,422,63))
        lines.append(f"""(if (== {prop('NodeType')} {2-i})
          {strip('NodeLock',i,58,y,424,196,4)}
          (elif (> {prop(side+'Rune')} 0) {' '.join(cards)}
            (elif (> {prop('Sector')} 0) {strip('NodeLock',i+2,58,y,424,196,4)}
              (else {draw('RuneLocked',58,y,424,196)}))))""")
    used=f"(+ (+ {prop('MainA')} {prop('MainB')}) (+ {prop('WingA')} {prop('WingB')}))"
    limit=f"(`KismetMathLibrary.SelectInt` 20 10 (> {prop('WingRune')} 0))"
    lines.append(f"""(if (> {prop('Sector')} 0)
        {draw("NavShopHint",55,710,204,66)}
        (elif (>= (+ {used} {prop('RunePoints')}) {limit})
        {draw("RuneNoBuy1",56,711,202,64)}
        (elif (< {prop("Coins")} 50)
          {draw("RuneNoBuy0",56,711,202,64)}
          (else {button("Rune5",59,714,197,58)}))))""")
    note=f"(`KismetMathLibrary.SelectInt` {prop('NodeType')} 0 (<= {prop('NodeType')} 2))"
    lines.append(f"(if (> {prop('Sector')} 0) {strip('NodeNote',note,50,777,440,34,3)})")
    lines.append(button("Balance",271,714,210,58))
    return f"""(if (== {stage} 0)
        (if (== {prop("Sector")} 0) {reward()} (else (`self.ShowAscend` player fit left top)))
        (elif (== {stage} 3)
          {' '.join(lines)}
          (elif (< {stage} 3)
            {select})))"""

def element_status():
    lines=[draw("RuneWallet",13,837,105,30),numeral("Coins",51,840,1.22,"1.0 0.78 0.30"),
           draw("RuneKeys",437,837,90,30)]
    for row,side in enumerate(("Main","Wing")):
        rune=prop(side+"Rune")
        y=891+31*row
        lines.append(f"""(if (> {rune} 0)
          {strip("RuneMini",f"(- {rune} 1)",418,y,48,32,5)}
          {numeral(side+"A",481,y+4,1.23,"0.45 0.88 1.0")}
          {numeral(side+"B",508,y+4,1.23,"0.86 0.65 1.0")})""")
    lines.append(f"""(if (and (> {prop("EvolveUntil")} now) (not {prop("RewardPending")}))
        {strip("RuneBadge",f"(- {prop('EvolveKind')} 1)",114,388,312,56,5)})""")
    return "\n      ".join(lines)

def nav_chart():
    row=prop("RouteRow")
    prev=prop("PrevLane")
    sector=prop("Sector")
    out=[draw("NavChart",0,0,540,834),strip("NavSector",f"(- {sector} 1)",31,16,352,100,3),
         numeral("Coins",438,58,1.95,"1.0 0.73 0.22")]
    for r in range(2,6):
        a,b=prop("Trail"+str(r-1)),prop("Trail"+str(r))
        # The atlas contains the three possible links for two adjacent rows.
        x=f"(+ 94.0 (* 168.0 (`KismetMathLibrary.Conv_IntToDouble` (- (`KismetMathLibrary.Min` {a} {b}) 1))))"
        out.append(f"(if (> {b} 0) {strip('NavTrace',f'(+ 1 (- {b} {a}))',x,94+105*(r-1),184,110,3)})")
    out.append(f"""(if (== {row} 6)
        {strip('NavTrace',f"(- 3 {prev})",f"(`KismetMathLibrary.SelectFloat` 94.0 262.0 (== {prev} 1))",619,184,110,3)}
        {draw('NavReady',30,787,480,42)})""")
    for r in range(1,6):
        y=167+105*(r-1)
        past=prop("Trail"+str(r))
        for k in range(1,4):
            x=30+168*(k-1)
            index=f"(- {prop('Path'+str(r)+str(k))} 1)"
            adjacent=["",f"(< {prev} 3)",f"(> {prev} 0)",f"(> {prev} 1)"][k]
            eligible=f"(and (== {row} {r}) {adjacent})"
            alpha=f"(`KismetMathLibrary.SelectFloat` 1.0 (`KismetMathLibrary.SelectFloat` 0.68 0.26 (> {r} {row})) (or {eligible} (== {past} {k})))"
            uv=f"0.0 (/ (`KismetMathLibrary.Conv_IntToDouble` {index}) 6.0) 1.0 0.166666667"
            out.append(draw("NavNodes",x,y,144,68,uv,opacity=alpha))
            out.append(f"""(if {eligible}
              {draw('NavSelect',x,y,144,68)}
              {strip('NavKey',k-1,x+119,y-10,32,32,3)}
              {button('Lane'+str(k),x,y,144,68)}
              (elif (== {past} {k}) {draw('NavVisit',x,y,144,68)}))""")
    out.append(strip("NavBoss",f"(- {sector} 1)",115,680,310,92,3))
    for i,boss in enumerate(("HeavyCruiser","Devourer","VoidCore")):
        out.append(f"(if (== {sector} {i+1}) {draw(boss,133,689,74,74)})")
    out.append(f"""(if (== {row} 6)
        {draw('NavBossKey',372,669,80,36)}
        {button('Lane2',115,680,310,92)})""")
    out.append(f"""(if (> {prop("EvolveUntil")} (`GameplayStatics.GetTimeSeconds`))
        (`self.DrawRect` (struct :`R` 0.002 :`G` 0.007 :`B` 0.018 :`A` 1.0) {xy(22,783)} {scale(496)} {scale(50)})
        {strip("RuneBadge",f"(- {prop('EvolveKind')} 1)",114,780,312,56,5)})""")
    return "\n    ".join(out)

def nav_shop():
    out=[draw("NavShop",27,105,486,714),numeral("Coins",397,142,1.8,"1.0 0.73 0.22")]
    for i,side in enumerate(("Main","Wing")):
        y=251+83*i
        out.append(strip('NavOffer',f"(+ {i*3-1} {prop('Offer'+side)})",121,y+5,260,62,6))
        out.append(f"""(if {prop(side+'Sold')}
            {draw('NavSold',369,y+9,107,56)}
            (else {button('Lane'+str(i+1),59,y,422,72)}))""")
    for i in range(2,5):
        out.append(button("Lane"+str(i+1),59,251+83*i,422,72))
    out.extend([strip("NavResult",prop("ShopNotice"),61,666,418,46,5),
                button("Lane6",59,725,185,58),button("Lane7",258,725,223,58)])
    return "\n    ".join(out)

def ascent():
    wave=prop("EndlessWave")
    upcoming=f"(+ {wave} 1)"
    normal=f"(`KismetMathLibrary.SelectInt` 2 (`KismetMathLibrary.SelectInt` 1 0 (== (mod {upcoming} 10) 5)) (== (mod {upcoming} 10) 0))"
    challenge=f"(`KismetMathLibrary.SelectInt` 4 3 (== (mod {upcoming} 2) 0))"
    target=f"(`KismetMathLibrary.SelectInt` {challenge} {normal} (>= {wave} 100))"
    group=prop("NodeType")
    part=f"(`KismetMathLibrary.SelectInt` 0 1 (== {prop('RewardsLeft')} 2))"
    stage=f"(`KismetMathLibrary.SelectInt` (- {group} 1) (+ (`KismetMathLibrary.SelectInt` 3 5 (== {group} 4)) {part}) (<= {group} 3))"
    items=[f"""(if (== {prop('Sector')} 4)
        {draw("DraftPanel",27,143,486,666)}
        {numeral("EndlessWave",191,167,1.30,"0.46 0.94 1.0")}
        {strip("DraftNext",target,54,685,432,42,5)}
        (else
          {draw("NodePanel",27,143,486,666)}
          {strip("NodeTitle",stage,54,152,432,108,7)}
          {strip("NodeFooter",stage,54,702,432,40,7)}))"""]
    for i,key in enumerate(("OfferA","OfferB","OfferC")):
        y=281+130*i
        card=prop(key)
        items.append(strip("DraftCard",f"(- (`KismetMathLibrary.Clamp` {card} 1 28) 1)",54,y,432,124,28))
        for side,speed,form in (("Main",2,21),("Wing",5,22)):
            bonus=f"(`KismetMathLibrary.SelectInt` (+ 1 {prop(side+'Haste')}) 0 (== {prop(side+'Rate')} 5))"
            power=f"(+ {prop('MainForm')} (+ 4 (* 2 {prop('Weapon')})))" if side=="Main" else f"(+ 12 {prop('WingForm')})"
            items.append(f"""(if (== {card} {speed}) {strip("NodeEffect",bonus,170,y+69,295,32,14)})
        (if (== {card} {form}) {strip("NodeEffect",power,170,y+69,295,32,14)})""")
        items.append(f"""(if (< {card} 27)
        (`self.DrawText` "{i+1}" (struct :`R` 1.0 :`G` 1.0 :`B` 1.0 :`A` 1.0) {xy(442,y+31)} null {scale(1.5)})
        {button("Choice"+str(i+1),59,y+7,422,110)})""")
    return "\n  ".join(items)

def nav_events():
    params='(params (player :type "/Game/Blueprints/BP_PlayerAircraft Object Reference") (fit :type "Float (double-precision)") (left :type "Float (double-precision)") (top :type "Float (double-precision)"))'
    return f"""
(event `ShowChart`
  {params}
  {nav_chart()})

(event `ShowShop`
  {params}
  {nav_shop()})

(event `ShowAscend`
  {params}
  {ascent()})"""

def nav_actions():
    out=['(if (`KismetMathLibrary.EqualEqual_NameName` BoxName "Voyage") (`/Game/Blueprints/BP_PlayerAircraft.LaunchVoyage` pilot))']
    for k in range(1,8):
        out.append(f'(if (`KismetMathLibrary.EqualEqual_NameName` BoxName "Lane{k}") (`/Game/Blueprints/BP_PlayerAircraft.TravelPick` pilot {k}))')
    return "\n  ".join(out)

def nav_panel():
    menu=prop("NavMenu")
    return f"""(if (== {menu} 6) (`self.ShowAscend` player fit left top))\n      (if (== {menu} 1)
          (`self.ShowChart` player fit left top)
        (elif (== {menu} 2)
          (`self.ShowShop` player fit left top)
        (elif (== {menu} 3)
          {draw("NavCache",27,266,486,408)}
          {strip("NavPrize",f"(- {prop('Prize')} 1)",62,505,416,48,3)}
          {button("Lane7",102,578,336,58)}
        (elif (== {menu} 4)
          {draw("NavVictory",27,216,486,510)}
          {numeral("Kills",289,457,1.78,"1.0 0.75 0.27",owner="director")}
          {button("Lane7",79,562,382,58)}
          {button("Dock",86,641,368,52)}))))"""

def supply_hud():
    kind=prop("SpecialKind","director")
    note=prop("SupplyKind")
    notice=strip("FieldNote",f"(- {note} 1)",330,87,210,46,7)
    role=strip("FieldAlert",f"(- {kind} 1)",330,90,210,36,4)
    timers=[]
    # The reward and the field version of burst share a damage multiplier.
    burst=f"(`KismetMathLibrary.FMax` {prop('SurgeLeft')} (- {prop('BurstUntil')} now))"
    for i,remaining in enumerate((burst,prop("TurboLeft"),prop("EchoLeft"))):
        x=119+i*105
        frac=f"(`KismetMathLibrary.FClamp` (/ {remaining} {8.0 if i==0 else 10.0}) 0.0 1.0)"
        caption=f"(`KismetStringLibrary.Conv_IntToString` (`KismetMathLibrary.FCeil` {remaining}))"
        timers.append(f"""(if (> {remaining} 0.0)
          {strip("FieldTimers",i,x,833,102,34,3)}
          (`self.DrawText` {caption} (struct :`R` 1.0 :`G` 1.0 :`B` 1.0 :`A` 1.0) {xy(x+74,837)} null {scale(1.18)})
          {draw("Armor",x+37,859,f"(* 58.0 {frac})",3)})""")
    return f"""(if (== {prop("Sector")} 0)
        (if (> {prop('BurstUntil')} now) {draw('Frenzy',115,836,128,28)})
        (elif (and (not {prop('RewardPending')}) (not {prop('RunFinished')}))
          {' '.join(timers)}
          (if (and (> {prop('SupplyNotice')} 0.0) (<= {prop('BossHealth','director')} 0.0))
            {notice}
            (elif (and {prop('CombatReady')} (> {kind} 0)) {role}))))"""

def battle():
    def meter(name,x,y,w,h,frac):
        return draw(name,x,y,f"(* {n(w)} {frac})",h,f"0.0 0.0 {frac} 1.0")
    def counter(num,x,y,wide=40):
        uv=f"(/ (`KismetMathLibrary.Conv_IntToDouble` (`KismetMathLibrary.Clamp` {num} 0 24)) 25.0)"
        return draw("Counter",x-wide*.5,y-wide*.375,wide,wide*.75,f"{uv} 0.0 0.04 1.0")
    dim=f"(`self.DrawRect` (struct :`R` 0.001 :`G` 0.003 :`B` 0.012 :`A` 0.62) left top {scale(540)} {scale(960)})"
    hull=prop("Health")
    shield=prop("Shield")
    boss=prop("BossHealth","director")
    boss_max=prop("BossMaxHealth","director")
    wave=prop("WaveNumber","director")
    kills=prop("Kills","director")
    count=prop("EnemyCount","director")
    last=prop("LastDamage")
    flash=draw("Alert",0,0,540,960,opacity=f"(- 0.52 (* 2.0 (- now {last})))")
    lines=[f"(if (< (- now {last}) 0.26) {flash})",
           draw("Instruments",0,0,540,107),
           meter("Armor",68,24,166,10,f"(/ {hull} 100.0)"),
           meter("Shield",68,54,166,10,f"(/ {shield} 35.0)"),
           draw("Divisions",68,23,166,42)]
    tier=prop("Sector")
    challenge=f"(> {prop('EndlessWave')} 100)"
    node=prop("NodeType")
    tag=f"(+ (`KismetMathLibrary.SelectInt` 2 0 {challenge}) (`KismetMathLibrary.SelectInt` 1 0 (== {node} 7)))"
    def centered(field,x,owner="player"):
        num=prop(field,owner)
        shift="30.0"
        for bound,delta in ((10000,24),(1000,18),(100,12),(10,6)):
            shift=f"(`KismetMathLibrary.SelectFloat` {n(delta)} {shift} (< {num} {bound}))"
        return numeral(field,f"(- {n(x)} {shift})",34,1.5,owner=owner)
    lines.append(f"""(if (== {tier} 4)
        {strip("DraftHud",f"(`KismetMathLibrary.SelectInt` 1 0 {challenge})",255,0,285,74,2)}
        {centered("EndlessWave",302)}
        {centered("EnemyCount",392,"director")}
        {centered("EndlessKills",486)}
        (if (and (not {prop("RewardPending")}) (not {prop("RunFinished")}) (<= {boss} 0.0) (> {node} 3))
          {strip("DraftThreat",tag,0,90,186,40,4)})
        (else
          {counter(count,410,49)}
          (if (> {tier} 0)
            {strip("NavHud",f"(- {tier} 1)",257,0,108,74,4)}
            {counter(prop("RouteRow"),291,55,45)}
            {numeral("Kills",464,35,1.52,owner="director")}
            (else {counter(f"(`KismetMathLibrary.Max` {wave} 1)",291,55,45)}
              {counter(kills,485,49)}))))""")
    lines.append(draw("Console",0,868,540,92))
    for row,side in enumerate(("Main","Wing")):
        kit=f"(- {prop('Weapon')} 1)" if row==0 else f"(+ {prop('WingWeapon')} 2)"
        lines.append(strip("Armaments",kit,0,891+row*31,144,32,6))
        for k,stat in enumerate(("Power","Rate","Count")):
            lines.append(strip("Pips",prop(side+stat),182+k*82,895+row*31,58,24,6))
    lines.append(element_status())
    group=f"(+ (- {prop('PackIndex','director')} 1) (`KismetMathLibrary.SelectInt` 2 0 (== {tier} 3)))"
    lines.append(f"""(if (and (> {tier} 0) (< {tier} 4) (not {prop('RewardPending')})
                         (not {prop('RunFinished')}) (< {prop('NodeType')} 5))
          {strip('NavPack',group,0,91,215,34,5)}
          {strip('NavType',f"(- {prop('NodeType')} 1)",0,91,86,34,4)})""")
    lines.append(supply_hud())
    charge=f"(`KismetMathLibrary.FClamp` (- 1.0 (/ {prop('RingWait')} 7.0)) 0.0 1.0)"
    lines.append(f"""(if (and (== {prop('Nuclei')} 5) (not {prop('RewardPending')}) (not {prop('RunFinished')}))
      {draw("AscResonance",144,130,252,42)}
      {numeral("CorePower",359,138,1.25)}
      {meter("Armor",150,168,240,3,charge)})""")
    phase=f"(`KismetMathLibrary.SelectInt` 0 1 (> {boss} (* 0.5 {boss_max})))"
    threat=f"(+ (* 2 (- (`KismetMathLibrary.Clamp` {tier} 1 3) 1)) {phase})"
    rule=prop("BossRule","director")
    ward=prop("BossWard","director")
    broken=f"(`KismetMathLibrary.SelectInt` 1 0 (<= {ward} 0.0))"
    solo=f"(`KismetMathLibrary.SelectInt` 1 0 {prop('BossRage','director')})"
    mode=f"(`KismetMathLibrary.SelectInt` {solo} (`KismetMathLibrary.SelectInt` {broken} {phase} (== {rule} 2)) (== {rule} 9))"
    variant=f"(+ (* 2 (- {rule} 1)) {mode})"
    inset=prop("Inset")
    border=f"(+ 50.0 (* 0.482142857 {inset}))"
    alpha=f"(`KismetMathLibrary.FClamp` (/ {inset} 26.0) 0.0 1.0)"
    crown_phase=f"(- (`KismetMathLibrary.Clamp` {prop('SovereignPhase','director')} 1 3) 1)"
    resist=f"(- (`KismetMathLibrary.Clamp` {prop('SovereignRune','director')} 1 5) 1)"
    lines.append(f"""(if (> {boss} 0.0)
        (if (>= {rule} 10)
          {strip("CrownTrack",f"(- {rule} 10)",23,89,494,34,9)}
          (if (== {rule} 14)
            {strip("CrownPhase",crown_phase,434,89,78,34,3)}
            {strip("CrownResist",resist,23,130,113,40,5)})
          (if (and (> {inset} 0.0) (not {prop('RunFinished')}))
            {draw("CrownWall0",f"(- {border} 160.0)",173,160,654,opacity=alpha)}
            {draw("CrownWall1",f"(- 540.0 {border})",173,160,654,opacity=alpha)})
          (elif (> {rule} 0)
            {strip("PilotThreat",variant,23,89,494,34,18)}
            (else {strip("NavThreat",threat,23,89,494,34,6)})))
        (if (> {ward} 0.0) {meter("Shield",151,113,278,4,f"(/ (* {ward} 4.0) {boss_max})")})
        {meter("BossBar",151,102,278,8,f'(/ {boss} {boss_max})')})""")
    lines.append(f"""(if {prop("RewardPending")}
      (if (!= {prop("NavMenu")} 1) {dim})
      (if (== {prop("NavMenu")} 0) {foundry()} (else {nav_panel()})))""")
    lines.append(f"""(if (== {prop('NavMenu')} 1)
        {draw("NavMeters",0,833,540,35)}
        {meter("Armor",58,846,145,8,f"(/ {hull} 100.0)")}
        {meter("Shield",271,846,145,8,f"(/ {shield} 35.0)")})""")
    lines.append(f"""(if (or (<= {hull} 0.0) {prop('LevelClear','director')})
      {dim}
      (if (<= {hull} 0.0)
        {draw("Defeat",40,288,460,384)}
        (else {draw("Clear",40,288,460,384)} {strip("PilotResult",0,41,684,458,80,2)}))
      {numeral("Kills",293,519,1.68,owner="director")}
      {button("Dock",110,586,320,48)})""")
    return "\n      ".join(lines)

def build():
    return f"""(event `self.ReceiveDrawHUD`
  (params (SizeX) (SizeY))
  (bind player (cast `/Game/Blueprints/BP_PlayerAircraft` (`GameplayStatics.GetPlayerPawn` 0)))
  (bind director (`GameplayStatics.GetActorOfClass` "/Game/Blueprints/BP_WaveDirector.BP_WaveDirector_C"))
  (bind now (`GameplayStatics.GetTimeSeconds`))
  (bind width (`KismetMathLibrary.Conv_IntToDouble` SizeX))
  (bind height (`KismetMathLibrary.Conv_IntToDouble` SizeY))
  (bind fit (`KismetMathLibrary.FMin` (/ width 540.0) (/ height 960.0)))
  (bind left (* 0.5 (- width (* fit 540.0))))
  (bind top (* 0.5 (- height (* fit 960.0))))
  (bind pc (`GameplayStatics.GetPlayerController` 0))
  (bind menu (or (not {prop("InBattle")}) {prop("RewardPending")} {prop("RunFinished")}))
  (if (!= (`PlayerController.bShowMouseCursor` pc) menu)
    (set `PlayerController.bShowMouseCursor` pc menu))
  (if {prop("InBattle")}
    (if (`KismetSystemLibrary.IsValid` director)
      {battle()})
    (else
    (if (> {prop("ProfilePanel")} 0) (`self.ShowPilot` player fit left top)
      (else {hangar()})))))

(event `self.ReceiveBeginPlay`
  (bind pc (`GameplayStatics.GetPlayerController` 0))
  (set `PlayerController.bEnableClickEvents` pc true)
  (set `PlayerController.bShowMouseCursor` pc true))

(event `self.ReceiveHitBoxBeginCursorOver`
  (params (BoxName))
  (set `self.OrbitHover` BoxName))

(event `self.ReceiveHitBoxEndCursorOver`
  (params (BoxName))
  (if (`KismetMathLibrary.EqualEqual_NameName` (`self.OrbitHover`) BoxName)
    (set `self.OrbitHover` "None")))

(event `self.ReceiveHitBoxClick`
  (params (BoxName))
  (bind pilot (cast `/Game/Blueprints/BP_PlayerAircraft` (`GameplayStatics.GetPlayerPawn` 0)))
  (if (`KismetMathLibrary.EqualEqual_NameName` BoxName "Choice1")
    (`/Game/Blueprints/BP_PlayerAircraft.SelectWeapon` pilot 1))
  (if (`KismetMathLibrary.EqualEqual_NameName` BoxName "Choice2")
    (`/Game/Blueprints/BP_PlayerAircraft.SelectWeapon` pilot 2))
  (if (`KismetMathLibrary.EqualEqual_NameName` BoxName "Choice3")
    (`/Game/Blueprints/BP_PlayerAircraft.SelectWeapon` pilot 3))
  (if (`KismetMathLibrary.EqualEqual_NameName` BoxName "Choice4")
    (`/Game/Blueprints/BP_PlayerAircraft.SetWingWeapon` pilot 1))
  (if (`KismetMathLibrary.EqualEqual_NameName` BoxName "Page1")
    (`/Game/Blueprints/BP_PlayerAircraft.ShowUpgrades` pilot 1))
  (if (`KismetMathLibrary.EqualEqual_NameName` BoxName "Choice5")
    (`/Game/Blueprints/BP_PlayerAircraft.SetWingWeapon` pilot 2))
  (if (`KismetMathLibrary.EqualEqual_NameName` BoxName "Page2")
    (`/Game/Blueprints/BP_PlayerAircraft.ShowUpgrades` pilot 2))
  (if (`KismetMathLibrary.EqualEqual_NameName` BoxName "Choice6")
    (`/Game/Blueprints/BP_PlayerAircraft.SetWingWeapon` pilot 3))
  (if (`KismetMathLibrary.EqualEqual_NameName` BoxName "Page3")
    (`/Game/Blueprints/BP_PlayerAircraft.ShowUpgrades` pilot 3))
  (if (`KismetMathLibrary.EqualEqual_NameName` BoxName "Deploy")
    (`/Game/Blueprints/BP_PlayerAircraft.LaunchFlight` pilot))
  (if (`KismetMathLibrary.EqualEqual_NameName` BoxName "Rune1")
    (`/Game/Blueprints/BP_PlayerAircraft.ForgeInput` pilot 1))
  (if (`KismetMathLibrary.EqualEqual_NameName` BoxName "Rune2")
    (`/Game/Blueprints/BP_PlayerAircraft.ForgeInput` pilot 2))
  (if (`KismetMathLibrary.EqualEqual_NameName` BoxName "Rune3")
    (`/Game/Blueprints/BP_PlayerAircraft.ForgeInput` pilot 3))
  (if (`KismetMathLibrary.EqualEqual_NameName` BoxName "Rune4")
    (`/Game/Blueprints/BP_PlayerAircraft.ForgeInput` pilot 4))
  (if (`KismetMathLibrary.EqualEqual_NameName` BoxName "Rune5")
    (`/Game/Blueprints/BP_PlayerAircraft.ForgeInput` pilot 5))
  (if (`KismetMathLibrary.EqualEqual_NameName` BoxName "Balance")
    (`/Game/Blueprints/BP_PlayerAircraft.AutoSpend` pilot))
  {nav_actions()}
  {pilot_clicks()}
  (if (`KismetMathLibrary.EqualEqual_NameName` BoxName "Audio") (`/Game/Blueprints/BP_PlayerAircraft.SwitchAudio` pilot))
  (if (`KismetMathLibrary.EqualEqual_NameName` BoxName "Dock")
    (`/Game/Blueprints/BP_PlayerAircraft.ReturnDock` pilot)))"""

assets=ue.get_editor_subsystem(ue.EditorAssetSubsystem)
assert not ue.get_editor_subsystem(ue.LevelEditorSubsystem).is_in_play_in_editor()
dsl=ue.get_default_object(ue.load_class(None,"/Script/BlueprintToolsets.BlueprintDslToolset"))
compiler=ue.get_default_object(ue.load_class(None,"/Script/BlueprintToolsets.BlueprintToolset"))
src=build()+nav_events()+journal_pages()
path="/Game/Blueprints/BP_BattleHUD.BP_BattleHUD"
file=Path(ue.Paths.convert_relative_path_to_full(ue.Paths.project_saved_dir()))/"Authoring"/"Cockpit.dsl"
file.write_text(src,encoding="utf8")
bp=assets.load_asset(path)
lib=ue.BlueprintEditorLibrary
if "OrbitHover" not in lib.list_member_variable_names(bp,False):
    assert lib.add_member_variable(bp,"OrbitHover",lib.get_basic_type_by_name("name"))
    lib.compile_blueprint(bp)
result=dsl.call_method("Write",(path,src,"EventGraph"))
messages=list(compiler.call_method("CompileBlueprint",(bp,False)))
assert not messages,messages
assert assets.save_loaded_asset(bp,False)
{"hud":len(src),"warnings":str(result.get_editor_property("warnings"))[:500]}

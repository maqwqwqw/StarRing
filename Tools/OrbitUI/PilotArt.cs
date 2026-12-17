using System;
using System.Windows;
using System.Windows.Media;
// Portrait career archive. Shared title, tabs and status strip use the same HUD scale as the hangar.
public static partial class OrbitGraphics {
    static void Plate(double x,double y,double w,double h,string c,string a="112843"){
        Move(x,y);
        PathF("M11,0 H"+w+" V"+(h-11)+" L"+(w-11)+","+h+" H0 V11Z",Grad(a,"091728",24),"57"+c,1.1);
        Line(12,0,45,0,c,1.6);End();
    }
    static void NodeRewards(){
        Tile("NodePanel",486,666,delegate{
            RoutePanel(666,ice);
            Glow(396,62,84,50,"6061D9",.25);
            Line(32,121,454,121,"544479A8");
            Line(32,548,454,548,"544479A8");
            Type("点击卡片或按 1 / 2 / 3   ·   本次选择一项",243,619,17,pale,false);
        });
        Tile("NodeTitle",432,108*7,delegate{
            string[] tags={"主武器节点","僚机节点","通用节点","精英奖励   1 / 2","精英奖励   2 / 2","首领奖励   1 / 2","首领奖励   2 / 2"};
            for(int j=0;j<7;j++){
                Move(0,j*108);
                int k=j<3?j:(j-3)%2;
                string c=clan[k];
                Box(6,21,3,19,c);Type(tags[j],19,30,17,j<3?c:gold,true,"L");
                Type(new[]{"主武器强化","僚机强化","通用强化"}[k],6,78,32,white,true,"L");
                for(int i=0;i<3;i++)Circle(379,59,27+i*9,"48"+c);
                Rot(-26,379,59);g.DrawEllipse(null,new Pen(B("96"+c),1.1),new Point(379,59),56,14);Mark(431,57,12,c);End();
                Move(379,59);Scale(1.56);Sigil(k,0,0,c);End();End();End();
            }
        });
        Tile("NodeFooter",432,40*7,delegate{
            string[] hint={"强化已装备的主武器","左右两架僚机同步强化","通用效果作用于整支编队","下一项  ·  僚机强化","两项强化分别作用于主武器和僚机","下一项  ·  僚机强化","完成后进入下一星域"};
            for(int j=0;j<7;j++){
                Move(0,j*40);string c=j<3?clan[j]:gold;
                Mark(63,20,10,c);Mark(369,20,10,c);
                Type(hint[j],216,20,18,c);End();
            }
        });
        Tile("NodeLock",424,196*4,delegate{
            for(int j=0;j<4;j++){
                Move(0,196*j);
                Box(0,0,424,196,B("081626"),5,new Pen(B("394E6B"),1.2));
                Move(212,51);PathF("M-9,0 V-4 A9,9 0 0 1 9,-4 V0 M-14,0 H14 V19 H-14 Z",null,dim,2.3);Mark(0,9,8,dim);End();
                Type(j%2==0?"主武器附魔":"僚机附魔",212,104,21,pale);
                Type(j<2?"本节点不可强化":"尚未选择元素",212,142,16,dim,false);
                End();
            }
        });
        Tile("NodeNote",440,34*3,delegate{
            for(int j=0;j<3;j++){
                Move(0,j*34);Box(0,0,440,34,"081325");
                Type(new[]{"点数用完后自动继续","本次点数仅可用于主武器分支","本次点数仅可用于僚机分支"}[j],220,17,16,j==0?pale:clan[j-1],false);
                End();
            }
        });
        Tile("NodeEffect",295,32*14,delegate{
            string[] effects={"基础攻速 +8%","基础攻速 +6%","基础攻速 +5%","基础攻速 +4%","基础攻速 +3%","基础攻速 +2%",
                "机炮齐射额外发射 4 枚扇形弹","机炮追加 8 枚环形弹",
                "激光合为一道 6 倍伤害光束","主光束两侧各增加一道斜射光束",
                "扩大主导弹的爆炸范围","每轮一枚主导弹分裂为 2 枚追踪弹",
                "僚机前移展开，伤害倍率升至 122%","双翼升级为护航舰，伤害倍率升至 155%"};
            for(int j=0;j<effects.Length;j++)
                Type(effects[j],1,j*32+16,j>=12?14.5:16,pale,false,"L");
        });
    }
    static void DraftArt(){
        NodeRewards();
        Tile("DraftPanel",486,666,delegate{
            RoutePanel(666,ice);
            Glow(418,48,90,76,"6B5ED7",.24);
            for(int j=0;j<3;j++)Circle(406,66,30+j*11,"306481BE");
            Rot(-27,406,66);g.DrawEllipse(null,new Pen(B("9052D9F5"),1),new Point(406,66),65,16);Mark(466,64,13,ice);End();
            Badge(406,66,46,ice);
            Latin("WAVE  CLEARED",33,38,16,ice,"L");
            Type("选择强化",32,83,34,white,true,"L");
            Box(189,66,112,34,B("3024B8D0"),5);
            Type("随机三选一",245,83,17,ice);
            Line(32,121,454,121,"544479A8");
            Type("点击卡片或按 1 / 2 / 3   ·   选定后进入下一波",243,620,17,pale,false);
        });
        Tile("DraftNext",432,42*5,delegate{
            string[] lead={"下波  ·  敌机编队","下波  ·  精英突袭","下波  ·  首领来袭","挑战模式  ·  精英突袭","挑战模式  ·  首领来袭"};
            for(int i=0;i<5;i++){
                Move(0,i*42);
                string c=i==0?ice:i==2||i==4?red:gold;
                Type(lead[i],216,21,18,c);Line(6,21,79,21,"6B"+c);Line(353,21,426,21,"6B"+c);
                Mark(85,21,9,c);Mark(347,21,9,c);End();
            }
        });
        Tile("DraftCard",432,124*28,delegate{
            string[] headline={"主武器攻击强化","主武器攻速强化","主武器齐射强化","僚机攻击强化","僚机攻速强化","僚机齐射强化",
                "","","","","","","","","","","星核伤害强化","战地维修","武器爆发","主武器附魔强化","主武器形态进阶","僚机编队进阶",
                "元素研修","编队超频","附魔共鸣","僚机附魔强化","攻速已满级","齐射已满级"};
            string[] hint={"主武器基础伤害 +10%","","主武器每轮多发射 1 路","两架僚机基础伤害各 +10%","","每架僚机齐射弹道 +1",
                "","","","","","","","","","","全体星核伤害增幅 +10%","恢复 35 点机体和 20 点护盾","主副武器伤害 +50%，持续 8 秒","主武器附魔分支自动提升至多 2 级","","",
                "本次分支强化额外获得 1 点","主副武器攻速 +35%，持续 10 秒","附魔间隔降至 0.08 秒，持续 10 秒","僚机附魔分支自动提升至多 2 级","请选择其他强化","请选择其他强化"};
            string[] attack={"连锁闪电","范围灼烧","战地治疗","重力减速","风暴聚怪"};
            for(int k=0;k<28;k++){
                Move(5,k*124+7);
                int rune=(k-6)%5;
                bool gem=k>=6&&k<16;
                string c=k>=26?dim:gem?tones[rune]:(k<3||k==19||k==20)?ice:(k<6||k==21||k==25)?violet:k==17?"62E7AC":gold;
                if(gem){
                    headline[k]=k<11?jewels[rune]:jewels[rune].Replace("星石","星核");
                    hint[k]=(k<11?"凝聚":"进化")+runes[rune]+(k<11?"系星石":"系星核")+"，"+attack[rune];
                }
                Plate(0,0,422,110,c,"122C47");
                Glow(60,55,63,52,c,.20);
                Circle(56,55,39,"4C"+c);
                if(gem){
                    Jewel(rune,56,55,76);
                    if(k>=11){Mark(83,27,16,white);Mark(28,81,9,white);}
                }else if(k==16){
                    for(int j=0;j<5;j++){Rot(j*72,56,55);Mark(56,32,19,tones[j]);End();}
                    Mark(56,55,30,gold);
                 }else if(k==20||k==21){Move(56,55);Scale(1.8);Sigil(k==20?0:1,0,0,c);End();End();}
                else if(k==1||k==4||k==26){
                    Circle(56,53,21,c,2.4);PathF("M56,37 V43 M56,53 L68,42 M50,26 H62 M56,27 V32",null,c,3);Mark(56,53,8,white);
                }else Icon(k==17?4:k==18||k==23?5:k==19||k==25||k==22?1:k==0||k==3?3:0,c,56,55,48);
                Type(headline[k],112,37,24,white,true,"L");
                if(hint[k].Length>0)Type(hint[k],112,78,hint[k].Length>18?14.5:16,pale,false,"L");
                if(k<26)Box(376,22,28,28,B("2A"+c),4,new Pen(B("65"+c),1));
                else Box(0,0,422,110,"70102137");
                Line(112,58,156,58,c,1.6);
                End();
            }
        },1);
        Tile("DraftHud",285,74*2,delegate{
            for(int i=0;i<2;i++){
                Move(0,i*74);Box(0,0,285,74,"07162A");
                Line(94,10,94,60,"435D85A6");Line(179,10,179,60,"435D85A6");
                Type(i==0?"无尽波次":"挑战波次",47,21,16,i==0?gold:red);
                Type("剩余",137,21,16,pale,false);
                Type("无尽击毁",231,21,16,pale,false);
                End();
            }
        });
        Tile("DraftThreat",186,40*4,delegate{
            string[] a={"精英突袭","首领来袭","挑战  ·  精英","挑战  ·  首领"};
            for(int j=0;j<4;j++){
                Move(0,j*40);
                string c=j%2==0?gold:red;
                PathF("M0,1 H178 L156,39 H0 Z",Grad("F3192946","C10C152A"));
                Sigil(3,25,20,c);Type(a[j],48,20,17,c,true,"L");End();
            }
        });
    }
    static void PilotArt(){
        DraftArt();
        for(int i=0;i<2;i++)Tile("PilotEntry"+i,98,62,delegate{
            string c=i==0?ice:gold;
            Move(2,2);Plate(0,0,94,58,c);
            if(i==0){Sigil(2,18,29,ice);Type("档案",40,29,19,white,true,"L");}
            else{Badge(20,29,26,gold);Type("涂装",40,29,19,white,true,"L");}
            End();
        });
        Tile("PilotBase",540,960,delegate{
            Box(0,0,540,960,Grad("071932","030B19",86));
            Glow(460,60,380,370,"4E46A1",.33);Glow(65,490,330,460,"1665A8",.16);
            var rng=new Random(387);
            for(int j=0;j<230;j++){
                double x=rng.Next(540),y=rng.Next(960);
                if(j%13==0)Mark(x,y,7,"9F85EFFF");else Box(x,y,1.4,1.4,"8F8ED9F4");
            }
            for(int j=0;j<9;j++)Circle(399,27,57+j*42,"174A9BDE",1.2);
            Glow(345,75,110,92,violet,.22);
            Circle(345,75,33,"987C99CA");Circle(345,75,25,"7C8997E9",1.5);Badge(345,75,42,white);
            Rot(-24,345,75);g.DrawEllipse(null,new Pen(B("AF93EBFF"),1),new Point(345,75),54,12);Mark(393,69,12,ice);End();
            Latin("STAR RING    /    FLIGHT LOG",30,38,15,ice,"L");
            Type("飞行档案",29,88,37,white,true,"L");
            Plate(415,48,96,52,ice);Type("返回",463,74,19,white);
            Line(29,882,511,882,"447195B8");
            Type("Q / E  翻页    ·    I  返回整备",29,922,15,pale,false,"L");
        });
        Tile("PilotNav",490,310,delegate{
            string[] title={"纪录","星石","敌机","勋章","上局"};
            for(int k=0;k<5;k++)for(int j=0;j<5;j++){
                Move(98*j+2,k*62+4);
                if(k==j){
                    Box(0,0,94,54,Grad("225273","123852"),5);
                    Line(3,53,91,53,ice,2.8);
                }else Line(2,53,92,53,"3A4A85A4");
                Type(title[j],47,28,20,k==j?white:pale);
                End();
            }
        });
        Tile("PilotFile",257,160,delegate{
            string[] entries={"本地档案  ·  等待首次出击","已保存到本机","存档无法读取，已保护原文件","写入失败，进度暂存本局"};
            for(int j=0;j<4;j++)Type(entries[j],254,j*40+20,15,j>1?red:j==1?"72EABC":pale,true,"R");
        });
        Tile("PilotDigits",32,600,delegate{
            for(int i=0;i<10;i++)Latin(i.ToString(),16,i*60+30,49,"FFCE78");
        });
        Tile("PilotDash",20,8,delegate{Line(2,4,18,4,"4C7394",2.5);});
        Tile("PilotRecord",490,660,delegate{
            Plate(4,4,482,187,ice,"183D60");
            Glow(83,110,84,85,"58CBFD",.22);Circle(86,95,67,"4F85ECFD",1.2);Circle(86,95,57,"404CC4E2",1);
            Type("无尽最高波次",175,40,18,gold,true,"L");
            Line(173,110,462,110,"4F77A7C0");
            Type("累计击毁",175,135,16,pale,true,"L");Type("击败首领",334,135,16,pale,true,"L");
            Type("组合纪录",5,242,24,white,true,"L");Type("最高到达波次",482,242,16,ice,false,"R");
            Plate(4,276,482,310,"82A5BE");
            Type("主机 / 僚机",72,310,16,pale);
            for(int i=0;i<3;i++){
                int x=207+111*i,y=380+78*i;
                Type(new[]{"散射","激光","追踪"}[i],x,310,18,violet);
                WeaponIcon(i,34,y,35);Type(new[]{"机炮","激光","导弹"}[i],94,y,18,white);
                Line(19,y-39,472,y-39,"3A7B9CCF");
                Line(x-56,294,x-56,571,"387B9CCF");
            }
            Type("带着当前搭配进入无尽，即可刷新对应纪录",244,625,16,pale,false);
        });
        Tile("PilotPair",106,72,delegate{
            Box(1,1,104,70,Grad("233B5A","255468"),4,new Pen(B(ice),1.4));
            Mark(88,17,12,ice);
        });
        Tile("PilotElements",490,660,delegate{
            Type("元素收集",5,31,25,white,true,"L");
            Type("星石       / 5     星核       / 5",478,30,17,pale,true,"R");
            Type("A、B 均达 5 级凝聚星石   ·   无尽抽卡进化星核",244,637,15,pale,false);
        });
        string[] cores={"天雷星核","烈阳星核","碧海星核","重力星核","风暴星核"};
        string[] runetips={"连锁闪电，借风扩散传导","点燃目标，击毁后引爆周围","命中回复，溢出治疗转为护盾","叠加石化与斩杀，增加金币","牵引敌群，扩散另一种附魔"};
        string[] coretips={"雷暴领域反复传导电弧","微型太阳持续灼烧并引发连爆","潮汐领域周期恢复机体与护盾","重力场牵引并限制敌机移动","大型风暴持续聚怪并扩散附魔"};
        for(int i=0;i<5;i++)Tile("PilotBook"+i,490,324,delegate{
            for(int j=0;j<3;j++){
                Move(4,j*108+4);
                string c=j==0?dim:tones[i];
                Plate(0,0,482,100,c,j==2?"233250":"112843");
                if(j==2)Nucleus(i,56,50,96);
                else{if(j==0)g.PushOpacity(.38);Jewel(i,56,50,90);if(j==0)End();}
                Type(j==2?cores[i]:jewels[i],117,32,22,j==0?pale:c,true,"L");
                Type(j==2?coretips[i]:runetips[i],117,70,16,pale,false,"L");
                Type(new[]{"待凝聚","已收录","已进化"}[j],459,32,16,c,true,"R");
                End();
            }
        });
        Tile("CrownFoes",490,660,delegate{
            Type("敌机图鉴",5,31,25,white,true,"L");
            Type("已收录                / 10",479,31,17,pale,true,"R");
            Type("首次击毁后收录  ·  数字为累计击毁量",244,645,15,pale,false);
        });
        Tile("CrownEntry",490,160,delegate{
            for(int i=0;i<2;i++){
                Move(4,i*80+4);
                Plate(0,0,482,72,i==0?dim:gold,i==0?"102742":"402037");
                if(i==0){Circle(45,36,26,"61508AAF");Latin("?",45,36,29,dim);}
                else{Glow(45,36,45,42,gold,.31);Type("×",401,37,15,gold);}
                Type(i==0?"未识别信号":"星域主宰",92,23,19,i==0?pale:gold,true,"L");
                Type(i==0?"前往无尽第 100 波":"抗性轮转  ·  召唤护卫  ·  战场收缩",92,51,15,pale,false,"L");
                End();
            }
        });
        Tile("CrownSound",96,96,delegate{
            for(int i=0;i<2;i++){
                Move(3,i*48+4);
                Box(0,0,90,40,B("EF0C2039"),5,new Pen(B("844D86A3"),1));
                Move(23,20);PathF("M-12,-4 H-7 L1,-11 V11 L-7,4 H-12Z",B(i==0?ice:dim));
                if(i==0)PathF("M5,-5 Q10,0 5,5 M9,-9 Q18,0 9,9",null,ice,2);
                else PathF("M5,-6 L15,6 M15,-6 L5,6",null,red,2);
                End();Type(i==0?"音效":"静音",63,20,15,i==0?ice:pale);End();
            }
        });
        Tile("CrownTrack",494,34*9,delegate{
            string[] title={"战场压缩","护卫分裂","技能超频","复合装甲","星域主宰","护盾齐射","收缩再生","分裂超频","弹幕再生"};
            string[] detail={"限制横移","一分为二","急速齐射","三重强化","抗性轮转","护盾强化","装甲再生","极速齐射","弹幕强化"};
            for(int k=0;k<9;k++){
                Move(0,k*34);
                PathF("M0,0 H494 V24 L484,34 H10 L0,24Z",Grad(k==4?"F4631C26":"F22E1831","F50C142C"));
                string c=k==4?gold:k==1||k==3||k==7?violet:red;
                Sigil(3,17,17,c);Type(title[k],37,17,16,k==4?gold:white,true,"L");
                if(k!=4)Type(detail[k],482,17,14,c,true,"R");
                Box(128,13,278,8,"673348");End();
            }
        });
        Tile("CrownPhase",78,102,delegate{
            for(int k=0;k<3;k++)Type(new[]{"初临","召唤","终焉"}[k],39,k*34+17,16,new[]{white,gold,red}[k]);
        });
        Tile("CrownResist",113,200,delegate{
            for(int k=0;k<5;k++){
                Move(0,k*40+2);Box(0,0,111,36,B("E4051020"),4);
                Jewel(k,20,18,42);Type(runes[k]+"抗性",42,18,16,tones[k],true,"L");End();
            }
        });
        for(int i=0;i<2;i++)Tile("CrownWall"+i,160,690,delegate{
            if(i==1){Move(160,0);g.PushTransform(new ScaleTransform(-1,1));}
            Box(0,0,157,690,Grad("0F541743","5DBC244C",0));
            for(int j=-1;j<24;j++){
                Move(0,30*j);PathF("M0,60 L157,0 V8 L0,68Z",B("20EF496D"));End();
            }
            Line(157,0,157,690,"B5FF5360",2);Line(150,0,150,690,"AAFF436E",1);
            for(int j=0;j<6;j++){
                int y=64+113*j;
                Glow(148,y,23,70,"F93351",.65);
                Move(148,y);PathF("M-11,-12 L0,0 -11,12 M-18,-12 L-7,0 -18,12",null,"DEFAD79A",2.6);End();
                Line(157,y-24,157,y+24,"DCFFCC94",2.5);
            }
            if(i==1){End();End();}
        });
        Tile("PilotFoes",490,660,delegate{
            Type("敌机图鉴",5,31,25,white,true,"L");
            Type("已收录             / 9",479,31,17,pale,true,"R");
            Type("首次击毁后收录  ·  数字为累计击毁量",244,636,16,pale,false);
        });
        string[] foes={"拦截机","精英拦截机","炮艇","幻影","彗火","裂隙","重装巡洋舰","行星吞噬者","虚空星核"};
        string[] tactics={"横移点射","机体强化","扇形齐射","隐身干扰","预警后冲刺","跃迁突袭","扇形弹幕","两翼夹击","瞄准与扫射"};
        for(int i=0;i<9;i++)Tile("PilotFoe"+i,162,360,delegate{
            for(int j=0;j<2;j++){
                string c=j==0?dim:i>=6?gold:i>0?violet:ice;
                Move(4,j*180+4);
                Plate(0,0,154,172,c);
                Latin("0"+(i+1),12,18,13,c,"L");
                if(j==1){Type("×",101,19,14,c);Glow(77,67,56,56,c,.18);}
                else{Circle(77,64,30,"476A86AE");Latin("?",77,64,33,dim);}
                Type(j==1?foes[i]:"尚未击毁",77,122,18,j==1?white:pale);
                Type(j==1?tactics[i]:i>=6?"首领":i<=1?"常规编队":"特殊敌机",77,150,15,c,false);
                End();
            }
        });
        Tile("PilotMedals",490,660,delegate{
            Type("挑战勋章",5,31,25,white,true,"L");Type("已获得             / 6",479,31,17,pale,true,"R");
            Type("战机涂装",5,372,23,white,true,"L");Type("仅改变外观",479,372,16,pale,false,"R");
        });
        string[] award={"初次交锋","试飞王牌","元素初醒","三域征服者","五曜齐聚","星环共鸣"};
        string[] goal={"击毁 1 架敌机","通过六波试飞","凝聚首枚星石","通关三大星域","收集五种星石","单局集齐五核"};
        for(int k=0;k<6;k++)Tile("PilotMedal"+k,242,176,delegate{
            for(int j=0;j<2;j++){
                Move(4,j*88+4);
                string c=j==0?dim:gold;
                Plate(0,0,234,80,c,j==1?"34324A":"102740");
                if(j==1)Glow(42,37,45,41,gold,.28);
                Move(40,36);
                PathF("M-14,13 L-16,34 -4,28 0,15 5,28 17,34 14,12Z",B(j==1?"B67D43":"324362"));
                PathF("M0,-24 L22,-12 22,12 0,24 -22,12 -22,-12Z",Grad(j==1?"725D3D":"1D3351","112335"),c,1.5);
                if(k==0||k==1)Sigil(k,0,0,c);else if(k==2)Sigil(2,0,0,c);
                else if(k==3)Badge(0,0,27,c);else if(k==4){for(int n=0;n<5;n++){Rot(n*72);Mark(0,-10,13,c);End();}}
                else{Mark(0,0,31,c);Circle(0,0,13,c,1);}
                End();
                Type(award[k],81,26,19,j==0?pale:white,true,"L");
                Type(goal[k],81,56,15,c,false,"L");End();
            }
        });
        for(int k=0;k<3;k++)Tile("PilotSkin"+k,162,582,delegate{
            for(int j=0;j<3;j++){
                Move(4,j*194+4);
                string c=j==2?ice:j==1?gold:dim;
                Plate(0,0,154,186,c,j==2?"205271":"102844");
                Latin((k+1).ToString(),14,18,15,c);
                if(j==2)PathF("M121,15 L128,22 142,8",null,ice,3);
                Glow(77,63,59,59,c,j==0?.06:.32);
                Type(new[]{"白隼","朱鹤","星蚀"}[k],77,132,20,white);
                Type(j==0?k==1?"通关试飞":"通关三域":j==1?"点击装备":"已装备",77,163,15,c);
                End();
            }
        });
        Tile("PilotHint",484,168,delegate{
            string[] hints={"按 1、2、3 或点击切换涂装","已更换涂装，下一次起飞生效","朱鹤  ·  通过六波试飞解锁","星蚀  ·  击败第三域首领解锁"};
            for(int j=0;j<4;j++)Type(hints[j],242,j*42+21,16,j==0?pale:j==1?ice:gold);
        });
        Tile("PilotHistory",490,660,delegate{
            Type("上局战报",5,31,25,white,true,"L");
            Plate(4,68,482,166,ice);
            string[] labels={"到达波次","战斗秒数","击毁敌机","击败首领","星石总数","进化星核"};
            for(int i=0;i<6;i++){
                int x=25+i%3*160,y=94+i/3*82;
                Type(labels[i],x,y,16,pale,true,"L");
            }
            Type("有效伤害",4,273,21,white,true,"L");
            Plate(4,304,482,92,violet);
            for(int i=0;i<3;i++)Type(new[]{"主武器","双翼编队","元素与星核"}[i],25+i*160,330,16,accents[i],true,"L");
            Type("最终构筑",4,439,21,white,true,"L");
            for(int a=0;a<4;a++)Type(new[]{"火力","射速","数量","形态"}[a],265+62*a,440,15,pale);
            for(int j=0;j<2;j++)Plate(4,470+72*j,482,62,j==0?ice:violet);
            Type("战斗秒数不含菜单，进入无尽后重新计时",245,637,15,pale,false);
        });
        Tile("PilotEmpty",490,660,delegate{
            Circle(245,245,92,"66356DA8");Circle(245,245,72,"7772DDEE");Glow(245,246,123,123,ice,.25);
            Badge(245,245,98,ice);
            Type("等待首次出击",245,404,27,white);
            Type("击毁敌机后返回整备，在这里回顾战报",245,457,17,pale,false);
        });
        Tile("PilotMode",208,132,delegate{
            for(int j=0;j<3;j++)Type(new[]{"六波试飞","星域远征","无尽挑战"}[j],205,j*44+22,20,accents[j],true,"R");
        });
        Tile("PilotWeapons",160,312,delegate{
            for(int k=0;k<6;k++){
                WeaponIcon(k,25,k*52+26,38);
                Type(k<3?titles[k]:aux[k-3],52,k*52+26,18,white,true,"L");
            }
        });
        Tile("PilotThreat",494,34*18,delegate{
            string[] names={"弹幕强化","能量护盾","再生装甲","雷抗性","火抗性","水抗性","地抗性","风抗性","双星守卫"};
            for(int i=0;i<18;i++){
                int rule=i/2;
                bool danger=i%2!=0;
                string ink=rule<3?new[]{red,ice,"72F4B9"}[rule]:rule==8?gold:tones[rule-3];
                Move(0,i*34);
                PathF("M0,0 H494 V25 L485,34 H9 L0,25Z",Grad("F3271329","F50B152C"));
                Sigil(rule==8?1:3,18,17,ink);
                Type(names[rule],38,17,16,ink,true,"L");
                string phase=danger?"第二阶段":"第一阶段";
                if(rule==8)phase=danger?"单舰狂暴":"双舰联防";
                if(rule==1)phase=danger?"护盾破碎":"护盾吸收";
                if(rule>=3 && rule<8)phase="附魔减频";
                Type(phase,481,17,15,danger?gold:pale,true,"R");
                Box(128,13,278,8,"54293B");End();
            }
        });
        Tile("PilotResult",458,160,delegate{
            for(int i=0;i<2;i++){
                Move(5,i*80+4);
                Plate(0,0,448,72,i==0?red:gold);
                Type(i==0?"本次试飞已完成":"三域通关",24,24,18,white,true,"L");
                Type(i==0?"解锁涂装「朱鹤」   ·   返回整备后可装备":"解锁涂装「星蚀」   ·   返回整备后可装备",24,51,16,gold,true,"L");End();
            }
        });
    }
}

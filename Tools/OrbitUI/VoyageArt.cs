// HUD textures for the expedition. Geometry shares OrbitGraphics' 540x960 canvas.
using System;
using System.Windows;
using System.Windows.Media;
public static partial class OrbitGraphics {
    static readonly string[] regions={"近星防御区","破碎小行星带","星核禁区"};
    static readonly string[] targets={"重装巡洋舰","行星吞噬者","虚空星核"};
    static readonly string[] theme={ice,gold,violet};
    static readonly string[] clan={ice,violet,"68F4B8","FF887D",gold,"91B8FF"};
    static readonly string[] kinds={"主武器","僚机","通用","精英","宝箱","商店"};
    static void Sigil(int i,double x,double y,string color) {
        Move(x,y);
        switch(i) {
        case 0: PathF("M-2,12 V-10 L0,-15 2,-10 V12Z M-9,8 V-4 L-7,-9 -5,-4 V8Z M5,8 V-4 L7,-9 9,-4 V8Z",B(color));break;
        case 1: Badge(-7,2,16,color);Badge(7,-2,16,color);break;
        case 2: PathF("M0,-14 L11,0 0,14 -11,0Z M0,-9 L-6,0 0,9 6,0Z",B(color));Mark(0,0,10,color);break;
        case 3: PathF("M-14,-12 L-10,5 -3,11 -5,1Z M14,-12 L10,5 3,11 5,1Z M0,-10 L5,-3 0,4 -5,-3Z",B(color));break;
        case 4: PathF("M-12,-6 L0,-12 12,-6 V7 L0,13 -12,7Z M-12,-6 L0,0 12,-6 M0,0 V13",null,color,2);Mark(0,-6,10,color);break;
        default: PathF("M-13,-2 L-9,-10 H9 L13,-2 Q10,4 5,-1 Q0,4 -5,-1 Q-10,4 -13,-2Z M-10,3 V11 H10 V3 M-3,11 V5 H3 V11",null,color,2);break;
        }
        End();
    }
    static void RoutePanel(double h,string col){
        Box(6,6,474,h-12,Grad("FB10243B","FD060E20"),12,new Pen(B("A84F7899"),1.5));
        Line(110,6,376,6,col,2);Glow(243,25,200,86,col,.18);
    }
    static void RouteButton(double x,double y,double w,string label,bool active=true){
        Box(x,y,w,58,active?Grad("C9FFFF","57E1FC"):Grad("23364C","142438"),4,new Pen(B(active?ice:"67859C"),1.2));
        Type(label,x+w/2,y+29,20,active?"08223B":white);
    }
    static void VoyageArt(){
        Tile("NavLaunch",540,110,delegate{
            Box(0,0,540,110,Grad("071527","050E20"));
            Glow(351,55,190,52,ice,.24);
            Move(29,16);
            PathF("M12,0 H175 V72 H0 V12Z",Grad("182D47","0B1B34"),"7392AB");
            Type("六波试飞",88,25,21,white);Latin("ENTER",88,53,15,pale);
            Move(190,0);
            PathF("M0,0 H292 V57 L277,72 H0Z",Grad("CAFFFF","47D7FF"),"A5F9FF");
            for(int j=0;j<3;j++){Move(13+j*8,24);PathF("M0,0 L9,12 0,24 H6 L15,12 6,0Z",B("7B0D769C"));End();}
            Type("星域远征",135,36,28,"04213E");Box(215,21,32,30,null,4,new Pen(B("236185"),1.5));Latin("V",231,36,20,"083658");
            End();End();
        });
        Tile("NavChart",540,834,delegate{
            Box(0,0,540,834,Grad("FF081729","FF020D20"));
            Glow(14,180,420,310,"186AAF",.2);Glow(490,595,240,310,"604DAD",.19);
            for(int j=0;j<8;j++)Circle(270,424,49+64*j,"213978B8",1);
            var rnd=new Random(923);
            for(int j=0;j<145;j++){
                double x=rnd.Next(540),y=rnd.Next(834);
                if(j%7==0) Mark(x,y,5,"75CEEAFF");else Box(x,y,1,1,"9588CCFF");
            }
            Line(29,115,511,115,"976087B3");Line(29,115,134,115,ice,2);
            Type("航线选择",35,37,18,pale,true,"L");
            Circle(414,75,11,gold,2);Mark(414,75,15,gold);
            Type("本局金币",446,36,16,gold);
            for(int r=0;r<6;r++){
                int y=201+r*105;
                for(int a=0;a<3;a++)for(int b=0;b<3;b++){
                    if(Math.Abs(a-b)>1 || (r==0&&a!=1) || (r==5&&b!=1))continue;
                    Line(102+168*a,r==0?132:y-105,102+168*b,y,"A35680A7",1.55);
                }
            }
            Badge(270,137,25,ice);
            Line(46,784,494,784,"7D365D82");
            Type("点击亮起的节点，或按 1  /  2  /  3  选路",270,809,17,"D4EBFF");
        });
        Tile("NavSector",352,100*3,delegate{
            for(int i=0;i<3;i++){
                Move(0,100*i);
                Latin("S E C T O R    0"+(i+1)+"    /    0 3",111,21,15,theme[i],"L");
                Type(regions[i],4,62,32,white,true,"L");End();
            }
        });
        Tile("NavNodes",144,68*6,delegate{
            for(int i=0;i<6;i++){
                Move(0,i*68);
                PathF("M13,4 H140 V53 L130,64 H4 V14Z",Grad("FF162D47","FF0A1C36",0),"BD"+clan[i],1.4);
                Line(13,4,42,4,clan[i],2);
                Glow(32,34,34,28,clan[i],.25);
                Sigil(i,31,34,clan[i]);
                Type(kinds[i],89,34,21,white);End();
            }
        });
        Tile("NavVisit",144,68,delegate{
            PathF("M13,4 H140 V53 L130,64 H4 V14Z",B("342BFDCF"),"77FFDA",2);
            g.DrawEllipse(B("56F3C5"),null,new Point(129,10),12,12);
            PathF("M123,9 L128,14 135,6",null,"043129",2.8);
        });
        Tile("NavSelect",144,68,delegate{
            Glow(72,34,70,32,"66CBFF",.26);
            PathF("M13,3 H141 V53 L130,65 H3 V14Z",null,"A4F6FF",2.6);
            PathF("M61,1 L72,9 83,1Z",B(ice));
        });
        Tile("NavKey",32,3*32,delegate{
            for(int i=0;i<3;i++){
                Box(3,3+32*i,26,26,B("A5F6FF"),4);Latin((i+1).ToString(),16,16+32*i,18,"092339");
            }
        });
        Tile("NavTrace",184,3*110,delegate{
            for(int i=0;i<3;i++){
                Move(0,i*110);
                double x=i==0?176:8,xx=i==2?176:8;
                Line(x,2,xx,107,"4D4EFBDD",9);Line(x,2,xx,107,"79FFEB",3);End();
            }
        });
        Tile("NavBoss",310,92*3,delegate{
            for(int i=0;i<3;i++){
                Move(0,92*i);
                PathF("M18,5 H305 V74 L291,87 H5 V18Z",Grad("38263C","180F25",0),"FA8172",1.5);
                Glow(56,46,53,42,theme[i],.27);
                Latin("G U A R D I A N     /    0"+(i+1),103,27,14,"FF9A8D","L");
                Type(targets[i],103,58,24,white,true,"L");
                End();
            }
        });
        Tile("NavReady",480,42,delegate{
            Box(0,0,480,42,B("08172A"),2);Type("点击守关首领，或按 Enter 开战",240,21,17,gold);
        });
        Tile("NavBossKey",80,36,delegate{Box(2,3,76,30,B(ice),4);Latin("ENTER",40,18,17,"061E33");});
        Tile("NavHud",108,74*4,delegate{
            for(int i=0;i<4;i++){
                Move(0,i*74);Box(0,6,108,62,"071629");
                Type(i==3?"无尽波次":"星域 0"+(i+1),54,22,16,i==3?gold:theme[i]);
                if(i<3)Latin("/ 06",74,52,19,pale);End();
            }
        });
        Tile("NavThreat",494,34*6,delegate{
            for(int i=0;i<6;i++){
                Move(0,i*34);PathF("M0,0 H494 V25 L485,34 H9 L0,25Z",Grad("EE2C1324","DF130D23"));
                Sigil(3,17,17,red);Type(targets[i/2],36,17,16,"FFE5DD",true,"L");
                Type(i%2==0?"第一阶段":"第二阶段",481,17,15,i%2==0?"FFB2AA":gold,true,"R");
                Box(128,13,278,8,"54293B");End();
            }
        });
        Tile("NavGroup",248,36*6,delegate{
            for(int i=0;i<6;i++){
                Move(0,i*36);Box(0,1,248,34,Grad("CB0A1832","DD132A49",0),5);
                Sigil(i==4?3:i==5?2:i,25,18,i>=4?gold:clan[i]);
                string t=i==4?"高级奖励  ·  还可选两项":i==5?"高级奖励  ·  还可选一项":kinds[i]+"节点  ·  三选一";
                Type(t,141,18,16,white);End();
            }
        });
        Tile("NavHelp",410,46,delegate{
            Box(0,0,410,46,"0A1527");Type("Q / E 自选方向    ·    按 1 / 2 / 3 强化",205,23,17,pale);
        });
        Tile("NavShopHint",204,66,delegate{
            Box(0,0,204,66,B("101F34"),4);Type("商店可购买分支点",102,33,17,pale);
        });
        Tile("NavMeters",540,35,delegate{
            Box(0,0,540,35,"061124");
            Type("机体",32,17,15,"B4FBE9");Type("护盾",245,17,15,"B8DBFF");
            Box(58,13,145,8,"24394C");Box(271,13,145,8,"24394C");
            Latin("R",461,17,16,white);Type("整备",498,17,16,pale);
        });
        Tile("NavPack",215,5*34,delegate{
            for(int i=0;i<5;i++){
                Move(0,34*i);
                PathF("M0,1 H213 L203,32 H0Z",Grad("E70B1729","B208192B",0));
                Type("敌群",110,17,16,pale);
                Latin(new[]{"1 / 2","2 / 2","1 / 3","2 / 3","3 / 3"}[i],164,17,17,white);End();
            }
        });
        Tile("NavType",86,4*34,delegate{
            for(int i=0;i<4;i++){
                Move(0,34*i);Type(kinds[i],45,17,16,clan[i]);Line(79,8,79,26,"576783A0");End();
            }
        });
        ShopArt();
    }
    static void ShopArt(){
        Tile("NavShop",486,714,delegate{
            RoutePanel(714,gold);
            Sigil(5,49,52,gold);Type("星港商店",78,52,29,white,true,"L");
            Circle(349,52,10,gold,2);Mark(349,52,14,gold);
            Line(32,92,454,92,"685890C3");Type("装备强化",34,119,17,pale,true,"L");
            Type("每件限购一次",452,119,16,dim,false,"R");
            for(int i=0;i<5;i++){
                Move(32,146+83*i);
                string c=i<2?clan[i]:i==2?"71EDAE":i==3?ice:violet;
                PathF("M10,1 H422 V61 L411,72 H0 V12Z",Grad("FF192F48","FF0C1E36",0),"A7547DA2");
                Line(12,1,53,1,c,1.8);KeyCap(i+1,30,36,c);
                if(i>=2){
                    Type(new[]{"战地修复","补充护盾","指定分支"}[i-2],62,36,20,c,true,"L");
                    Type(new[]{"机体 +35","护盾 +20","分配 1 点"}[i-2],195,36,17,white,false,"L");
                }
                Circle(342,36,8,gold,1.8);Mark(342,36,11,gold);
                Latin(new[]{"50","60","40","30","100"}[i],382,36,20,gold);
                End();
            }
            RouteButton(32,620,185,"6   刷新   −20",false);RouteButton(231,620,223,"离开    ENTER");
        });
        Tile("NavOffer",260,6*62,delegate{
            for(int i=0;i<6;i++){
                Move(0,62*i);Type(i<3?"主武器":"僚机",0,31,20,i<3?ice:violet,true,"L");
                Type(new[]{"伤害 +1 级","攻速 +1 级","齐射 +1 级"}[i%3],132,31,17,white,false,"L");End();
            }
        });
        Tile("NavSold",107,56,delegate{Box(0,0,107,56,B("11243C"),3);Type("已售出",54,28,18,dim);});
        Tile("NavResult",418,5*46,delegate{
            string[] messages={"点击商品或按数字键购买","补给已装载","金币不足","已满级、已售出或无需补给","已刷新两件装备"};
            for(int i=0;i<5;i++)Type(messages[i],209,23+46*i,17,i==0?pale:i==2||i==3?red:"67F8C2");
        });
        Tile("NavCache",486,408,delegate{
            RoutePanel(408,gold);
            Latin("S A L V A G E",243,53,16,gold);
            Type("漂流宝箱",243,102,33,white);
            Glow(243,184,146,90,gold,.19);
            Move(243,186);Scale(2.85);Sigil(4,0,0,gold);End();End();
            RouteButton(75,312,336,"领取    ENTER");
        });
        Tile("NavPrize",416,3*48,delegate{
            string[] text={"获得 120 金币","修复 45 机体，补满护盾并获得 40 金币","获得 3 点分支强化"};
            for(int i=0;i<3;i++)Type(text[i],208,24+i*48,i==1?19:22,gold);
        });
        Tile("NavVictory",486,510,delegate{
            RoutePanel(510,gold);
            Glow(243,84,175,84,gold,.16);Badge(243,81,80,gold);
            Type("三域远征完成",243,168,35,white);Latin("E X P E D I T I O N    C L E A R",243,208,15,gold);
            Type("累计击毁",198,258,20,pale,false);
            Type("继承当前装备  ·  无尽每波随机三选一",243,310,17,pale,false);
            RouteButton(52,346,382,"进入无尽    ENTER");
            Type("结算并返回整备    R",243,451,18,white);
        });
    }
}

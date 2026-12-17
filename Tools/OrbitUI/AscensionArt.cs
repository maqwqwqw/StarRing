// Endless refit plates. All measurements are in HUD space before supersampling.
using System;
using System.Windows.Media;
public static partial class OrbitGraphics {
    static void Nucleus(int k,double x,double y,double width){
        string c=tones[k];
        Move(x,y);Scale(width/128);
        Glow(0,0,64,64,c,.85);
        Circle(0,0,48,"92"+c,1.7);
        for(int j=0;j<6;j++){
            Rot(j*60);
            PathF("M-20,-43 L0,-59 20,-43 0,-48Z",Grad("FFF9E5",c),c,1);
            PathF("M-13,-40 L0,-50 13,-40 0,-42Z",B("13213F"));
            Mark(0,-48,12,white);
            End();
        }
        Jewel(k,0,0,99);End();End();
    }
    static void AscensionArt(){
        string[] names={"天雷星核","烈阳星核","碧海星核","重力星核","风暴星核"};
        string[] traitsCore={"雷暴领域 · 连锁传导","微型太阳 · 燃烧连爆","潮汐领域 · 回复与护盾","重力领域 · 牵引减速","大型风暴 · 聚怪扩散"};
        for(int k=0;k<5;k++)Tile("AscCore"+(k+1),128,128,delegate{Nucleus(k,64,64,128);});
        Tile("AscIon",192,900,delegate{
            var spectrum=new LinearGradientBrush();
            spectrum.StartPoint=new System.Windows.Point(0,.5);spectrum.EndPoint=new System.Windows.Point(1,.5);
            string[] haze={"00805AFF","243C4EFF","757750FF","137A35FF","28A753FF","43AD88FF","B1C5FFFF"};
            double[] keys={0,.05,.12,.17,.31,.44,.5};
            for(int i=0;i<keys.Length;i++){
                spectrum.GradientStops.Add(new GradientStop(C(haze[i]),keys[i]));
                if(i!=6)spectrum.GradientStops.Add(new GradientStop(C(haze[i]),1-keys[i]));
            }
            PathF("M0,0 H192 V778 L100,898 H92 L0,778Z",spectrum);
            for(int i=0;i<2;i++){
                if(i==1){Move(192,0);g.PushTransform(new ScaleTransform(-1,1));}
                PathF("M24,0 V754 L95,893",null,"A594BBFF",2);
                PathF("M36,0 V747 L95,893",null,"53FDCEFF",2);
                PathF("M62,0 V808 L95,893",null,"7286A9FF",2);
                for(int j=0;j<5;j++){
                    Move(23,59+j*155);
                    PathF("M-6,34 L0,-14 6,34 0,12Z",B("C0DAFFFF"));
                    Mark(0,-15,16,white);Glow(0,-15,18,42,"C793FF",.8);End();
                }
                if(i==1){End();End();}
            }
            Line(96,0,96,894,"60BEEDFF",14);Line(96,0,96,894,white,7);
            Glow(96,860,67,39,"E6AAFF",.8);Mark(96,871,48,white);
        });
        Tile("AscPanel",486,728,delegate{
            RoutePanel(728,violet);
            Glow(402,62,130,85,"714BBC",.24);
            Latin("ENDLESS   /   REFIT",32,30,13,violet,"L");
            Type("无尽工坊",31,61,30,white,true,"L");
            Type("五核共鸣",449,31,15,pale,true,"R");
            Type("增幅",188,61,15,pale,true,"L");
            for(int i=0;i<5;i++){
                int cx=282+i*38;
                Circle(cx,61,15,"546888",1.2);
                Type(runes[i],cx,61,15,dim);
                if(i!=4)Line(cx+16,61,cx+22,61,"546888",1.3);
            }
            Box(26,91,434,46,B("90031023"),5,new Pen(B("334AA8F2"),1));
            for(int j=0;j<3;j++){
                int x=26+j*145;
                string ink=accents[j];
                if(j>0)Line(x,103,x,125,"4067869C");
                if(j==0)Sigil(2,x+22,114,ink);
                if(j==1){Mark(x+22,115,22,ink);Mark(x+29,106,9,white);}
                if(j==2){Move(x+22,114);PathF("M0,-12 L9,-6 7,6 0,12 -7,6 -9,-6Z",Grad("FFF4CE",gold));Line(0,-9,0,9,"B67028",1.4);End();}
                Type(new[]{"改装点","星砂","核晶"}[j],x+41,114,16,ink,true,"L");
            }
            Line(30,596,456,596,"466D92AF");
            Type("Q / E   切页       ·       数字键或点击选择       ·       余额保留至本局结束",243,707,13,pale);
        });
        Tile("AscTabs",432,144,delegate{
            for(int p=0;p<3;p++)for(int i=0;i<3;i++){
                Move(i*144,p*48+2);
                if(p==i){
                    Box(1,0,142,44,Grad("193252","264E6C"),4);
                    Line(7,43,137,43,accents[i],2.4);
                }
                Type(new[]{"主武器","双翼编队","星核熔铸"}[i],72,22,19,p==i?white:dim);
                End();
            }
        });
        for(int k=0;k<5;k++)Tile("AscRune"+k,432,304,delegate{
            string c=tones[k];
            for(int state=0;state<4;state++){
                Move(1,3+state*76);
                Box(0,0,430,70,Grad(state==2?"253958":"142B46","0B192D",12),6,new Pen(B((state==2?"B8":"3A")+c),1.2));
                Latin((k+1).ToString(),17,35,16,pale);
                if(state==2)Nucleus(k,59,35,72);
                else{if(state!=1)g.PushOpacity(.42);Jewel(k,59,35,69);if(state!=1)End();}
                Type(state==2?names[k]:jewels[k],104,22,20,state==0||state==3?pale:c,true,"L");
                Type(state==3?"分支满级后自动凝聚":state==0?"凝聚后可进化为"+names[k]:traitsCore[k],104,49,15,pale,false,"L");
                Line(300,13,300,57,"50638CB3");
                Type(new[]{"凝聚星石","进化星核","全核增幅","武器附魔"}[state],364,23,17,state==1?gold:white);
                Type(state==3?"A5  +  B5":state==1?"1  核晶":"10  星砂",364,49,15,state==1?gold:violet);
                End();
            }
        });
        Tile("AscStats",432,310,delegate{
            for(int j=0;j<3;j++){
                Move(1,4+j*104);
                Box(0,0,430,94,Grad("193653","0B1A30",12),6,new Pen(B("644F90BE"),1.2));
                Latin((j+1).ToString(),18,47,17,pale);
                Circle(61,47,26,"62"+accents[j]);
                if(j==1){
                    for(int a=0;a<3;a++){Move(52+8*a,47);PathF("M-4,-11 L4,0 -4,11",null,accents[j],3);End();}
                }else Sigil(j==0?0:1,61,47,accents[j]);
                Type(new[]{"火力","射速","数量与形态"}[j],101,30,21,white,true,"L");
                Latin("LV",242,30,15,pale,"L");
                Line(299,16,299,78,"496284A8");
                End();
            }
        });
        Tile("AscUpgrade",118,180,delegate{
            for(int j=0;j<3;j++){
                Move(59,30+60*j);
                Type(new[]{"强化","突破","已达上限"}[j],0,j==2?0:-13,19,new[]{ice,gold,dim}[j]);
                if(j<2)Type("1 改装点",0,15,15,pale);
                End();
            }
        });
        string[] effects={"每级增加 10% 基础伤害","每级增加 8% 基础射速","突破射速加成  +6%","突破射速加成  +11%","突破射速加成  +15%","突破射速加成  +18%","突破射速加成  +20%","增加一道火力","下一阶  ·  扇形弹幕","扇形 → 环形弹幕","环形弹幕","下一阶  ·  巨型光束","巨型 → 扇形光束","扇形光束","下一阶  ·  集束导弹","集束 → 分裂导弹","分裂导弹","下一阶  ·  展翼编队","编队 → 双护航舰","双护航舰"};
        Tile("AscEffect",198,36*effects.Length,delegate{
            for(int i=0;i<effects.Length;i++)Type(effects[i],2,18+i*36,16,pale,false,"L");
        });
        Tile("AscTips",432,70,delegate{
            Type("单项达到 5 级后开放突破",216,22,18,gold);
            Type("火力可持续提升    ·    射速逐级衰减    ·    形态两阶",216,51,15,pale);
        });
        string[] tips={"精英击破    ·    已补充改装点和 10 星砂","首领击破    ·    获得核晶、改装点和 10 星砂","改装点不足    ·    击败精英与首领可获得","已达上限    ·    可继续提升火力","改装完成    ·    下次出击自动生效","请先将该武器的 A、B 附魔升至 5 级","星砂不足    ·    每 5 波补充 10 星砂","星石已入轨    ·    消耗 1 核晶可进化","核晶不足    ·    无尽每 10 波首领掉落","星核已激活    ·    集齐五核开启共鸣","五核共鸣    ·    每 7 秒清弹并联合攻击","全核增幅    ·    领域伤害和共鸣伤害提高 10%"};
        Tile("AscMessage",440,38*tips.Length,delegate{
            for(int j=0;j<tips.Length;j++)Type(tips[j],220,j*38+19,16,j==3||j==2||j==5||j==6||j==8?"FF9F77":j==0||j==1||j==10?gold:ice);
        });
        Tile("AscContinue",432,128,delegate{
            RouteButton(1,3,430,"前往商店      ENTER");RouteButton(1,67,430,"继续挑战      ENTER");
        });
        Tile("AscResonance",252,42,delegate{
            Box(0,0,252,42,Grad("EA0A122B","A91E2B59",0),6);
            for(int i=0;i<5;i++)Mark(17+17*i,19,20,tones[i]);
            Type("五核共鸣",99,19,17,gold,true,"L");Type("增幅",182,19,14,pale,true,"L");
        });
    }
}

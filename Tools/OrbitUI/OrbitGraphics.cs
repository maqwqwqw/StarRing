// Vector elements of the Star Ring cockpit. Run Build.ps1 on Windows, with Microsoft YaHei installed.
// Coordinates use 540 x 960 logical pixels. The actual ships are separate Unreal texture assets.
using System;
using System.IO;
using System.Globalization;
using System.Windows;
using System.Windows.Media;
using System.Windows.Media.Imaging;

public static partial class OrbitGraphics {
    static DrawingContext g;
    static string dir;
    static string filter;
    const string ice="71EEFF", white="F2FBFF", pale="ADC7E1", dim="7796B6", gold="FFC370", red="FF6B63", violet="C9A4FF";
    static readonly string[] accents={ice, violet, gold};
    static readonly string[] titles={"脉冲机炮","穿透激光","爆裂导弹"};
    static readonly string[] traits={"连续射击","直线穿透","范围爆破"};
    static readonly string[] aux={"散射子弹","双激光","追踪导弹"};
    static readonly string[] secondaryTraits={"扇形覆盖","双翼穿透","自动锁定"};
    static Color C(string hex) {return (Color)ColorConverter.ConvertFromString("#"+hex);}
    static Brush B(string hex) {return new SolidColorBrush(C(hex));}
    static LinearGradientBrush Grad(string a,string b,double degree=90) {return new LinearGradientBrush(C(a),C(b),degree);}
    static void Box(double x,double y,double w,double h,Brush b,double radius=0,Pen p=null) {g.DrawRoundedRectangle(b,p,new Rect(x,y,w,h),radius,radius);}
    static void Box(double x,double y,double w,double h,string col) {Box(x,y,w,h,B(col));}
    static void PathF(string path,Brush fill,string stroke=null,double width=1) {g.DrawGeometry(fill,stroke==null?null:new Pen(B(stroke),width),Geometry.Parse(path));}
    static void Line(double x,double y,double xx,double yy,string color,double w=1) {g.DrawLine(new Pen(B(color),w),new Point(x,y),new Point(xx,yy));}
    static void Circle(double x,double y,double r,string color,double w=1) {g.DrawEllipse(null,new Pen(B(color),w),new Point(x,y),r,r);}
    static void Glow(double x,double y,double rx,double ry,string color,double amount=1) {
        var a=C(color); var b=a; b.A=0;
        var rad=new RadialGradientBrush(a,b);
        rad.GradientStops.Add(new GradientStop(Color.FromArgb((byte)(a.A*.28),a.R,a.G,a.B),.46));
        rad.Opacity=amount;
        g.DrawEllipse(rad,null,new Point(x,y),rx,ry);
    }
    static void Move(double x,double y) {g.PushTransform(new TranslateTransform(x,y));}
    static void Rot(double angle,double x=0,double y=0){g.PushTransform(new RotateTransform(angle,x,y));}
    static void Scale(double factor){g.PushTransform(new ScaleTransform(factor,factor));}
    static void End() {g.Pop();}
    static Geometry Word(string text,double size,bool bold,string font) {
        var face=new Typeface(new FontFamily(font),FontStyles.Normal,bold?FontWeights.Bold:FontWeights.Normal,FontStretches.Normal);
        #pragma warning disable 618
        return new FormattedText(text,CultureInfo.GetCultureInfo("zh-CN"),FlowDirection.LeftToRight,face,size,Brushes.White).BuildGeometry(new Point(0,0));
        #pragma warning restore 618
    }
    // Type is aligned on the actual ink bounds so Chinese and Latin glyphs share an optical baseline.
    static void Type(string text,double x,double y,double size,string color,bool bold=true,string align="C",string font="Microsoft YaHei UI") {
        var glyph=Word(text,size,bold,font); var r=glyph.Bounds;
        Move(x-r.X-(align=="L"?0:align=="R"?r.Width:r.Width*.5),y-r.Y-r.Height*.5);
        g.DrawGeometry(B(color),null,glyph);End();
    }
    static void Latin(string text,double x,double y,double size,string color,string align="C"){
        Type(text,x,y,size,color,true,align,"Bahnschrift");
    }
    static void Mark(double x,double y,double w,string color) {
        Move(x,y);Scale(w/20);
        PathF("M 0,-10 L 1.9,-1.9 10,0 1.9,1.9 0,10 -1.9,1.9 -10,0 -1.9,-1.9 Z",B(color));End();End();
    }
    static void Tile(string name,int w,int h,Action draw,int scale=2) {
        if(filter!="" && !name.StartsWith(filter)) return;
        var v=new DrawingVisual();
        using(g=v.RenderOpen()){Scale(scale);draw();End();}
        var bmp=new RenderTargetBitmap(w*scale,h*scale,96,96,PixelFormats.Pbgra32);bmp.Render(v);
        var file=new PngBitmapEncoder();file.Frames.Add(BitmapFrame.Create(bmp));
        using(var s=File.Create(Path.Combine(dir,"T_"+name+".png")))file.Save(s);
    }
    static void Space() {
        Tile("Drift",512,1024,delegate{
            var rnd=new Random(722);
            for(int i=0;i<180;i++){
                double x=4+rnd.NextDouble()*504, y=8+rnd.NextDouble()*1008;
                string col=i%5==0?"FFE0B2":i%3==0?"95DCFF":"DDE4FF";
                double r=.38+.92*Math.Pow(rnd.NextDouble(),3);
                if(i%13==0) {Glow(x,y,3,3,col,.45); Mark(x,y,3,col);}
                else g.DrawEllipse(B(col),null,new Point(x,y),r*.7,r);
            }
        },1);
        Tile("Ion",96,192,delegate{
            Glow(48,55,48,53,"379FFF",.64);
            Glow(48,91,28,92,"2988FF",.8);
            Glow(48,71,18,70,"27FCFF",.95);
            PathF("M 35,39 Q 48,27 61,39 L 48,164 Z",Grad("F6F4FFFF","004ACFFF"));
            PathF("M 40,39 L 56,39 48,98 Z",Grad("FFFFFF","1989FFFF"));
            Glow(48,42,47,5,"FBFFFF",.9);
        });
        Tile("Pulse",64,144,delegate{
            Glow(32,61,31,53,"148BFF",.95);Glow(32,64,16,60,"2AF6FF");
            PathF("M 25,51 Q32,12 39,51 L32,136 Z",Grad("EAFFFF","007CFAFF"));
            Box(29,39,6,30,B("FFFFFF"),3);
        });
        Tile("Laser",64,128,delegate{
            string[] col={"004B26F4","99894FFF","FFDAD0FF","FFFFFFFF","FFDAD0FF","99894FFF","004B26F4"};
            double[] pos={0,.32,.435,.5,.565,.68,1};
            var beam=new LinearGradientBrush(C(col[0]),C(col[6]),0);
            for(int k=1;k<6;k++)beam.GradientStops.Add(new GradientStop(C(col[k]),pos[k]));
            Box(0,0,64,128,beam);
        });
        Tile("Rocket",64,144,delegate{
            Glow(32,65,32,60,"FF7F16");Glow(32,83,17,60,"FFC737");
            PathF("M 24,66 L40,66 32,139 Z",Grad("FFFFFF","00E83D12"));
            PathF("M32,15 L40,34 40,49 47,64 39,60 32,68 25,60 17,64 24,49 24,34Z",Grad("FFFBD5","ED6514"));
            PathF("M32,19 L35,33 32,59 29,33Z",B("FFFFFF"));
        });
        Tile("Ember",64,64,delegate{
            Glow(32,32,32,32,"FF2116");Glow(32,32,21,21,"FF4513");
            Circle(32,32,11,"FF3214",5);Circle(32,32,9,"FFE076",3);
            g.DrawEllipse(B("FFFFED"),null,new Point(32,32),6.2,6.2);
            Glow(32,32,29,3,"FF7851",.65);
        });
        Tile("Impact",256,256,delegate{
            Move(128,128);Glow(0,0,115,115,"FF4611");Glow(0,0,54,54,"FFB330");
            Circle(0,0,63,"9CFF873D",2);Circle(0,0,67,"42FFFAD0");
            var rnd=new Random(41);
            for(int i=0;i<33;i++){Rot(rnd.NextDouble()*360);double reach=56+rnd.NextDouble()*68; Line(0,reach*.57,0,reach,i%2==0?gold:"FD6835",rnd.NextDouble()*3);End();}
            Glow(0,0,128,6,"FFF7BC");Mark(0,0,102,"FFF1B7");Glow(0,0,42,42,"FFFFFF");End();
        });
        Tile("Arc",64,256,delegate{
            Glow(32,128,32,128,"783EFF",.75);
            string d="M32,0 L37,43 21,83 41,118 28,151 38,165 26,203 32,256";
            PathF(d,null,"7E7A33FF",16);PathF(d,null,"B69D63FF",9);PathF(d,null,"FFF7FF",4);
        });
    }
    static void Badge(double x,double y,double size,string color) {
        Move(x,y);Scale(size/40);
        PathF("M0,-20 L6,-5 20,6 8,4 0,12 -8,4 -20,6 -6,-5 Z M0,-8 L-4,1 0,4 4,1 Z",B(color));
        PathF("M-13,7 L0,15 13,7 0,20 Z",B(color));End();End();
    }
    static void LogoWord(string word,double x,double y,double h,double w) {
        var logo=Word(word,90,true,"Microsoft YaHei UI");var r=logo.Bounds;
        Move(x,y);g.PushTransform(new SkewTransform(-13,0));
        g.PushTransform(new ScaleTransform(w/r.Width,h/r.Height));Move(-r.X-r.Width/2,-r.Y-r.Height/2);
        for(int i=6;i>=1;i--){
            Move(0,i);g.DrawGeometry(B(i>4?"07162A":"1276A3"),new Pen(B("0B1E38"),3),logo);End();
        }
        var shine=Grad("FFFFFF","8EDFFF");
        shine.GradientStops.Add(new GradientStop(C("FAFFFF"),.5));
        shine.GradientStops.Add(new GradientStop(C("B9DEF8"),.52));
        g.DrawGeometry(shine,new Pen(B("E7FAFF"),1.6),logo);
        End();End();End();End();
    }
    static void Cockpit() {
        Tile("Insignia",480,188,delegate{
            Glow(240,81,239,80,"001227",.97);Glow(240,81,210,69,"1889CC",.35);
            PathF("M 133,117 C -4,119 181,18 363,23 C 443,25 369,64 319,80 C 348,63 405,28 355,28 C 220,26 27,112 133,117 Z",Grad("9EF8FF","2E86CF",10));
            PathF("M 61,127 Q 176,138 355,88 Q 225,133 84,133 Z",Grad("0083EAFF","EDFFFF",0));
            LogoWord("星环",160,80,71,151);
            LogoWord("元素战机",326,91,47,159);
            Glow(318,31,67,7,"35E1FF"); Mark(318,31,34,"F6FCFF");
            Line(65,151,137,151,"756DDDFE");Line(343,151,415,151,"756DDDFE");
            Mark(142,151,8,ice);Mark(338,151,8,ice);
            Latin("S   T   A   R      R   I   N   G",240,151,17,"DDF9FF");
        });
        Tile("OrbitDial",400,400,delegate{
            Move(200,200);
            Glow(0,0,197,197,"1A96C9",.4);
            Circle(0,0,145,"395AE9FF",1.2);Circle(0,0,169,"4867C8EC",1);
            Circle(0,0,183,"185EBDE9");
            for(int i=0;i<120;i++) {
                Rot(i*3);
                Line(0,-172,0,i%10==0?-185:(i%2==0?-179:-176),i%10==0?"A470E8FA":"4356B8EC",i%10==0?2:1);
                End();
            }
            for(int i=0;i<3;i++) {
                Rot(i*120);
                PathF("M0,-190 A190,190 0 0 1 117,-150",null,"876ADFFF",2);
                PathF("M0,-153 A153,153 0 0 1 141,-59",null,"565AE6FF",1.5);
                Mark(0,-190,11,ice);Glow(0,-190,10,10,ice,.65);End();
            }
            End();
        });
        Tile("Hangar",540,568,delegate{
            Box(0,0,540,568,Grad("00061124","FE040C1C"));
            Box(0,36,540,532,Grad("62041123","BE061225"));
            for(int k=0;k<2;k++){
                double y=44+187*k;
                string col=k==0?ice:violet;
                if(k==0)Badge(44,y,24,col);
                else {Badge(37,y+2,14,col);Badge(52,y-3,14,col);}
                Type(k==0?"主武器":"僚机副武器",67,y,20,white,true,"L");
                double a=k==0?143:183;
                Line(a,y,328,y,"705086A6");Line(a,y,a+32,y,col,1.6);
                Type(k==0?"按 1 / 2 / 3 选择":"按 4 / 5 / 6 选择",507,y,16,"C6DDF1",true,"R");
            }
            Glow(270,455,250,96,"07BADA",.34);
            Move(29,423);
            PathF("M14,0 L482,0 482,58 468,72 0,72 0,14 Z",Grad("A7FBFF","27CDF0"),"B0FFFF",1.5);
            PathF("M14,1 L325,1 270,71 0,71 0,14 Z",Grad("66FFFFFF","00FFFFFF",0));
            PathF("M-4,31 L-4,5 2,-1 10,-1 M486,42 L486,67 480,73 473,73",null,ice,2);
            for(int i=0;i<3;i++){
                Move(i*10,0);
                PathF("M26,24 L35,36 26,48 32,48 41,36 32,24Z",B(i==2?"BA04688F":"5504688F"));
                PathF("M430,24 L439,36 430,48 436,48 445,36 436,24Z",B(i==0?"BA04688F":"5504688F"));End();
            }
            Type("出  击",202,35,31,"04223C");
            Box(257,21,76,30,null,5,new Pen(B("A50B4860"),1.6));Latin("ENTER",295,36,17,"063B54");
            End();
            Type("WASD 或方向键移动    ·    自动开火",270,532,16,pale,false);
        });
        for(int i=0;i<6;i++) {
            Tile("Kit"+i,152,132,delegate{Kit(i,false);});
            Tile("Equipped"+i,152,132,delegate{Kit(i,true);});
        }
    }
    static void Icon(int k,string color,double x,double y,double size) {
        Move(x,y);Scale(size/64);
        Glow(0,0,50,44,color,.24);
        var silver=Grad(white,color);
        if(k==0){
            Rot(30);
            for(int i=-1;i<=1;i++) {
                Move(i*15,Math.Abs(i)*10-6);
                PathF("M-5,-9 L0,-23 5,-9 5,8 -5,8 Z",silver);
                PathF("M-5,11 L5,11 5,15 -5,15 Z",B(color));
                Line(0,18,0,27,color,1.8);End();
            } End();
        }else if(k==1){
            Rot(36);
            PathF("M-7,29 L-2,-27 1,-32 5,29 Z",silver);
            Line(-13,-7,-13,23,color,1.8);Line(11,2,11,20,color,1.8);
            Glow(0,-16,32,18,color,.88);Mark(0,-15,37,white);
            PathF("M-20,2 Q-14,17 12,6 Q25,0 17,-8",null,color,2);
            End();
        }else if(k==2){
            Rot(38);
            PathF("M-9,9 L-9,-8 Q-8,-21 0,-32 Q8,-21 9,-8 L9,9 Z",silver);
            PathF("M-12,-3 L-19,11 -19,20 -12,14Z M12,-3 L19,11 19,20 12,14 Z M-6,13 L0,33 6,13 Z",B(color));
            Circle(0,-9,4.3,"875134",2.3);End();
        }else if(k==3){
            for(int i=0;i<3;i++){Move(0,i*16-18);PathF("M-25,0 L0,-12 25,0 25,10 0,-2 -25,10 Z",silver);End();}
        }else if(k==4){
            PathF("M0,-30 L26,-20 24,6 Q18,23 0,32 Q-18,23 -24,6 L-26,-20Z",null,color,3.6);
            PathF("M-5,-14 L5,-14 5,-5 14,-5 14,5 5,5 5,14 -5,14 -5,5 -14,5 -14,-5 -5,-5Z",silver);
        }else{
            PathF("M3,-31 L-21,5 -4,5 -12,32 23,-9 5,-9 17,-31 Z",silver);
            PathF("M-15,-20 L-29,2 -23,2 M22,4 L13,18",null,color,2);
        }
        End();End();
    }
    static void WeaponIcon(int i,double x,double y,double size) {
        if(i<3){Icon(i,accents[i],x,y,size);return;}
        Move(x,y);Scale(size/60);string col=accents[i-3];
        Glow(0,0,40,35,col,.22);
        if(i==3){
            for(int j=-1;j<=1;j++){
                Rot(j*39,0,22);
                PathF("M-4,-9 L0,-23 4,-9 4,1 -4,1 Z",Grad(white,col));
                Line(0,5,0,15,col,2); End();
            }
            Mark(0,24,12,white);
        }else if(i==4){
            Rot(26);
            for(int j=-1;j<=1;j+=2){
                Move(j*10,0);
                PathF("M-4,23 L0,-25 4,23 Z",Grad(white,col));
                Mark(0,-14,22,white);Glow(0,-13,15,10,col,.7);End();
            }End();
        }else{
            Move(7,-4);Circle(0,0,19,col,2);
            for(int j=0;j<4;j++){Rot(j*90);Line(0,13,0,26,col,2);End();}
            Mark(0,0,12,white);End();
            PathF("M-27,26 Q-13,26 -8,14 L-13,13 -1,4 -2,19 -6,16 Q-12,30 -27,26Z",B(white));
        }
        End();End();
    }
    static void Kit(int i,bool active) {
        string col=accents[i%3];
        string shape="M13,2 L150,2 150,117 137,130 2,130 2,13 Z";
        PathF(shape,Grad(active?"F71B3D57":"E715243B","F3071326"),active?col:"806892BC",active?2.5:1.1);
        if(active){
            g.PushClip(Geometry.Parse(shape));
            Glow(76,67,106,120,col,.18);Glow(76,130,93,25,col,.48);End();
            PathF("M114,2 L150,2 150,38Z",B(col));
            PathF("M130,13 L135,18 144,8",null,"072039",2.6);
            Line(45,129,107,129,white,2.4);
        }
        Box(11,11,23,23,B(active?col:"243952"),4);
        Latin((i+1).ToString(),22.5,22.5,16,active?"081628":white);
        WeaponIcon(i,76,38,46);
        Type(i<3?titles[i]:aux[i-3],76,80,20,active?white:"D6E4F6");
        Type(i<3?traits[i]:secondaryTraits[i-3],76,107,15.5,active?col:pale,false);
    }
    static void Battle() {
        Tile("Instruments",540,107,delegate{
            Box(0,0,540,107,Grad("FB030C1B","00050F21"));
            PathF("M0,0 H540 V74 H361 L348,87 H21 L9,75 H0 Z",Grad("DF081427","E8091B30"));
            PathF("M0,75 H9 L21,87 H348 L361,74 H540",null,"9C5485A7");
            Line(28,87,98,87,ice,2);
            Line(255,20,255,66,"4B7DADCF");Line(366,20,366,62,"4B7DADCF");
            Type("机体",23,29,16,"CAFCF2",true,"L");Type("护盾",23,59,16,"CEDFFF",true,"L");
            Box(68,24,166,10,"24394C");Box(68,54,166,10,"24394C");
            Type("波次",310,23,15,pale,false);Latin("/ 06",330,54,20,"9CB4CA");
            Type("敌机",410,22,15,pale,false);Type("击毁",485,22,15,pale,false);
            Line(447,21,447,56,"3659809D");
        });
        Tile("Armor",166,10,delegate{Box(0,0,166,10,Grad("19BCA4","7DFFE4",0));Box(0,0,166,2,"81CDFFF4");});
        Tile("Shield",166,10,delegate{Box(0,0,166,10,Grad("4482FF","8CD9FF",0));Box(0,0,166,2,"73E6FFFF");});
        Tile("Divisions",166,42,delegate{
            for(int i=1;i<10;i++){Box(16.6*i-1,1,2,10,"B008192B");Box(16.6*i-1,31,2,10,"B008192B");}
        });
        Tile("Counter",1200,36,delegate{
            for(int i=0;i<=24;i++)Latin(i.ToString("D2"),24+i*48,18,30,white);
        });
        Tile("Console",540,92,delegate{
            Box(0,0,540,92,Grad("00051125","FD051125"));
            PathF("M0,11 H155 L166,18 H540 V92 H0 Z",B("EC09182B"));
            PathF("M0,11 H155 L166,18 H540",null,"A355789B");
            Box(0,11,58,2,ice);
            Line(153,30,153,78,"60497698");Line(405,30,405,78,"60497698");
            for(int k=0;k<2;k++){
                double y=39+31*k;
                Type("伤",169,y,14,gold);Type("速",251,y,14,ice);Type("量",333,y,14,violet);
            }
            Line(471,28,471,82,"50497698");
        });
        Tile("Armaments",144,192,delegate{
            for(int i=0;i<6;i++){
                double y=16+32*i;
                WeaponIcon(i,28,y,23);
                Type(i<3?titles[i]:aux[i-3],94,y,17,white);
            }
        });
        Tile("Pips",58,144,delegate{
            for(int i=0;i<6;i++){
                Move(0,i*24);
                for(int j=0;j<5;j++)Box(j*11+2,6,7,12,B(j<i?"D7F8FF":"324762"),1);
                End();
            }
        });
        Tile("Frenzy",128,28,delegate{
            PathF("M0,0 H128 L116,28 H0 Z",B("DA41231C"));
            Icon(3,gold,19,14,15);Type("火力爆发",73,14,16,gold);
        });
        Tile("Electric",114,28,delegate{
            PathF("M0,0 H114 L102,28 H0 Z",B("D824143B"));
            Icon(5,violet,19,14,18);Type("雷附魔",65,14,16,violet);
        });
        for(int i=0;i<2;i++){
            Tile("Threat"+i,494,34,delegate{
                PathF("M0,0 H494 V25 L485,34 H9 L0,25 Z",Grad("EF190F1E","D01C101D"));
                PathF("M16,9 L7,24 25,24 Z",B(red));Latin("!",16,18,10,"100912");
                Type("重装巡洋舰",34,17,16,"FFDAD5",true,"L");
                Type(i==0?"第一阶段":"第二阶段",480,17,15,i==0?"FFA79A":gold,true,"R");
                Box(128,13,278,8,"54293B");
            });
        }
        Tile("BossBar",452,8,delegate{Box(0,0,452,8,Grad("E62E48","FF9861",0));Box(0,0,452,2,"ABFFE4DC");});
        Tile("Alert",270,480,delegate{

            var mask=new RadialGradientBrush(C("00000000"),C("FFFF1E13"));
            mask.GradientStops.Add(new GradientStop(C("00000000"),.74));
            Box(0,0,270,480,mask);
        },1);
    }
    static void Modal() {
        string[] tabs={"主武器","僚机","通用"};
        string[] tint={ice,violet,gold};
        for(int page=0;page<3;page++){
            Tile("Upgrade"+page,484,590,delegate{
                PathF("M30,8 H454 L476,30 V560 L454,582 H30 L8,560 V30 Z",Grad("FF11253B","FE060F20"),"AF5995B9",1.5);
                string highlight=tint[page];
                Line(127,9,357,9,highlight,2);Glow(242,28,209,104,highlight,.17);
                Badge(121,58,30,highlight);Badge(363,58,30,highlight);
                Type("选择强化",242,58,30,white);
                for(int i=0;i<3;i++){
                    bool on=page==i;
                    Move(35+142*i,105);
                    PathF("M8,0 H130 V36 L122,44 H0 V8 Z",B(on?"33"+highlight:"DA182D46"),on?highlight:"684C718C",on?1.6:1);
                    Type(tabs[i],65,22,19,on?highlight:pale);
                    if(on) Line(36,43,94,43,highlight,2);
                    End();
                }
                string[] skills=page==2 ? new string[]{"爆发","战地修复","元素研修"} : new string[]{"伤害强化","攻速强化","齐射强化"};
                string[] explain={"下一波前 8 秒，主副武器伤害提高 50%","恢复 35 点机体和 20 点护盾","本次分支强化额外获得 1 点"};
                string[] cols={gold,page==2?"6AF8C5":ice,violet};
                for(int i=0;i<3;i++){
                    Move(35,174+111*i);string col=cols[i];
                    PathF("M10,0 H414 V86 L404,96 H0 V10 Z",Grad("ED1B324D","ED102137",0),"80628DAE");
                    Line(1,20,1,76,col,2);
                    if(page==2 || i==0)Icon(i+3,col,41,47,41);
                    else if(i==1) {
                        Circle(41,48,18,col,2);
                        Line(41,48,53,36,white,3);
                        Line(41,20,41,27,col,3);Line(34,20,48,20,col,3);Mark(41,48,11,col);
                    }else Icon(0,col,41,47,46);
                    Type(skills[i],78,28,20,col,true,"L");
                    if(page==2)Type(explain[i],78,67,15.6,"E6F4FF",false,"L");
                    Box(369,13,28,28,B("28112337"),4,new Pen(B("8D90ACCF"),1));
                    Latin((i+1).ToString(),383,27,18,white);End();
                }
                Type("Q / E 切换类别      1 / 2 / 3 选择一项",242,536,17,pale,true);
            });
        }
        for(int stat=0;stat<3;stat++){
            Tile("Progress"+stat,308,228,delegate{
                int step=stat==0?10:stat==1?8:1;
                string unit=stat==2?" 路":"%";
                for(int i=0;i<=5;i++){
                    Move(0,38*i);
                    Latin("Lv."+i,1,19,17,pale,"L");
                    for(int j=0;j<5;j++)Box(50+11*j,12,7,14,B(j<i?tint[stat]:j==i?white:"36516E"),1);
                    string before="+"+(step*i)+unit;
                    string after=i==5?"已满级":"+"+(step*(i+1))+unit;
                    Type(before,153,19,16,pale);
                    if(i<5)PathF("M196,19 H219 M213,13 L219,19 213,25",null,"AADFFE",2);
                    Type(after,270,19,17,white);
                    End();
                }
            });
        }
        for(int i=0;i<2;i++){
            Tile(i==0?"Clear":"Defeat",460,384,delegate{
                string col=i==0?ice:"FF9575";
                PathF("M30,8 H430 L452,30 V350 L430,372 H30 L8,350 V30 Z",Grad("F9112238","FF070E1F"),"A16287A8",1.5);
                Line(116,9,344,9,col,2);
                Glow(230,89,214,84,col,.13);
                Badge(230,76,60,col);Circle(230,76,43,"66"+col);
                Line(76,76,171,76,"96"+col);Line(289,76,384,76,"96"+col);
                Type(i==0?"近星防御区肃清":"战机坠毁",230,160,34,white);
                Latin(i==0?"S E C T O R    C L E A R":"S I G N A L    L O S T",230,201,15,col);
                Type("本局击毁",203,249,18,pale,false);
                Box(70,298,320,48,B("20"+col),4,new Pen(B("93"+col),1.5));
                Type("按 R 返回整备",230,322,19,col);
            });
        }
    }
    static readonly string[] tones={"C393FF","FF8052","64DBFF","FFCB68","54F2B0"};
    static readonly string[] runes={"雷","火","水","地","风"};
    static readonly string[] jewels={"雷鸣星石","焚烬星石","沧澜星石","磐岩星石","风眼星石"};
    static void Jewel(int i,double x,double y,double w){
        Move(x,y);Scale(w/100);string c=tones[i];
        Glow(0,0,49,49,c,.82);
        Circle(0,0,36,"AA"+c,1.5);
        Rot(-25);PathF("M-41,0 A41,12 0 1 0 41,0 A41,12 0 1 0 -41,0",null,"C0"+c,1.8);End();
        PathF("M0,-35 L26,-10 21,13 0,35 -21,13 -26,-10Z",Grad(c,"10284A"),white,1.6);
        PathF("M0,-35 L-15,-7 -26,-10Z M0,-35 L15,-7 -15,-7Z M0,35 L-12,10 -21,13Z M15,-7 L26,-10 21,13Z",B("99FFFFFF"));
        PathF("M-15,-7 L0,-25 15,-7 12,10 0,26 -12,10Z",Grad("172047","240D29"));
        PathF("M-15,-7 L-26,-10 -21,13 -12,10Z M0,35 L12,10 21,13Z",B(c));
        if(i==0)PathF("M1,-17 L-10,3 -1,3 -5,17 11,-5 1,-5 6,-17Z",B(white));
        if(i==1)PathF("M-8,9 Q-12,2 -4,-4 L-4,1 Q1,-5 -2,-14 Q14,0 7,10 L1,14 Q6,6 0,2 Q-6,8 -3,13Z",B(white));
        if(i==2)PathF("M0,-15 C-2,-7 -18,8 0,13 C18,8 2,-7 0,-15Z M-5,0 Q-4,6 1,7 Q-7,9 -5,0Z",B(white));
        if(i==3)PathF("M0,-13 L11,8 -11,8 Z M0,-4 L-4,4 4,4Z",B(white));
        if(i==4)PathF("M-11,0 Q11,-17 7,-2 M-9,7 Q5,-2 10,3 M-4,11 Q6,5 8,9",null,white,3);
        Mark(-17,-18,18,white);Mark(20,15,11,white);End();End();
    }
    static void Gems(){
        for(int i=0;i<5;i++)Tile("Gem"+(i+1),112,112,delegate{Jewel(i,56,56,112);});
        Tile("Ripple",256,256,delegate{
            Move(128,128);
            Circle(0,0,101,"1DFFFFFF",18);Circle(0,0,108,"BEFFFFFF",2);
            Circle(0,0,93,"6AFFFFFF",1.6);Glow(0,0,113,113,"FFFFFF",.24);
            for(int j=0;j<6;j++){Rot(60*j);Mark(0,-108,16,white);PathF("M-70,-76 Q-48,-104 -9,-104 Q-46,-96 -70,-76Z",B("ACFFFFFF"));End();}
            End();
        });
    }
    static readonly string[] details={"闪电逐个传导，同一敌机只命中一次","持续灼烧，点燃的目标可引发连爆","命中时概率修复机体，溢出可转盾","减速目标，叠加石化并提高金币收益","扩散伤害，牵引敌机并传递另一种元素"};
    static readonly string[] skill={"连锁闪电","范围烈焰","修复与护盾","重力场","旋风聚怪"};
    static readonly string[] branchA={"传导次数","灼烧强度","修复增幅","石化斩杀","元素扩散"};
    static readonly string[] branchB={"传导伤害","死亡爆炸","溢出转盾","额外收益","风场牵引"};
    static readonly string[] tipA={"每级增加 1 次传导","每级增加 2 点灼烧伤害","每级多回复 2 点机体","三次命中后石化普通敌机","扩散另一元素，增强伤害"};
    static readonly string[] tipB={"每级增加 10% 基础倍率","引爆并点燃附近敌机","每级转化 20% 溢出治疗","每级额外获得 2 枚金币","提升扩散范围与吸力"};
    static void KeyCap(int i,double x,double y,string color){
        Box(x-12,y-12,24,24,B("30213351"),3,new Pen(B("A0"+color),1.2));
        Latin(i.ToString(),x,y,16,color);
    }
    static void RuneBase(string title){
        PathF("M27,5 H459 L480,26 V662 L459,683 H27 L6,662 V26 Z",Grad("FF10233B","FF060F20"),"B46290B0",1.4);
        Glow(243,39,219,85,ice,.145);Line(115,6,371,6,ice,2);
        Type(title,243,53,29,white);
        Badge(116,52,26,ice);Badge(370,52,26,ice);
    }
    static void RuneArt(){
        for(int k=0;k<2;k++)Tile("RunePick"+k,486,688,delegate{
            RuneBase(k==0?"主武器附魔":"僚机附魔");
            Type("选择一种元素，附魔保留至本局结束",243,97,16,pale,false);
            for(int i=0;i<5;i++){
                Move(32,130+i*102);
                string col=tones[i];
                PathF("M10,0 H422 V79 L411,90 H0 V10Z",Grad("EF1A2D47","E30B182D",0),"785D88A9",1);
                Line(0,19,0,70,col,2);Jewel(i,43,45,69);
                Type(runes[i]+"元素",89,26,21,col,true,"L");
                Type(jewels[i],194,26,16,white,true,"L");
                Type(details[i],89,63,15.8,"D4E6FC",false,"L");
                KeyCap(i+1,393,25,col);End();
            }
            Type("点击卡片或按 1 – 5 选择",243,653,16,pale,false);
        });
        Tile("RuneForge",486,688,delegate{
            RuneBase("分支强化");
            Type("两条分支升至 5 级时，自动凝聚星石",243,91,16,pale,false);
            Type("剩余点数",40,127,16,ice,true,"L");
            Type("金币",348,127,16,gold,true,"L");
            for(int i=0;i<2;i++){
                Move(32,150+208*i);
                Type(i==0?"主武器":"僚机",8,18,18,i==0?ice:violet,true,"L");
                Line(0,41,422,41,"604386AB");
                for(int j=0;j<2;j++){
                    Move(0,50+j*72);
                    PathF("M9,0 H422 V54 L413,63 H0 V9Z",Grad("EC1B3048","C60D1C33",0),"806E94B2");
                    KeyCap(i*2+j+1,25,31,white);End();
                }End();
            }
            PathF("M43,578 H229 V636 H32 V589Z",Grad("FF2C2940","FF211E35"),gold);
            KeyCap(5,53,607,gold);
            Type("50 金币换 1 点",145,607,17,gold);
            PathF("M244,578 H454 V624 L442,636 H244Z",Grad("C3FFFF","58E4FE"));
            Type("自动分配",306,607,19,"05213A");
            Latin("ENTER",400,607,16,"0A3D5B");
            Type("点数用完自动出击，自动分配优先主武器",243,658,15,pale,false);
        });
        for(int k=0;k<2;k++)Tile("RuneNoBuy"+k,202,64,delegate{
            Box(0,0,202,64,"081124");
            PathF("M14,3 H199 V61 H3 V14Z",B("101D30"),"446182");
            Type(k==0?"兑换需 50 金币":"点数已足够",101,32,16,"99AEC6");
        });
        Tile("RuneLocked",424,196,delegate{
            Box(0,0,424,196,B("FF0C192D"),6,new Pen(B("87537CA4"),1));
            Badge(212,56,42,"6992C0");Type("僚机附魔",212,106,21,pale);
            Type("第二波清场后开放",212,144,16,"9DB6D5",false);
        });
        Tile("RuneBranch",338,1000,delegate{
            for(int i=0;i<5;i++){
                Move(0,i*200);
                Jewel(i,23,18,39);
                Type(jewels[i],48,18,18,tones[i],true,"L");Type(skill[i],319,18,16,pale,false,"R");
                for(int j=0;j<2;j++){
                    Type(j==0?branchA[i]:branchB[i],2,70+j*72,19,tones[i],true,"L");
                    Type(j==0?tipA[i]:tipB[i],2,95+j*72,15,"CDDFEF",false,"L");
                }
                End();
            }
        });
        Tile("RuneLevel",134,264,delegate{
            for(int i=0;i<6;i++){
                Move(0,i*44);Latin("Lv."+i,2,22,16,i==5?gold:white,"L");
                for(int j=0;j<5;j++)Box(43+j*17,15,13,14,B(j<i?(i==5?gold:ice):"334F68"),1);
                End();
            }
        });
        Tile("RuneMini",48,160,delegate{
            for(int i=0;i<5;i++){Jewel(i,15,i*32+16,31);Type(runes[i],39,i*32+16,16,tones[i]);}
        });
        Tile("RuneBadge",312,280,delegate{
            for(int i=0;i<5;i++){
                Move(0,i*56);Box(0,2,312,52,Grad("DB08152C","E3162940",0),3);
                Line(17,2,295,2,tones[i],1);Jewel(i,34,28,50);
                Type(jewels[i]+" 已凝聚",73,28,22,tones[i],true,"L");End();
            }
        });
        Tile("RuneWallet",105,30,delegate{
            Box(0,0,105,30,Grad("D2091325","99091625",0),4);
            Circle(20,15,9,gold,2);Mark(20,15,13,gold);
        });
        Tile("RuneKeys",90,30,delegate{
            Box(0,0,90,30,B("BD091225"),3);
            Latin("R",18,15,16,white);Type("整备",54,15,16,pale);
        });
    }
    static void Focus() {
        Tile("Focus",200,76,delegate{
            Box(2,2,196,72,Grad("2639CAFF","0C91E9FF"),2);
            PathF("M1,14 V1 H13 M187,1 H199 V14 M1,62 V75 H13 M187,75 H199 V62",null,"C0E6FDFF",1.5);
        });
    }
    [STAThread] public static void Main(string[] args){
        CultureInfo.CurrentCulture=CultureInfo.InvariantCulture;
        dir=args[0];filter=args.Length>1?args[1]:"";
        Directory.CreateDirectory(dir);
        Space();Cockpit();Battle();Modal();Focus();Gems();RuneArt();VoyageArt();FieldArt();AscensionArt();PilotArt();
    }
}

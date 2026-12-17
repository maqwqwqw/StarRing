// 540 x 960 HUD and combat sprite art. All coordinates here are logical pixels.
using System;
using System.Windows;
using System.Windows.Media;
public static partial class OrbitGraphics {
    static readonly string[] fieldColors={"FFCA5D","63D9FF","FF9250","69F997","FFE665","FF86BE","62F9EC","CC97FF"};
    static readonly string[] fieldTitles={"星币","护盾","爆发","修复","超频","磁吸","净空","共鸣"};
    static void PickupIcon(int k,double x,double y,double size) {
        string c=fieldColors[k];
        Move(x,y);Scale(size/128.0);
        Glow(0,0,64,64,c,.44);
        var rim=Grad(white,c,76);
        if(k==0) {
            g.DrawEllipse(Grad("FFF5BC","B56111"),new Pen(B("FFFBBB"),3),new Point(),37,37);
            g.DrawEllipse(Grad("8A3E09","E59929"),new Pen(B("FFCB47"),2),new Point(),28,28);
            Mark(0,0,48,"FFFFB7");Mark(-25,-25,23,white);
        } else {
            PathF("M-22,-43 H22 L43,-22 V22 L22,43 H-22 L-43,22 V-22Z",Grad("2B4459","03112D"),c,4);
            PathF("M-18,-36 H18 L36,-18 V18 L18,36 H-18 L-36,18 V-18Z",Grad("47011A39","7F"+c),"A9"+c,2);
            Glow(0,0,30,31,c,.42);
            PathF("M-17,-44 H17 L13,-39 H-13 Z M-17,44 H17 L13,39 H-13Z",B("ECFCFF"));
            switch(k){
            case 1:
                PathF("M0,-25 L23,-16 Q23,13 0,27 Q-23,13 -23,-16 Z M0,-16 V16 Q13,6 15,-11 Z",rim);break;
            case 2:
                PathF("M-6,-27 L-21,4 H-4 L-9,29 22,-7 H5 L17,-27 Z",rim);break;
            case 3:
                PathF("M-8,-24 H8 V-8 H24 V8 H8 V24 H-8 V8 H-24 V-8 H-8Z",rim);break;
            case 4:
                PathF("M-23,8 L0,-8 23,8 V22 L0,6 -23,22Z M-23,-12 L0,-28 23,-12 V1 L0,-15 -23,1Z",rim);break;
            case 5:
                PathF("M-24,-23 H-10 V-13 H-24Z M10,-23 H24 V-13 H10Z M-24,-8 H-10 V3 Q0,20 10,3 V-8 H24 V4 C20,34 -20,34 -24,4Z",rim);break;
            case 6:
                Circle(0,0,22,"E1FFFF",5);Mark(0,0,37,white);
                Rot(45);Box(-3,-31,6,12,c);Box(-3,19,6,12,c);End();break;
            case 7:
                PathF("M0,-28 L18,0 0,28 -18,0 Z M0,-15 L-9,0 0,15 9,0Z",rim);
                PathF("M-18,-16 L-28,0 -18,16 M18,-16 L28,0 18,16",null,white,4);break;
            }
            Mark(31,-32,21,white);
        }
        End();End();
    }
    static void FieldArt(){
        for(int i=0;i<8;i++)Tile("FieldDrop"+i,128,128,delegate{PickupIcon(i,64,64,128);});
        for(int k=0;k<2;k++)Tile("FieldCue"+k,256,256,delegate{
            string c=k==0?"FF4538":"C767FF";
            Move(128,128);Glow(0,0,123,123,c,.32);
            Circle(0,0,114,c,3);Circle(0,0,101,"B9"+c,2);
            for(int i=0;i<32;i++){
                Rot(11.25*i);Line(0,-110,0,i%4==0?-92:-104,c,i%4==0?4:2);
                if(i%8==0)PathF("M-10,-86 L0,-69 10,-86Z",Grad("FFFFFF",c));
                End();
            }
            if(k==0){Circle(0,0,29,"DAFF5835",4);Latin("!",0,0,38,"FFD9B1");}
            else {Rot(45);Box(-18,-18,36,36,null,0,new Pen(B(c),5));End();Mark(0,0,34,white);}
            End();
        });
        Tile("FieldNote",210,7*46,delegate{
            string[] notes={"护盾  +20","爆发  8 秒","修复  +25","超频  10 秒","磁吸  全场回收","净空  弹幕清除","元素共鸣  10 秒"};
            for(int i=0;i<7;i++){
                Move(0,46*i);string c=fieldColors[i+1];
                PathF("M15,3 H210 V43 H0 Z",Grad("7707142A","F5102036",0));
                Line(205,4,205,42,c,2);
                PickupIcon(i+1,37,23,45);Type(notes[i],64,23,18,c,true,"L");End();
            }
        });
        Tile("FieldTimers",102,3*34,delegate{
            int[] ids={2,4,7};
            for(int i=0;i<3;i++){
                int k=ids[i];Move(0,i*34);
                Box(1,1,100,32,B("E80B172D"),4);
                PickupIcon(k,18,17,35);Type(fieldTitles[k],38,14,15,fieldColors[k],true,"L");
                Box(37,26,58,3,"244060");End();
            }
        });
        Tile("FieldAlert",210,4*36,delegate{
            string[] labels={"炮艇   ·   扇形齐射","幻影   ·   干扰锁定","彗火   ·   避开红圈","裂隙   ·   闪现齐射"};
            string[] cc={gold,ice,"FF9270",violet};
            for(int i=0;i<4;i++){
                Move(0,i*36);PathF("M0,2 H210 V34 H10 Z",Grad("2106172D","EC091930",0));
                Mark(29,18,19,cc[i]);Type(labels[i],120,18,17,cc[i]);End();
            }
        });
    }
}

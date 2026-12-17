"""Render original mono effects locally with the standard library."""
from array import array
from math import sin, exp, pi, tanh
from pathlib import Path
from random import Random
import wave

OUT=Path(__file__).resolve().parents[2]/"ArtSource"/"Audio"
OUT.mkdir(parents=True,exist_ok=True)
HZ=44100
def score(name,seconds,notes,noise=()):
    rng=Random(441)
    samples=[0.0]*round(HZ*seconds)
    for start,freq,end,length,level,slope in notes:
        phase=0.0
        for i in range(round(HZ*start),min(len(samples),round(HZ*(start+length)))):
            t=i/HZ-start
            phase+=2*pi*(end+(freq-end)*exp(-t*slope))/HZ
            env=min(t*260,1.)*exp(-3.9*t/length)*min(1.,max(0.,(length-t)*80))
            samples[i]+=level*env*(sin(phase)+.14*sin(phase*2.013)+.04*sin(phase*3.01))
    for start,length,level,cut in noise:
        z=0
        for i in range(round(HZ*start),min(len(samples),round(HZ*(start+length)))):
            t=i/HZ-start
            z+=cut*(rng.uniform(-1.,1.)-z)
            samples[i]+=z*level*min(t*400,1.)*exp(-6*t/length)
    # Short offset echoes give each cue a tail without extending the looping gameplay.
    for offset,amount in ((.071,.13),(.118,.08)):
        delay=round(offset*HZ)
        for i in range(len(samples)-1,delay,-1):
            samples[i]+=amount*samples[i-delay]
    signal=[tanh(x)*min(1.,(len(samples)-i)/(HZ*.025)) for i,x in enumerate(samples)]
    peak=max(map(abs,signal))
    with wave.open(str(OUT/("S_"+name+".wav")),"wb") as output:
        output.setparams((1,2,HZ,0,"NONE","NONE"))
        output.writeframes(array("h",(round(x*24000/peak) for x in signal)).tobytes())

score("Alert",1.56,[(0,255,66,1.24,.82,9),(0,93,107,1.4,.47,4),
                   (.08,442,440,.47,.42,8),(.35,440,440,.53,.39,8),(.62,655,659,.82,.34,8)],[(0,.87,1.3,.06)])
score("Rift",.92,[(0,110,610,.51,.48,7),(.12,331,130,.74,.35,9),(.21,109,70,.68,.9,5),
                   (.18,883,870,.67,.22,3)],[(.15,.63,.7,.27)])
score("Collapse",1.32,[(0,400,61,1.12,.92,32),(.17,195,49,.9,.86,12),(.31,122,45,.93,.55,8)],
                      [(0,.24,.96,.73),(.08,1.0,1.8,.12),(.24,.7,.9,.19)])
score("Spark",.20,[(0,680,96,.125,.45,58),(.005,166,68,.17,.72,33)],[(0,.115,.9,.55)])
score("Chime",.73,[(t,f,f,.55,.53,1) for t,f in ((0,660),(.068,880),(.14,1320))])
score("Concord",1.33,[(i*.073,f*1.02,f,.94,.47,13) for i,f in enumerate([220,330,440,554.37,659.25,880])],[(0,.48,.42,.18)])
score("Throne",2.1,[(0,130,52,1.8,.92,3),(0,84,83,1.7,.56,3),(.2,220,165,1.3,.45,3),
                    (.45,440,330,1.35,.38,5),(.72,720,660,1.35,.38,8),(.75,150,55,1.22,.7,22)],[(0,1.35,1.12,.08),(.72,.64,.65,.31)])

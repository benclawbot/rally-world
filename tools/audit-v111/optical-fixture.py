import math,json
def sm(a,b,x):t=max(0,min(1,(x-a)/(b-a)));return t*t*(3-2*t)
def before(z,x,y):
 w=1.9+z*.17
 fan=math.exp(-(x/w)**2*2.1)*math.exp(-((y+.021*z)/(1.+z*.024))**2*2.5)
 spot=math.exp(-((abs(x)-.67)/(1.35+.055*z))**2*2.2)*math.exp(-((y+.022*z)/(1.+.019*z))**2*2.1)
 return sm(-.42,.9,z)*(fan*.65+spot)/(1+z*z*.00072)*(1-sm(90,164,z))
def after(z,x,y):
 ax=abs(x);f=(max(ax-.67,0.)/(1.65+.22*z),(y+.056*z)/(.82+.058*z));s=((ax-.67-.018*z)/(1.10+.074*z),(y+.018*z)/(.60+.034*z))
 fan=math.exp(-2.05*sum(q*q for q in f));spot=math.exp(-2.08*sum(q*q for q in s));inc=(y-.12)/max(3,z);kick=.010+.020*sm(.05,.65,x/max(3,z));cut=1.-.83*sm(kick-.007,kick+.026,inc)
 return sm(-.42,.9,z)*(fan*.67+spot*1.03)*cut/(1+z*z*.00070)*(1-sm(90,164,z))
samples=[]
for z in [3,5,10,20,40,60,90,130]:
 row={'distance':z}
 for label,x,y in [('center',0,-.80),('left lane',-3.25,-.80),('right verge',3.25,-.80),('above road',0,3),('left high',-6,1),('right high',6,1)]:
  row[label]={'before':round(before(z,x,y),5),'after':round(after(z,x,y),5)}
 samples.append(row)
# Maintains long reach and cutoff ahead; no change to chassis transform itself.
print(json.dumps({'unit':'relative incident contribution before spectral RGB and weather lamp intensity','samples':samples},indent=2))

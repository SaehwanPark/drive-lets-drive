"""Untrained comparison. Only PCM, the common rig sweep set and shuffled
physical candidates cross stdin. There is no vehicle ID, case or telemetry."""
import sys,json,base64
import numpy as np
from scipy.ndimage import maximum_filter1d
from scipy.signal import butter,sosfilt
RATE=48000
T=np.arange(.15,2.9,.075)
FFT=12000
EPS=1e-14

def db(x):
  return 10*np.log10(np.maximum(x,EPS))

def schedule(f):
  action,a,b,_,camera=f
  if action=='shift':
    return np.where(T<1.45,a+(b-a)*T/1.45,b*.617+460*(T-1.45))
  rpm=a+(b-a)*T/3
  if action=='pass':
    speed=12
    gap=(1.5-T)*speed
    rpm*=1+speed*gap/np.hypot(3,gap)/343
  return rpm

def windows(x):
  n=round(.15*RATE)
  return np.stack([x[round(t*RATE)-n//2:round(t*RATE)+n//2] for t in T])

def ear(x):
  right=db(np.mean(x*x,axis=0))
  return right[1]-right[0]

def extract(pcm,fixtures):
  x=np.frombuffer(base64.b64decode(pcm),'<i2').astype(float).reshape(-1,2)/32768
  if x.shape!=(144000,2) or np.max(abs(x))<.0001:return None
  mono=x.mean(axis=1)
  frames=windows(mono)
  p=abs(np.fft.rfft(frames*np.hanning(frames.shape[1]),n=FFT,axis=1))**2
  maxima=maximum_filter1d(p,5,axis=1)
  m=np.max(p[:,6:220],axis=1)
  def sample(freq):
    return maxima[np.arange(len(T)),np.rint(freq*FFT/RATE).astype(int)]
  def compare(freq):
    raw=np.stack([sample(freq*s) for s in (.972,1,1.028)])
    return raw.max(axis=0)
  def match(item):
    n,f=item
    freq=schedule(f)*n/120
    first=compare(freq)
    second=compare(freq*2)
    return np.median(db(first/m).clip(-28,0))+.16*np.median(db(second/m).clip(-28,0))+.25*np.mean(db(first/m).clip(-28,0))
  n,f=max([(n,f) for n in [4,6] for f in fixtures],key=match)
  fundamental=schedule(f)*n/120
  ref=compare(fundamental)
  def ratio(k):
    return np.median(db(compare(fundamental*k)/np.maximum(EPS,ref)))
  high=sosfilt(butter(4,[1500,7300],btype='bandpass',fs=RATE,output='sos'),x,axis=0)
  level=db(np.mean(windows(high)**2,axis=(1,2)))
  body=db(np.mean(frames**2,axis=1))
  # The room and the road use the same two head turns in all cockpit takes.
  turn=.5*(ear(high[19200:48000])-ear(high[96000:124800]))
  if f[4]!='cockpit' or abs(turn)<1.5:turn=0.
  tail=0.
  if f[0]=='lift':
    tail=np.max(level[(T>=.9)&(T<=1.08)])-np.median(level[(T>1.35)&(T<1.7)])
  return dict(cylinders=n,fit=match((n,f)),half=ratio(.5),second=ratio(2),odd=ratio(1.5),
              air=np.median(level-body),turn=turn,release=tail,lift=f[0]=='lift',
              decay=np.percentile(body,85)-np.percentile(body,15),crest=np.percentile(level-body,90))

def distance(a,physical):
  cylinders,cc,layout,location,induction,peak=physical
  if cylinders==0:
    # Smooth rotor tones without a coherent four-stroke comb.
    return 16 if a['fit']>-8 or a['half']>-26 else 4
  if cylinders!=a['cylinders']:return 24
  boosted=induction in ('parallel','sequential','single','assisted')
  # First-order amplitude imbalance of successive groups of three.
  # Even collectors cancel the half-order. Two isolated groups, opposing
  # banks and an intake immediately behind the ear retain progressively more.
  fraction={'line':.065,'vee':.55,'flat':.29}[layout]
  if layout=='line' and induction=='parallel':fraction=.18
  if induction=='assisted':fraction=.32
  half=20*np.log10(fraction)
  air=-21.+(peak-6500)/900-(cc/cylinders-450)/130
  if induction=='fan':air+=2.5
  if induction=='assisted':air+=5
  second={'line':-9.,'vee':-7.,'flat':-5.}[layout]
  odd={'line':-25.,'vee':-17.,'flat':-13.}[layout]
  if boosted:second-=2
  # Compare broad predicted ranges, not an engine recording or a stored
  # synthetic fingerprint. A noise tail comes after, not before, a lift.
  loss=((a['half']-half)/5)**2+((a['second']-second)/8)**2+((a['odd']-odd)/10)**2
  loss+=((a['air']-air)/12)**2+((a['crest']-air-4)/15)**2
  if a['turn']:
    loss+=float(np.sign(a['turn'])!=(1 if location=='front' else -1))*8
  if a['lift']:
    loss+=((a['release']-(11 if boosted else 4))/5)**2+((a['decay']-7)/6)**2
  return loss

def classify(raw,fixtures,standards):
  features=extract(raw,fixtures)
  if features is None:return [None,[],{}]
  found=sorted((round(float(distance(features,s)),5),i) for i,s in enumerate(standards))
  low,choice=found[0]
  if low>=12 or found[1][0]-low<.04:choice=None
  return [choice,found[:3],{k:round(float(v),3) for k,v in features.items()}]
if __name__=='__main__':
  samples,fixtures,standards=json.load(sys.stdin)
  print(json.dumps([classify(v,fixtures,standards) for v in samples],allow_nan=False))

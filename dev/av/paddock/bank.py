"""Master the menu & starting-grid one-shots from the same 48 kHz game stems."""
import sys, hashlib, random, json, subprocess
from pathlib import Path
import numpy as np
import pyloudnorm as loudness
from scipy.io import wavfile
from scipy.signal import butter,sosfilt
sr=48000
t=np.arange(60000)/sr
meter=loudness.Meter(sr)
root=Path(sys.argv[1])
d=root/'starter'
def ramp(a,b):
 return np.minimum(1,np.maximum(0,(t-a)/(b-a)))
def band(x,lo,hi):
 return sosfilt(butter(2,(lo,hi),'bandpass',fs=sr,output='sos'),x)
def delay(x,s):
 n=round(sr*s)
 return np.pad(x,(n,0))[:len(x)]
def contact(when,hz,noise):
 u=np.maximum(0,t-when)
 return (u>0)*(np.exp(-94*u)*(np.sin(2*np.pi*hz*u)+.53*np.sin(2*np.pi*hz*3.39*u)) +.43*np.exp(-420*u)*noise)
def space(dry):
 a=band(dry,35,11000)
 b=band(a,58,2500)
 l=a+.207*delay(b,.0041)+.083*delay(b,.0261)-.088*delay(b,.055)
 r=.86*delay(a,.00024)+.24*delay(b,.0097)-.12*delay(b,.022)+.081*delay(b,.036)
 return np.column_stack((l,r))
def motor(hz):
 return np.sin(2*np.pi*np.cumsum(hz)/sr)
def normalize(y,level):
 return y*10**((level-meter.integrated_loudness(y))/20)
def start(car,method):
 meta=json.loads((d/(car+'.json')).read_text())
 y=np.fromfile(d/(car+'-installed.f32'),'<f4').reshape(-1,2)
 bite,peak,tooth,box,pots=meta['crank']
 seed=peak+box
 noise=np.random.default_rng(seed).normal(size=len(t))
 if not pots:
  if method=='latch':
   # Twin heavy DC contactors, followed by a short fan and coolant pump.
   charge=ramp(.098,.48)**.66
   fan=band(noise,84,880)*(.85+.15*np.sin(t*131))+.25*band(noise,1980,6210)
   pump=motor(66+44*charge+band(noise,5,130)*18)+.27*motor(126+94*charge)
   dry=contact(.023,184,noise)+.76*contact(.087,127,noise)+.33*contact(.14,423,noise)
   dry+=charge*(.97*fan+.105*pump+.019*motor(1133+12*charge))
   y=space(dry)+.053*y
  else:
   # Precharge through a chassis resonance and the inverter at readiness.
   current=ramp(.024,.12)*(1-ramp(.15,.46))
   field=ramp(.14,.27)*(1-ramp(.4,.76))
   part=band(noise,830,1500)*.6+band(noise,47,181)*3
   dry=current*(.54*part+.052*motor(1289+20*current))+.67*contact(.16,234,noise)
   dry+=field*(.086*motor(627-167*field)+.81*band(noise,224,644)+.18*motor(161+28*field))
   y=space(dry)+.063*y
 elif method=='latch':
  clutch=ramp(.025,.091)*(1-ramp(bite-.022,bite+.051))
  teeth=.32*band(noise,1610,4120)+.95*band(noise,336,846)
  dry=clutch*teeth*(.43+.21*np.sin(t*box*.46))+.36*contact(.032,box*1.71,noise)
  dry+=.22*contact(bite+.038,box*1.9,noise)
  y=y*(.53+.47*ramp(bite-.021,bite+.094))[:,None]+.59*space(dry)
 else:
  # Valve event ahead of the first firing. Dampen the winding afterwards.
  dry=contact(.016,box*2.2,noise)+.4*contact(.067,tooth,noise)
  dry+=band(noise,74,226)*np.exp(-10*np.abs(t-bite))*4
  y=y*(.29+.71*ramp(bite-.052,bite+.026))[:,None]+.4*space(dry)
 y=(y-y.mean(axis=0))*(ramp(.001,.009)*(1-ramp(.755,1.244)))[:,None]
 return normalize(np.tanh(y),-20)
def digest(b):
 return hashlib.sha256(b).hexdigest()
if sys.argv[2]=='study':
 rng=random.Random(71281)
 pairs=[]
 for car in ['idr','ff_compact','r32']:
  pair=[(m,start(car,m)) for m in ('latch','valve')]
  rng.shuffle(pair)
  pairs.append((car,pair))
 rng.shuffle(pairs)
 out=[]
 for i,(car,pair) in enumerate(pairs):
  for k,order in enumerate([pair,pair[::-1]]):
   both=np.concatenate((order[0][1],np.zeros((9600,2)),order[1][1]))
   wavfile.write(d/f'fix{i}-{k}.wav',sr,both.astype('<f4'))
  out.append([car,[[m,digest(y.astype('<f4').tobytes())] for m,y in pair]])
 (d/'fix.json').write_text(json.dumps(out))

else:
 out=Path('public/av/ignition')
 out.mkdir(exist_ok=True)
 lines=[]
 for source in sorted(d.glob('*-installed.f32')):
  car=source.name.split('-')[0]
  meta=json.loads((d/(car+'.json')).read_text())
  y=start(car,'latch')
  dst=out/(car+'.ogg')
  payload=subprocess.check_output(['ffmpeg','-loglevel','error','-f','f32le','-ar','48000','-ac','2','-i','pipe:0','-bitexact','-c:a','libopus','-b:a','160k','-f','ogg','pipe:1'],input=y.astype('<f4').tobytes())
  raw=subprocess.check_output(['ffmpeg','-loglevel','error','-i','pipe:0','-f','f32le','pipe:1'],input=payload)
  signal=np.frombuffer(raw,'<f4').reshape(-1,2)
  peak=float(abs(signal).max())
  assert signal.shape==y.shape and 0<peak<1 and meta['actual']==car
  lines.append({**meta,'path':str(dst),'sha256':digest(payload),'peak':peak,'lufs':meter.integrated_loudness(signal),'source':digest(source.read_bytes())})
  dst.write_bytes(payload)
 assert len(set(a['sha256'] for a in lines))==18
 (root/'bank.json').write_text(json.dumps(lines))
 print(len(lines),min(r['lufs'] for r in lines),max(r['lufs'] for r in lines),max(r['peak'] for r in lines))

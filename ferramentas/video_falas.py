"""video_falas.py <parte> <de>: japones de cada legenda (janela exata) -> video/ja/NNN.txt  (ini-fim <tab> japones)"""
import sys,wave,os,numpy as np
from faster_whisper import WhisperModel
P='みかたん、ラブラ、明香、遊太、愛、チラ之助、ムヒ、亀西くん、成木野、寺岡、グリ子、千代子、パイン、宮沢賢治、ストレンジジュース、パンプキンチェアー、古来館、グリーゼ、シナモン。'
FPS=24000/1001
m=WhisperModel('large-v3-turbo',device='cpu',compute_type='int8',cpu_threads=4)
def evs(n):
    L=[l.rstrip().split('\t') for l in open(f'video/leg/{n:03d}.tsv')];r=[]
    for c in L:
        a,b=int(c[1]),int(c[2])
        if r and abs(a-r[-1][0])<=3:continue
        r.append([a,b])
    return r
V=[n for n in range(3,50) if os.path.getsize(f'video/leg/{n:03d}.tsv')]
V.sort(key=lambda n:-os.path.getsize(f'video/leg/{n:03d}.tsv'))
for n in V[int(sys.argv[1])::int(sys.argv[2])]:
    o=f'video/ja/{n:03d}.txt'
    if os.path.exists(o):continue
    w=wave.open(f'video/som/{n:03d}.wav');a=np.frombuffer(w.readframes(w.getnframes()),np.int16).astype(np.float32)/32768
    E=evs(n);T=['']*len(E);G=[]
    for k,(x,y) in enumerate(E):
        if G and x-G[-1][-1][1]<36 and y-G[-1][0][0]<24*24:G[-1].append((x,y,k))
        else:G.append([(x,y,k)])
    for g in G:
        t0=max(0,g[0][0]/FPS-.4);t1=g[-1][1]/FPS+.5
        s,_=m.transcribe(a[int(t0*16000):int(t1*16000)],language='ja',beam_size=5,initial_prompt=P,condition_on_previous_text=False,word_timestamps=True)
        for q in s:
            for z in q.words:
                f=(t0+(z.start+z.end)/2)*FPS;k=min(g,key=lambda e:max(e[0]-f,f-e[1],0));T[k[2]]+=z.word
    open(o,'w',encoding='utf-8').write(''.join(f'{x}-{y}\t{t}\n' for (x,y),t in zip(E,T)));print(n,len(E),flush=True)

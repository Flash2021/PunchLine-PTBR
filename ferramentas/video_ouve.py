"""video_ouve.py <modelo> <parte> <de quantas>: transcreve o japones dos videos -> video/som/NNN.txt"""
import sys,wave,os,numpy as np
from faster_whisper import WhisperModel
P='みかたん、ラブラ、明香、遊太、愛、チラ之助、ムヒ、亀西くん、成木野、寺岡龍都、グリ、宮沢賢治、ストレンジジュース、古来館。'
m=WhisperModel(sys.argv[1],device='cpu',compute_type='int8',cpu_threads=5)
for n in range(int(sys.argv[2]),50,int(sys.argv[3])):
    o=f'video/som/{n:03d}.txt'
    if os.path.exists(o):continue
    w=wave.open(f'video/som/{n:03d}.wav');a=np.frombuffer(w.readframes(w.getnframes()),np.int16).astype(np.float32)/32768
    s,_=m.transcribe(a,language='ja',beam_size=5,initial_prompt=P,condition_on_previous_text=False,vad_filter=True,word_timestamps=True)
    L=[]
    for x in s:L.append(f'{x.start*23.976:.0f}-{x.end*23.976:.0f}\t{x.text.strip()}')
    open(o,'w',encoding='utf-8').write('\n'.join(L)+'\n');print(n,len(L),flush=True)

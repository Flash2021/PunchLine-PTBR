"""extrai os 50 videos limpos da Vita e o som em wav (para transcrever)"""
import sys,glob,subprocess,os;sys.path.insert(0,'ferramentas')
from l7c import L7C
ff=glob.glob('instalador/motor/ffmpeg*.exe')[0]
a=L7C(r'extraido/vita/data_release.l7c')
for n in range(50):
    p=f'video/jp/{n:03d}.mp4'
    if not os.path.exists(p):open(p,'wb').write(a.le(f'_data/movie/anim_{n:03d}.mp4'))
    subprocess.run([ff,'-v','error','-y','-i',p,'-ac','1','-ar','16000',f'video/som/{n:03d}.wav'],check=True)
print('ok')

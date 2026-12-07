# -*- coding: utf-8 -*-
"""
Kullanicinin kendi ses kaydi + Uppbeat muzigi (Neon Waves, Icosphere) ile nihai video.
Girdi : 07_Video/ses_kayitlari/haberlesme_tek_kayit.aac (tek parca kayit), slayt PNG'leri
Cikti : 07_Video/KBA_OTFS_Sunum_Melih_Demir_FINAL.mp4
Slayt gecis saniyeleri kayitta okunan slayt basliklarindan ve sessizliklerden elle bulundu (SINIRLAR).
"""
import os, subprocess, math, json
KOK = os.path.dirname(os.path.abspath(__file__)); VID = os.path.abspath(os.path.join(KOK, '..', '07_Video'))
SUN = os.path.abspath(os.path.join(KOK, '..', '06_Sunum_Presentation'))
KAYIT = os.path.join(VID, 'ses_kayitlari', 'haberlesme_tek_kayit.aac')
MUZIK = os.path.join(SUN, 'varliklar', 'neon_waves_icosphere.mp3')
INTRO = r'C:\Users\Melih DEMİR\Desktop\Optimizasyon\haberleşme\Final\_tmp_intro\KKU_intro.mp4'
PNG = os.path.join(VID, 'slaytlar'); TMP = os.path.join(VID, 'final_parcalar'); os.makedirs(TMP, exist_ok=True)
INTRO_S = 5.0; KUYRUK = 7.0
# slayt k'nin kayittaki baslangic saniyesi (slayt 1 = 0)
SINIRLAR = [0, 26.5, 41.5, 85.7, 131.2, 204.2, 252.9, 291.2, 342.9, 438.3, 502.3, 596.0, 661.3, 726.8, 779.8, 818.8]

def calistir(*a): subprocess.run([str(x) for x in a], check=True)
def sure(y):
    return float(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', y],
                                capture_output=True, text=True, check=True).stdout.strip())

# 1) ses: temizle, esitle
ses = os.path.join(TMP, 'ses_islenmis.wav')
calistir('ffmpeg', '-y', '-loglevel', 'error', '-i', KAYIT, '-af',
         'highpass=f=70,afftdn=nf=-32,acompressor=threshold=-21dB:ratio=3:attack=8:release=160:makeup=3,'
         'loudnorm=I=-16:TP=-1.5:LRA=9,aresample=48000', '-ac', '2', ses)
T = sure(ses); print('Konusma suresi:', round(T, 1))
# slayt 17: konusma bittikten sonra
import wave
son_kelime = 873.7
SIN = SINIRLAR + [min(son_kelime + 0.2, T)]       # slayt 17 baslangici
SIN.append(T + KUYRUK)
sure_s = [SIN[i + 1] - SIN[i] for i in range(17)]
print('Slayt sureleri:', [round(x, 1) for x in sure_s], 'toplam', round(sum(sure_s), 1))

# 2) slayt videosu (sessiz)
liste = os.path.join(TMP, 'slaytlar.txt')
with open(liste, 'w', encoding='utf-8') as f:
    for i, d in enumerate(sure_s, 1):
        p = os.path.join(PNG, f'Slayt{i}.PNG').replace('\\', '/')
        f.write(f"file '{p}'\nduration {d:.3f}\n")
    f.write(f"file '{os.path.join(PNG, 'Slayt17.PNG').replace(chr(92), '/')}'\n")
vid_slayt = os.path.join(TMP, 'slaytlar.mp4')
calistir('ffmpeg', '-y', '-loglevel', 'error', '-f', 'concat', '-safe', '0', '-i', liste, '-vf',
         'scale=1920:1080,fps=30,format=yuv420p', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '21', vid_slayt)
vid_intro = os.path.join(TMP, 'intro.mp4')
calistir('ffmpeg', '-y', '-loglevel', 'error', '-i', INTRO, '-vf', 'scale=1920:1080,fps=30,format=yuv420p', '-an',
         '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '21', vid_intro)
toplam = INTRO_S + T + KUYRUK

# 3) muzik: capraz gecisle dongu
d = sure(MUZIK); CF = 3.0
n = math.ceil((toplam + 2) / (d - CF)) + 1
girdi = []; 
for _ in range(n): girdi += ['-i', MUZIK]
zincir = '[0:a][1:a]acrossfade=d=%d:c1=tri:c2=tri[x1];' % CF
for k in range(2, n):
    zincir += f'[x{k-1}][{k}:a]acrossfade=d={CF:.0f}:c1=tri:c2=tri[x{k}];'
muzik_uzun = os.path.join(TMP, 'muzik_dongu.wav')
calistir('ffmpeg', '-y', '-loglevel', 'error', *girdi, '-filter_complex', zincir.rstrip(';'), '-map', f'[x{n-1}]',
         '-t', f'{toplam:.2f}', '-ac', '2', '-ar', '48000', muzik_uzun)

# 4) karisim: konusma + (konusmayla kisilan) muzik + intro sesi
ins = ['-i', ses, '-i', muzik_uzun, '-i', INTRO]
son_baslangic = toplam - 9
fc = (f'[0:a]adelay={int(INTRO_S*1000)}|{int(INTRO_S*1000)},apad=whole_dur={toplam:.2f},asplit=2[v1][v2];'
      f'[1:a]volume=\'0.15+0.38*clip((7-t)/2,0,1)+0.38*clip((t-{son_baslangic:.2f})/2,0,1)\':eval=frame[m];'
      f'[m][v2]sidechaincompress=threshold=0.02:ratio=6:attack=30:release=500[md];'
      f'[2:a]volume=0.8,apad=whole_dur={toplam:.2f}[i];'
      f'[v1][md][i]amix=inputs=3:normalize=0:duration=first,afade=t=out:st={toplam-3.5:.2f}:d=3.5,alimiter=limit=0.95[a]')
ses_son = os.path.join(TMP, 'karisim.m4a')
calistir('ffmpeg', '-y', '-loglevel', 'error', *ins, '-filter_complex', fc, '-map', '[a]', '-t', f'{toplam:.2f}', '-c:a', 'aac', '-b:a', '192k', ses_son)

# 5) birlestir
lst = os.path.join(TMP, 'v.txt')
open(lst, 'w', encoding='utf-8').write(f"file '{vid_intro.replace(chr(92), '/')}'\nfile '{vid_slayt.replace(chr(92), '/')}'\n")
son = os.path.join(VID, 'KBA_OTFS_Sunum_Melih_Demir_FINAL.mp4')
calistir('ffmpeg', '-y', '-loglevel', 'error', '-f', 'concat', '-safe', '0', '-i', lst, '-i', ses_son, '-map', '0:v', '-map', '1:a',
         '-c:v', 'copy', '-c:a', 'copy', '-shortest', '-movflags', '+faststart', son)
print('Video:', son, f'{sure(son)/60:.1f} dk')

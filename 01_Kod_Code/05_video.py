# -*- coding: utf-8 -*-
"""
Sunum videosu: slayt PNG'leri (PowerPoint ile disari aktarilir) + Turkce seslendirme (edge-tts)
+ onceki odevdeki KKU intro -> 07_Video/KBA_OTFS_Sunum_Melih_Demir.mp4

Adimlar:  py 05_video.py            (hepsi)
Gereksinim: PowerPoint (slayt PNG), ffmpeg, edge-tts
"""
import os, json, asyncio, subprocess, shutil, sys
import edge_tts

KOK = os.path.dirname(os.path.abspath(__file__))
SUN = os.path.abspath(os.path.join(KOK, '..', '06_Sunum_Presentation'))
VID = os.path.abspath(os.path.join(KOK, '..', '07_Video'))
PPTX = os.path.join(SUN, 'KBA_OTFS_Sunum_Melih_Demir.pptx')
PNG = os.path.join(VID, 'slaytlar'); SES = os.path.join(VID, 'ses'); PAR = os.path.join(VID, 'parcalar')
INTRO = r'C:\Users\Melih DEMİR\Desktop\Optimizasyon\haberleşme\Final\_tmp_intro\KKU_intro.mp4'
SES_ADI = 'tr-TR-AhmetNeural'
for d in (PNG, SES, PAR): os.makedirs(d, exist_ok=True)

def slaytlari_aktar():
    ps = (f'$p=New-Object -ComObject PowerPoint.Application; '
          f'$d=$p.Presentations.Open("{PPTX}",$true,$true,$false); '
          f'$d.Export("{PNG}","PNG",1920,1080); $d.Close(); $p.Quit()')
    subprocess.run(['powershell', '-NoProfile', '-Command', ps], check=True)

async def seslendir(metinler):
    for i, m in enumerate(metinler, 1):
        yol = os.path.join(SES, f's{i:02d}.mp3')
        await edge_tts.Communicate(m, SES_ADI, rate='-3%').save(yol)
        print('ses', i)

def sure(yol):
    o = subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', yol],
                       capture_output=True, text=True, check=True).stdout.strip()
    return float(o)

def parca_uret(i):
    png = os.path.join(PNG, f'Slayt{i}.PNG')
    if not os.path.exists(png): png = os.path.join(PNG, f'Slayt{i}.png')
    mp3 = os.path.join(SES, f's{i:02d}.mp3'); out = os.path.join(PAR, f'p{i:02d}.mp4')
    d = sure(mp3) + 0.8
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-loop', '1', '-framerate', '30', '-i', png, '-i', mp3,
                    '-t', f'{d:.2f}', '-vf', 'scale=1920:1080,format=yuv420p', '-c:v', 'libx264', '-preset', 'veryfast',
                    '-crf', '20', '-af', 'apad', '-c:a', 'aac', '-b:a', '160k', '-ar', '44100', '-ac', '2', '-shortest', out], check=True)
    return out

def intro_normalle():
    out = os.path.join(PAR, 'p00_intro.mp4')
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', INTRO, '-vf', 'scale=1920:1080,fps=30,format=yuv420p',
                    '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '20', '-c:a', 'aac', '-b:a', '160k', '-ar', '44100', '-ac', '2', out], check=True)
    return out

if __name__ == '__main__':
    metinler = json.load(open(os.path.join(SUN, 'anlatim.json'), encoding='utf-8'))
    slaytlari_aktar()
    asyncio.run(seslendir(metinler))
    parcalar = [intro_normalle()] if os.path.exists(INTRO) else []
    parcalar += [parca_uret(i) for i in range(1, len(metinler) + 1)]
    liste = os.path.join(PAR, 'liste.txt')
    with open(liste, 'w', encoding='utf-8') as f:
        for p in parcalar: f.write("file '" + p.replace('\\', '/') + "'\n")
    son = os.path.join(VID, 'KBA_OTFS_Sunum_Melih_Demir.mp4')
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'concat', '-safe', '0', '-i', liste, '-c', 'copy', son], check=True)
    print('Video:', son, f'{sure(son)/60:.1f} dk')

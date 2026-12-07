# OTFS vs OFDM — Kablosuz Haberleşme Araştırma Ödevi / Wireless Communications Research Assignment

**Melih Demir** — Kırıkkale Üniversitesi, Fen Bilimleri Enstitüsü, Elektrik-Elektronik Mühendisliği · Aralık 2026 / December 2026
Ders sorumlusu / Instructor: Dr. Öğr. Üyesi Zeynep B. Kaykaç Eğilmez

🎥 Sunum videosu / Presentation video (TR): **https://youtu.be/owbvPYzO9jQ**

---

## TÜRKÇE

### Bu repo nedir?
OTFS (Orthogonal Time Frequency Space) modülasyonunun çalışma ilkesi, matematiksel temeli, OFDM ile karşılaştırması, üç IEEE makalesinin teknik incelemesi ve kendi Python benzetimim. Rapordaki her benzetim sayısı `04_Sonuclar_Results/*.csv` dosyalarından otomatik okunur.

### Ana bulgu (kendi benzetimim)
Veh-A kanalı, 4 GHz, 500 km/h, kodlamasız 4-QAM, mükemmel kanal bilgisi: BER = 10⁻³ için **OTFS ≈ 15,7 dB SNR** gerektirir; tek katsayılı klasik OFDM 24 dB'ye kadar bu hedefe ulaşamaz. Hız arttıkça OFDM bozulur, OTFS bozulmaz.

### Klasörler
| Klasör | İçerik |
|---|---|
| `01_Kod_Code/` | Python kodları (OTFS/OFDM benzetimi, şekiller, rapor, sunum) |
| `02_Sonuclar_Results/` | `ber_snr.csv`, `ber_hiz.csv`, `log_ber.txt` |
| `03_Sekiller_Figures/` | Şekiller ve denklem görselleri |

### İncelenen makaleler
- **[A]** Mohammed vd., *OTFS—Predictability in the Delay-Doppler Domain…*, IEEE BITS 2023 — https://doi.org/10.1109/MBITS.2023.3319595
- **[B]** Dabak vd., *Zak-OTFS and LDPC Codes*, IEEE ICC 2024 — https://doi.org/10.1109/ICC51166.2024.10622586
- **[C]** Khan vd., *Does 6G Need a New Waveform: Comparing Zak-OTFS With CP-OFDM*, IEEE BITS 2026 — https://doi.org/10.1109/MBITS.2026.3718844

### Yeniden üretme
Gereksinim: Python 3.10+, `numpy`, `matplotlib`, `python-docx`, `python-pptx`.
```bash
cd 03_Kod_Code
python 01_otfs_ofdm_ber.py     # ~2-3 saat (CPU), sabit tohum 2026
python 02_sekiller.py
python 03_rapor.py
python 04_sunum.py
```

### Varsayımlar ve sınırlamalar
Parametreleri (M=64, N=16, Δf=15 kHz, f_c=4 GHz, nokta başına 30 çerçeve) ben seçtim. Kanal alıcıda tam bilinir, kodlama yoktur; kodlama OFDM'ye de çeşitleme kazandırdığı için gerçek sistemde fark daralabilir. Eşitleme karmaşıklığı karşılaştırmaya katılmamıştır.

---

## ENGLISH

### What is this repo?
A literature study of OTFS (Orthogonal Time Frequency Space): operating principle and mathematical foundations, comparison with OFDM, technical review of three IEEE papers, and my own Python simulation. Every simulation number in the report is read automatically from `04_Sonuclar_Results/*.csv`.

### Key finding (my simulation)
Veh-A channel, 4 GHz, 500 km/h, uncoded 4-QAM, perfect CSI: to reach BER = 10⁻³, **OTFS needs ≈ 15.7 dB SNR**, while conventional single-tap OFDM does not reach it up to 24 dB. As speed grows OFDM degrades; OTFS does not.

### Folders
| Folder | Content |
|---|---|
| `01_Kod_Code/` | Python code (OTFS/OFDM simulation, figures, report, slides) |
| `02_Sonuclar_Results/` | `ber_snr.csv`, `ber_hiz.csv`, `log_ber.txt` |
| `03_Sekiller_Figures/` | Figures and rendered equations |

### Reviewed papers
- **[A]** Mohammed et al., *OTFS—Predictability in the Delay-Doppler Domain…*, IEEE BITS 2023 — https://doi.org/10.1109/MBITS.2023.3319595
- **[B]** Dabak et al., *Zak-OTFS and LDPC Codes*, IEEE ICC 2024 — https://doi.org/10.1109/ICC51166.2024.10622586
- **[C]** Khan et al., *Does 6G Need a New Waveform: Comparing Zak-OTFS With CP-OFDM*, IEEE BITS 2026 — https://doi.org/10.1109/MBITS.2026.3718844

### Reproduce
Requirements: Python 3.10+, `numpy`, `matplotlib`, `python-docx`, `python-pptx`.
```bash
cd 03_Kod_Code
python 01_otfs_ofdm_ber.py     # ~2-3 hours (CPU), fixed seed 2026
python 02_sekiller.py
python 03_rapor.py
python 04_sunum.py
```

### Assumptions and limitations
I chose the parameters myself (M=64, N=16, Δf=15 kHz, f_c=4 GHz, 30 frames per point). The channel is perfectly known at the receiver and no channel coding is used; coding gives OFDM frequency diversity too, so the gap may shrink in practice. Equalizer complexity is not part of the comparison.

### Music credit (video only / yalnızca video)
'Neon Waves' by Icosphere on #Uppbeat — https://uppbeat.io/c/icosphere — The audio file is not distributed in this repository.

## License
Code: MIT (see `LICENSE`). Report and slides: © 2026 Melih Demir.

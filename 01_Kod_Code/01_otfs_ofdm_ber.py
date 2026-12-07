# -*- coding: utf-8 -*-
"""
OTFS ve OFDM'nin yuksek hareketlilikte (Veh-A + Jakes Doppler) bit hata orani karsilastirmasi.
Ciktilar: 04_Sonuclar_Results/ber_snr.csv, ber_hiz.csv

Alicilar (hepsinde kanal alicida tam biliniyor - "mukemmel CSI"):
  OFDM-1tap : klasik OFDM, alt tasiyici basina tek katsayili MMSE (ICI'yi gormezden gelir)
  OFDM-LMMSE: OFDM, sembol icindeki ICI dahil tam MMSE (OFDM icin "en iyi" dogrusal alici)
  OTFS-LMMSE: OTFS, gecikme-Doppler alaninda tam cerceve MMSE
Calisma suresi: ~2-4 dakika.
"""
import os, csv, time
import numpy as np
from ortak import *

KOK = os.path.dirname(os.path.abspath(__file__))
SONUC = os.path.join(KOK, '..', '04_Sonuclar_Results')
os.makedirs(SONUC, exist_ok=True)

A = otfs_esdeger_matris()          # s = A x_dd
FM = np.fft.fft(np.eye(M)) / np.sqrt(M)


def bir_cerceve(v_kmh, snr_db, rng):
    n0 = 10 ** (-snr_db / 10)
    l, nu, g = kanal_uret(v_kmh, rng)
    hata = {'OFDM-1tap': 0, 'OFDM-LMMSE': 0, 'OTFS-LMMSE': 0}

    # ---------------- OTFS ----------------
    idx = rng.integers(0, 4, M * N)
    x = QPSK[idx]
    bits = QPSK_BITS[idx]
    Ht = kanal_matrisi(M * N, l, nu, g, CP_OTFS)
    w = np.sqrt(n0 / 2) * (rng.standard_normal(M * N) + 1j * rng.standard_normal(M * N))
    r = Ht @ (A @ x) + w
    Hdd = A.conj().T @ Ht @ A
    ydd = A.conj().T @ r
    hata['OTFS-LMMSE'] = qpsk_bit_hata(lmmse(Hdd, ydd, n0), bits)

    # ---------------- OFDM ----------------
    idx = rng.integers(0, 4, (M, N))
    X = QPSK[idx]
    for k in range(N):
        bits_k = QPSK_BITS[idx[:, k]]
        Hk = kanal_matrisi(M, l, nu, g, 0)
        # sembolun cerceve icindeki baslangic zamani -> Doppler fazi
        n_bas = k * (M + CP_OFDM) + CP_OFDM
        Hk = np.zeros((M, M), complex)
        n = np.arange(M)
        for li, ni, gi in zip(l, nu, g):
            Hk += gi * np.diag(np.exp(2j * np.pi * ni * (n + n_bas) * TS)) @ np.roll(np.eye(M), li, axis=0)
        Hf = FM @ Hk @ FM.conj().T                 # alt tasiyici alani (kosegen disi = ICI)
        w = np.sqrt(n0 / 2) * (rng.standard_normal(M) + 1j * rng.standard_normal(M))
        y = Hf @ X[:, k] + w
        d = np.diag(Hf)
        x1 = np.conj(d) * y / (np.abs(d) ** 2 + n0)
        hata['OFDM-1tap'] += qpsk_bit_hata(x1, bits_k)
        hata['OFDM-LMMSE'] += qpsk_bit_hata(lmmse(Hf, y, n0), bits_k)
    return hata


def kosu(v_kmh, snr_db, cerceve, rng):
    top = {'OFDM-1tap': 0, 'OFDM-LMMSE': 0, 'OTFS-LMMSE': 0}
    for _ in range(cerceve):
        h = bir_cerceve(v_kmh, snr_db, rng)
        for k in top:
            top[k] += h[k]
    nb = 2 * M * N * cerceve
    return {k: v / nb for k, v in top.items()}


if __name__ == '__main__':
    t0 = time.time()
    rng = np.random.default_rng(2026)

    # Dogrulama: matris modeli ile ornek ornek kanal ayni sonucu veriyor mu?
    l, nu, g = kanal_uret(500, rng)
    s = (rng.standard_normal(M * N) + 1j * rng.standard_normal(M * N))
    s_cp = np.concatenate([s[-CP_OTFS:], s])
    r1 = kanal_uygula(s_cp, l, nu, g)[CP_OTFS:]
    r2 = kanal_matrisi(M * N, l, nu, g, CP_OTFS) @ s
    print('Kanal modeli dogrulama farki:', np.max(np.abs(r1 - r2)))

    print(f'Parametreler: M={M}, N={N}, df={DF/1e3:.0f} kHz, fc={FC/1e9:.0f} GHz, '
          f'nu_max(500 km/h)={nu_max(500):.0f} Hz, nu_max/df={nu_max(500)/DF:.3f}')

    # 1) BER - SNR, 500 km/h
    SNRS = [0, 4, 8, 12, 16, 20, 24]
    with open(os.path.join(SONUC, 'ber_snr.csv'), 'w', newline='') as f:
        wr = csv.writer(f)
        wr.writerow(['hiz_kmh', 'snr_db', 'OFDM-1tap', 'OFDM-LMMSE', 'OTFS-LMMSE'])
        for v in [120, 500]:
            for snr in SNRS:
                b = kosu(v, snr, 30, rng)
                wr.writerow([v, snr, b['OFDM-1tap'], b['OFDM-LMMSE'], b['OTFS-LMMSE']]); f.flush()
                print(f'v={v} km/h SNR={snr:2d} dB  ' + '  '.join(f'{k}={x:.2e}' for k, x in b.items()))

    # 2) BER - hiz, SNR = 20 dB
    with open(os.path.join(SONUC, 'ber_hiz.csv'), 'w', newline='') as f:
        wr = csv.writer(f)
        wr.writerow(['hiz_kmh', 'nu_max_hz', 'snr_db', 'OFDM-1tap', 'OFDM-LMMSE', 'OTFS-LMMSE'])
        for v in [0, 60, 120, 300, 500, 800, 1200]:
            b = kosu(v, 20, 30, rng)
            wr.writerow([v, round(nu_max(v), 1), 20, b['OFDM-1tap'], b['OFDM-LMMSE'], b['OTFS-LMMSE']])
            print(f'SNR=20 v={v:4d} km/h nu={nu_max(v):6.0f} Hz  ' + '  '.join(f'{k}={x:.2e}' for k, x in b.items()))
    print(f'Sure: {time.time()-t0:.0f} s')

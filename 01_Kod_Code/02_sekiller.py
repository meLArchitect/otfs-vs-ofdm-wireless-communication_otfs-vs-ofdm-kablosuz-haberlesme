# -*- coding: utf-8 -*-
"""
Rapor ve sunum sekilleri -> 05_Sekiller_Figures/
  01_otfs_blok.png        OTFS verici/alici blok diyagrami (OFDM ile ayni cekirdek)
  02_ofdm_blok.png        OFDM verici/alici blok diyagrami
  03_tf_vs_dd_kanal.png   Ayni kanal: TF alaninda dalgalaniyor, DD alaninda 6 sabit nokta
  04_pilot_dd.png         Gomulu pilot + koruma bolgesi ve alinan pilot cevabi
  05_ber_snr.png          BER - SNR (500 ve 120 km/h)
  06_ber_hiz.png          BER - hiz (SNR = 20 dB)
  07_makale_se.png        Khan vd. (2026) Tablo II/III spektral verim karsilastirmasi
  08_izgara.png           TF izgarasi ve DD izgarasi (Zak donusumu)
"""
import os, csv
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch
from ortak import *

KOK = os.path.dirname(os.path.abspath(__file__))
SEK = os.path.join(KOK, '..', '05_Sekiller_Figures')
SON = os.path.join(KOK, '..', '04_Sonuclar_Results')
os.makedirs(SEK, exist_ok=True)

NAVY, RED, TEAL, SLATE, INK = '#1B2F5E', '#B8232B', '#2A7F78', '#6B7A99', '#18223A'
plt.rcParams.update({'font.family': 'DejaVu Sans', 'font.size': 12, 'axes.titleweight': 'bold',
                     'axes.edgecolor': SLATE, 'axes.labelcolor': INK, 'savefig.dpi': 200})


def kutu(ax, x, y, w, h, metin, renk, yazi='white', fs=11):
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle='round,pad=0.02,rounding_size=0.08',
                                fc=renk, ec='none'))
    ax.text(x + w / 2, y + h / 2, metin, ha='center', va='center', color=yazi, fontsize=fs,
            fontweight='bold', linespacing=1.25)


def ok(ax, x1, y1, x2, y2):
    ax.add_patch(FancyArrowPatch((x1, y1), (x2, y2), arrowstyle='-|>', mutation_scale=16,
                                 color=INK, lw=1.6))


def blok(ad, ust, alt, renkler_ust, renkler_alt, baslik, dosya, kanal='Kanal\nh(τ,ν)'):
    fig, ax = plt.subplots(figsize=(14, 5.2))
    ax.set_xlim(0, 14); ax.set_ylim(0, 5.2); ax.axis('off')
    n = len(ust); w = 1.75; gap = (13.2 - n * w) / (n - 1)
    xs = [0.4 + i * (w + gap) for i in range(n)]
    for i, (t, c) in enumerate(zip(ust, renkler_ust)):
        kutu(ax, xs[i], 3.3, w, 1.2, t, c)
        if i: ok(ax, xs[i - 1] + w, 3.9, xs[i], 3.9)
    for i, (t, c) in enumerate(zip(alt, renkler_alt)):
        xi = xs[n - 1 - i]
        kutu(ax, xi, 0.5, w, 1.2, t, c)
        if i: ok(ax, xs[n - i] , 1.1, xi + w, 1.1)
    # kanal
    kutu(ax, xs[-1] + 0.2, 1.95, w - 0.4, 1.0, kanal, RED, fs=10)
    ok(ax, xs[-1] + w / 2, 3.3, xs[-1] + w / 2, 2.95)
    ok(ax, xs[-1] + w / 2, 1.95, xs[-1] + w / 2, 1.7)
    ax.text(0.4, 4.85, 'VERİCİ', color=NAVY, fontsize=13, fontweight='bold')
    ax.text(0.4, 0.05, 'ALICI', color=TEAL, fontsize=13, fontweight='bold')
    ax.set_title(baslik, color=INK, fontsize=15)
    fig.savefig(os.path.join(SEK, dosya), bbox_inches='tight', facecolor='white')
    plt.close(fig)


def blok_diyagramlari():
    blok('otfs',
         ['Bitler\n→ QAM', 'DD ızgarası\nx[k,l]\n(M×N)', 'ISFFT\n(DD→TF)', 'Heisenberg\n(OFDM mod.\nIFFT)', '+ CP\n(çerçevede 1)'],
         ['QAM →\nBitler', 'DD eşitleyici\n(MP / LMMSE)', 'SFFT\n(TF→DD)', 'Wigner\n(OFDM demod.\nFFT)', '− CP\n+ senkron'],
         [SLATE, NAVY, NAVY, TEAL, SLATE], [SLATE, NAVY, NAVY, TEAL, SLATE],
         'OTFS verici / alıcı: OFDM modemin önüne ISFFT, arkasına SFFT eklenir', '01_otfs_blok.png')
    blok('ofdm',
         ['Bitler\n→ QAM', 'TF ızgarası\nX[n,m]\n(alt taşıyıcı)', 'IFFT\n(M nokta)', '+ CP\n(her sembolde)', 'P/S\n+ DAC'],
         ['QAM →\nBitler', 'Tek katsayılı\neşitleyici\nX̂=Y/H', 'FFT\n(M nokta)', '− CP\n(her sembolde)', 'ADC\n+ S/P'],
         [SLATE, TEAL, TEAL, SLATE, SLATE], [SLATE, TEAL, TEAL, SLATE, SLATE],
         'OFDM verici / alıcı: her alt taşıyıcı kendi düz kanalını görür', '02_ofdm_blok.png')


def tf_vs_dd():
    rng = np.random.default_rng(7)
    l, nu, g = kanal_uret(500, rng)
    # TF alaninda kanal: H[m, n] (alt tasiyici m, sembol n), yeterince uzun bir pencere icin
    Nl = 64
    t = np.arange(Nl) * (M + CP_OFDM) * TS
    f = np.arange(M) * DF
    H = np.zeros((M, Nl), complex)
    for li, ni, gi in zip(l, nu, g):
        H += gi * np.exp(2j * np.pi * ni * t)[None, :] * np.exp(-2j * np.pi * f * li * TS)[:, None]
    # DD alaninda: ayni TF kanalinin SFFT'si (yayilma fonksiyonu), sifir dolgulu
    Z = np.fft.fftshift(np.fft.fft(np.fft.ifft(H, n=4 * M, axis=0), n=4 * Nl, axis=1), axes=1)
    Z = np.abs(Z) / np.abs(Z).max()
    dly = np.arange(4 * M) / (4 * M * DF) * 1e6
    Tsym = (M + CP_OFDM) * TS
    dop = (np.arange(4 * Nl) - 2 * Nl) / (4 * Nl * Tsym)
    fig, axs = plt.subplots(1, 2, figsize=(14, 5.3))
    im = axs[0].imshow(20 * np.log10(np.abs(H)), aspect='auto', origin='lower', cmap='magma',
                       extent=[0, t[-1] * 1e3, 0, f[-1] / 1e3], vmin=-25, vmax=8)
    axs[0].set_xlabel('Zaman [ms]'); axs[0].set_ylabel('Frekans [kHz]')
    axs[0].set_title('TF (OFDM) görünümü: |H(t,f)| hep değişiyor', fontsize=13)
    plt.colorbar(im, ax=axs[0], label='dB')
    sel = dly <= 4
    im = axs[1].imshow(Z[sel, :], aspect='auto', origin='lower', cmap='viridis',
                       extent=[dop[0], dop[-1], 0, dly[sel][-1]])
    axs[1].set_xlim(-3000, 3000)
    for li, ni in zip(l, nu):
        axs[1].plot(ni, li * TS * 1e6, 'x', color='white', ms=9, mew=2)
    axs[1].set_xlabel('Doppler ν [Hz]'); axs[1].set_ylabel('Gecikme τ [µs]')
    axs[1].set_title('DD (OTFS) görünümü: birkaç sabit nokta (× = gerçek yol)', fontsize=13)
    plt.colorbar(im, ax=axs[1], label='|h(τ,ν)| (normalize)')
    fig.suptitle('Aynı Veh-A kanalı, 500 km/h, 4 GHz (ν_max = %.0f Hz)' % nu_max(500), fontweight='bold')
    fig.tight_layout()
    fig.savefig(os.path.join(SEK, '03_tf_vs_dd_kanal.png'), facecolor='white'); plt.close(fig)


def pilot():
    rng = np.random.default_rng(11)
    l, nu, g = kanal_uret(500, rng)
    kp, lp = M // 2, N // 2
    kmax, lmax = 2, int(np.ceil(nu_max(500) / (DF / N))) + 1
    X = QPSK[rng.integers(0, 4, (M, N))]
    X[kp - kmax:kp + kmax + 1, :] = 0                     # koruma: tum Doppler ekseni
    X[kp, lp] = np.sqrt(M * N) * 0.25                     # guclu pilot
    A = otfs_esdeger_matris()
    Ht = kanal_matrisi(M * N, l, nu, g, CP_OTFS)
    Y = (A.conj().T @ Ht @ A @ X.reshape(-1, order='F')).reshape(M, N, order='F')
    fig, axs = plt.subplots(1, 2, figsize=(14, 5.2))
    tip = np.ones((M, N)); tip[kp - kmax:kp + kmax + 1, :] = 0; tip[kp, lp] = 2
    axs[0].imshow(tip, aspect='auto', origin='lower', cmap=matplotlib.colors.ListedColormap(['#EEF1F6', NAVY, RED]))
    axs[0].set_title('Gönderilen: veri / koruma / pilot (kırmızı)')
    axs[0].set_xlabel('Doppler bini l'); axs[0].set_ylabel('Gecikme bini k')
    im = axs[1].imshow(np.abs(Y), aspect='auto', origin='lower', cmap='viridis')
    axs[1].axhspan(kp - kmax - 0.5, kp + kmax + 0.5, color='white', alpha=0.15)
    axs[1].set_title('Alınan: pilot koruma bölgesine yayıldı → kanal okunur')
    axs[1].set_xlabel('Doppler bini l'); axs[1].set_ylabel('Gecikme bini k')
    plt.colorbar(im, ax=axs[1], label='|y[k,l]|')
    fig.tight_layout(); fig.savefig(os.path.join(SEK, '04_pilot_dd.png'), facecolor='white'); plt.close(fig)


def csv_oku(ad):
    with open(os.path.join(SON, ad)) as f:
        return list(csv.DictReader(f))


STIL = {'OFDM-1tap': dict(color=RED, marker='s', ls='--', label='OFDM, tek katsayılı eşitleyici'),
        'OFDM-LMMSE': dict(color='#E08A2C', marker='^', ls='-.', label='OFDM, ICI dahil LMMSE'),
        'OTFS-LMMSE': dict(color=NAVY, marker='o', ls='-', label='OTFS, DD alanında LMMSE')}


def ber_grafikleri():
    r = csv_oku('ber_snr.csv')
    fig, axs = plt.subplots(1, 2, figsize=(14, 5.3), sharey=True)
    for ax, v in zip(axs, ['500', '120']):
        rr = [x for x in r if x['hiz_kmh'] == v]
        s = [float(x['snr_db']) for x in rr]
        for k, st in STIL.items():
            y = np.array([float(x[k]) for x in rr]); y[y == 0] = 8e-6
            ax.semilogy(s, y, lw=2.2, ms=7, **st)
        ax.set_title(f'{v} km/h  (ν_max = {nu_max(float(v)):.0f} Hz)')
        ax.set_xlabel('SNR [dB]'); ax.grid(True, which='both', alpha=0.3)
    axs[0].set_ylabel('Bit hata oranı (BER)'); axs[0].legend(loc='lower left')
    axs[0].set_ylim(4e-6, 0.5); axs[0].text(0.6, 1.1e-5, 'Tabandaki noktalar: 61 440 bitte hata yok (BER < 1,6×10⁻⁵)', fontsize=9, color=SLATE)
    fig.suptitle('Veh-A, 4-QAM, M=64, N=16, Δf=15 kHz, mükemmel CSI, kodlamasız', fontweight='bold')
    fig.tight_layout(); fig.savefig(os.path.join(SEK, '05_ber_snr.png'), facecolor='white'); plt.close(fig)

    r = csv_oku('ber_hiz.csv')
    v = [float(x['hiz_kmh']) for x in r]
    fig, ax = plt.subplots(figsize=(10, 5.3))
    for k, st in STIL.items():
        y = np.array([float(x[k]) for x in r]); y[y == 0] = 8e-6
        ax.semilogy(v, y, lw=2.2, ms=7, **st)
    ax.set_xlabel('Hız [km/h]  (4 GHz)'); ax.set_ylabel('BER  (SNR = 20 dB)')
    ax.grid(True, which='both', alpha=0.3); ax.legend()
    ax.set_title('Hız arttıkça: OFDM bozuluyor, OTFS sabit kalıyor (hatta iyileşiyor)')
    sec = ax.secondary_xaxis('top', functions=(lambda x: x / 3.6 * FC / C, lambda n: n * 3.6 * C / FC))
    sec.set_xlabel('ν_max [Hz]')
    fig.tight_layout(); fig.savefig(os.path.join(SEK, '06_ber_hiz.png'), facecolor='white'); plt.close(fig)


def makale_se():
    # Khan vd., IEEE BITS 2026, Tablo II (tau_s=1.15 us) ve Tablo III (tau_s=4.7 us), bps/Hz
    nu = [100, 400, 800, 1600]
    z1, o1 = [0.92, 0.93, 1.00, 1.04], [0.85, 0.82, 0.83, 0.82]
    z2, o2 = [1.02, 0.93, 0.96, 0.95], [0.80, 0.81, 0.67, 0.38]
    fig, axs = plt.subplots(1, 2, figsize=(14, 5), sharey=True)
    x = np.arange(4); w = 0.38
    for ax, z, o, t in zip(axs, [z1, z2], [o1, o2], ['Küçük hücre (τ_s = 1,15 µs)', 'Büyük hücre (τ_s = 4,7 µs)']):
        b1 = ax.bar(x - w / 2, z, w, color=NAVY, label='Zak-OTFS')
        b2 = ax.bar(x + w / 2, o, w, color=RED, label='CP-OFDM (5G NR)')
        ax.bar_label(b1, fmt='%.2f', fontsize=10); ax.bar_label(b2, fmt='%.2f', fontsize=10)
        ax.set_xticks(x, [f'{n} Hz' for n in nu]); ax.set_xlabel('Maksimum Doppler ν_max')
        ax.set_title(t); ax.grid(axis='y', alpha=0.3)
    axs[0].set_ylabel('Spektral verim [bit/s/Hz]'); axs[0].legend(loc='lower left')
    fig.suptitle('Makale 3 verisi: Khan vd. (2026), Veh-A, SNR = 12 dB, BLER ≤ 0,1', fontweight='bold')
    fig.tight_layout(); fig.savefig(os.path.join(SEK, '07_makale_se.png'), facecolor='white'); plt.close(fig)


def izgara():
    fig, axs = plt.subplots(1, 2, figsize=(14, 5))
    for ax, (bx, by, xl, yl, t, c) in zip(axs, [
            ('Zaman  (adım T)', 'Frekans  (adım Δf)', 'n (sembol)', 'm (alt taşıyıcı)', 'OFDM: zaman-frekans ızgarası', TEAL),
            ('Doppler  (adım 1/NT)', 'Gecikme  (adım 1/MΔf)', 'l', 'k', 'OTFS: gecikme-Doppler ızgarası', NAVY)]):
        for i in range(8):
            for j in range(6):
                ax.add_patch(plt.Rectangle((i, j), 0.9, 0.9, color=c, alpha=0.18 + 0.1 * ((i + j) % 2)))
        ax.set_xlim(-0.2, 8); ax.set_ylim(-0.2, 6); ax.set_xticks([]); ax.set_yticks([])
        ax.set_xlabel(bx); ax.set_ylabel(by); ax.set_title(t, color=c)
    axs[0].add_patch(plt.Rectangle((3, 2), 0.9, 0.9, color=RED))
    axs[0].text(3.45, 3.2, 'Bir sembol =\nbir alt taşıyıcı ×\nbir zaman dilimi', ha='center', fontsize=10, color=RED)
    for i in range(8):
        for j in range(6):
            axs[1].add_patch(plt.Rectangle((i, j), 0.9, 0.9, fc='none', ec=RED, lw=0.6, alpha=0.5))
    axs[1].add_patch(plt.Rectangle((3, 2), 0.9, 0.9, color=RED))
    axs[1].text(4, 4.6, 'Bir DD sembolü,\nISFFT ile TF düzleminin\nTAMAMINA yayılır → tam çeşitleme',
                ha='center', fontsize=10, color=RED, bbox=dict(fc='white', ec=RED))
    fig.tight_layout(); fig.savefig(os.path.join(SEK, '08_izgara.png'), facecolor='white'); plt.close(fig)


if __name__ == '__main__':
    blok_diyagramlari(); tf_vs_dd(); pilot(); izgara(); makale_se()
    if os.path.exists(os.path.join(SON, 'ber_hiz.csv')):
        ber_grafikleri()
    print('Sekiller:', sorted(os.listdir(SEK)))

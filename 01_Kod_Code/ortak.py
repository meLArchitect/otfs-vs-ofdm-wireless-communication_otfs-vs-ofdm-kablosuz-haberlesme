# -*- coding: utf-8 -*-
"""
Ortak araclar: OTFS ve OFDM verici/alici, Veh-A tabanli cift dagilimli kanal.
Common tools: OTFS and OFDM transceivers, Veh-A based doubly dispersive channel.

Melih Demir - Kablosuz Haberlesme, OTFS arastirma odevi (Aralik 2026)

Butun benzetim parametreleri burada; diger dosyalar buradan okur.
"""
import numpy as np

# ---------------- Sistem parametreleri (ben sectim, 5G NR'ye yakin) ----------------
M = 64            # gecikme (delay) ekseni bin sayisi = alt tasiyici sayisi
N = 16            # Doppler ekseni bin sayisi = OFDM sembol sayisi
DF = 15e3         # alt tasiyici araligi [Hz]
T = 1 / DF        # sembol suresi [s]  (66.7 us)
FS = M * DF       # ornekleme hizi [Hz] (0.96 MHz)
TS = 1 / FS       # ornek suresi [s]   (1.04 us)
FC = 4e9          # tasiyici frekansi [Hz]
C = 3e8
CP_OFDM = 8       # OFDM: her sembolde CP (ornek)  -> verim 64/72
CP_OTFS = 8       # OTFS: cerceve basina TEK CP     -> verim 1024/1032

# ITU Veh-A (ITU-R M.1225): gecikmeler [s] ve guc [dB]
VEHA_TAU = np.array([0, 0.31, 0.71, 1.09, 1.73, 2.51]) * 1e-6
VEHA_PDB = np.array([0, -1, -9, -10, -15, -20], dtype=float)

QPSK = np.array([1 + 1j, -1 + 1j, -1 - 1j, 1 - 1j]) / np.sqrt(2)   # Gray: 00,10,11,01
QPSK_BITS = np.array([[0, 0], [1, 0], [1, 1], [0, 1]])


def nu_max(v_kmh, fc=FC):
    """Maksimum Doppler kaymasi [Hz]."""
    return v_kmh / 3.6 * fc / C


def kanal_uret(v_kmh, rng):
    """Veh-A yollari: gecikme (ornek, kesirli olmayan en yakin), Doppler (Jakes, kesirli), kazanc."""
    p = 10 ** (VEHA_PDB / 10)
    p = p / p.sum()
    g = np.sqrt(p / 2) * (rng.standard_normal(6) + 1j * rng.standard_normal(6))
    l = np.round(VEHA_TAU / TS).astype(int)             # 0,0,1,1,2,2 ornek
    th = rng.uniform(0, 2 * np.pi, 6)
    nu = nu_max(v_kmh) * np.cos(th)                    # Jakes benzeri
    return l, nu, g


def kanal_uygula(s, l, nu, g):
    """Zaman alani: r[n] = sum_i g_i e^{j2pi nu_i n Ts} s[n-l_i]  (s, CP'li sinyal)."""
    n = np.arange(len(s))
    r = np.zeros(len(s), complex)
    for li, ni, gi in zip(l, nu, g):
        sh = np.zeros(len(s), complex)
        sh[li:] = s[:len(s) - li]
        r += gi * np.exp(2j * np.pi * ni * n * TS) * sh
    return r


def kanal_matrisi(L, l, nu, g, cp):
    """CP eklenip cikarildiktan sonra etkin L x L zaman alani kanal matrisi."""
    H = np.zeros((L, L), complex)
    n = np.arange(L)
    for li, ni, gi in zip(l, nu, g):
        P = np.roll(np.eye(L), li, axis=0)               # dairesel kaydirma (CP sayesinde)
        D = np.diag(np.exp(2j * np.pi * ni * (n + cp) * TS))
        H += gi * D @ P
    return H


# ---------------- OTFS (Rect pulse, cerceve basina tek CP, Zak/DZT gerceklemesi) ----------------
def otfs_mod(X):
    """X: M x N DD alani semboller -> zaman alani (CP'siz) MN ornek.
    ISFFT + Heisenberg (rect) = gecikme ekseninde IFFT YOK, Doppler ekseninde IDFT:
        s = vec( X * F_N^H )   (sutun sutun)"""
    Xt = np.fft.ifft(X, axis=1) * np.sqrt(N)           # Doppler -> zaman (Zak tersi)
    return Xt.reshape(-1, order='F')


def otfs_demod(r):
    """Zaman alani MN ornek -> DD alani M x N."""
    Y = r.reshape(M, N, order='F')
    return np.fft.fft(Y, axis=1) / np.sqrt(N)


def otfs_esdeger_matris():
    """vec(X) -> s donusumu: s = (F_N^H kron I_M) x."""
    FN = np.fft.fft(np.eye(N)) / np.sqrt(N)
    return np.kron(FN.conj().T, np.eye(M))


# ---------------- OFDM (her sembolde CP) ----------------
def ofdm_mod(X):
    """X: M x N TF alani -> N sembol, her biri CP'li."""
    x = np.fft.ifft(X, axis=0) * np.sqrt(M)
    x = np.vstack([x[-CP_OFDM:, :], x])
    return x.reshape(-1, order='F')


def ofdm_demod(r):
    R = r.reshape(M + CP_OFDM, N, order='F')[CP_OFDM:, :]
    return np.fft.fft(R, axis=0) / np.sqrt(M)


def qpsk_bit_hata(xhat, bits):
    """En yakin QPSK noktasina karar ver, bit hatasi say."""
    idx = np.argmin(np.abs(xhat.reshape(-1, 1) - QPSK.reshape(1, -1)), axis=1)
    return np.sum(QPSK_BITS[idx] != bits)


def lmmse(H, y, n0):
    """x = (H^H H + n0 I)^-1 H^H y"""
    A = H.conj().T @ H + n0 * np.eye(H.shape[1])
    return np.linalg.solve(A, H.conj().T @ y)

# -*- coding: utf-8 -*-
"""
Raporu uretir: 01_Rapor_Report/KBA_OTFS_Rapor_Melih_Demir.docx
Denklemler matplotlib mathtext ile PNG'ye cevrilir (her programda gorunur).
Benzetim sayilari 04_Sonuclar_Results/*.csv dosyalarindan okunur; elle sayi yazilmaz.
"""
import os, csv
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from docx import Document
from docx.shared import Pt, Cm, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml.ns import qn
from docx.oxml import OxmlElement
from ortak import M, N, DF, FC, TS, CP_OFDM, CP_OTFS, nu_max

KOK = os.path.dirname(os.path.abspath(__file__))
SEK = os.path.join(KOK, '..', '05_Sekiller_Figures')
SON = os.path.join(KOK, '..', '04_Sonuclar_Results')
RAP = os.path.join(KOK, '..', '01_Rapor_Report')
DENK = os.path.join(SEK, 'denklemler')
os.makedirs(DENK, exist_ok=True)
NAVY = RGBColor(0x1B, 0x2F, 0x5E)
RED = RGBColor(0xB8, 0x23, 0x2B)

# ---------------------------------------------------------------- sonuclar
def oku(ad):
    with open(os.path.join(SON, ad)) as f:
        return list(csv.DictReader(f))

snr = oku('ber_snr.csv'); hiz = oku('ber_hiz.csv')
def b(rows, **kw):
    for r in rows:
        if all(str(r[k]) == str(v) for k, v in kw.items()):
            return r
def e(x):
    x = float(x)
    if x == 0: return '0 (hata yok)'
    m, p = f'{x:.1e}'.split('e')
    return f'{m.replace(".", ",")}×10^{int(p)}'
def snr_for(rows, key, hedef):
    """BER'in hedefin altina indigi ilk SNR (dogrusal ara degerleme, log BER)."""
    s = [float(r['snr_db']) for r in rows]; y = [max(float(r[key]), 1e-9) for r in rows]
    for i in range(1, len(s)):
        if y[i] <= hedef < y[i - 1]:
            a = (np.log10(hedef) - np.log10(y[i - 1])) / (np.log10(y[i]) - np.log10(y[i - 1]))
            return s[i - 1] + a * (s[i] - s[i - 1])
    return None

r500 = [r for r in snr if r['hiz_kmh'] == '500']
r120 = [r for r in snr if r['hiz_kmh'] == '120']
S = {}
for k in ['OFDM-1tap', 'OFDM-LMMSE', 'OTFS-LMMSE']:
    S[k] = snr_for(r500, k, 1e-3)
def sdb(x): return 'ulaşılamadı (24 dB’ye kadar)' if x is None else f'≈{x:.1f} dB'.replace('.', ',')

# ---------------------------------------------------------------- denklem
_say = [0]
def denklem_png(tex, ad, fs=17):
    yol = os.path.join(DENK, ad + '.png')
    fig = plt.figure(figsize=(0.01, 0.01))
    fig.text(0, 0, f'${tex}$', fontsize=fs, color='#18223A')
    fig.savefig(yol, dpi=300, bbox_inches='tight', pad_inches=0.04, transparent=False, facecolor='white')
    plt.close(fig)
    return yol

doc = Document()
st = doc.styles['Normal']; st.font.name = 'Calibri'; st.font.size = Pt(11)
st.element.rPr.rFonts.set(qn('w:eastAsia'), 'Calibri')
for s in doc.sections:
    s.left_margin = s.right_margin = Cm(2.3); s.top_margin = s.bottom_margin = Cm(2.0)

def P(text='', bold=False, italic=False, size=None, color=None, align=None, after=6):
    p = doc.add_paragraph()
    _runs(p, text, bold, italic, size, color)
    if align == 'c': p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    elif align != 'l': p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    p.paragraph_format.space_after = Pt(after)
    return p

def _runs(p, text, bold=False, italic=False, size=None, color=None):
    # **kalin** isaretlemesi
    parts = text.split('**')
    for i, t in enumerate(parts):
        if not t: continue
        r = p.add_run(t); r.bold = bold or (i % 2 == 1); r.italic = italic
        if size: r.font.size = Pt(size)
        if color: r.font.color.rgb = color

def H(text, lvl=1):
    h = doc.add_heading(text, level=lvl)
    for r in h.runs:
        r.font.color.rgb = NAVY if lvl == 1 else RED; r.font.name = 'Calibri'
    return h

def EQ(tex, fs=17):
    _say[0] += 1
    yol = denklem_png(tex, f'd{_say[0]:02d}', fs)
    t = doc.add_table(rows=1, cols=2); t.alignment = WD_TABLE_ALIGNMENT.CENTER
    c0, c1 = t.rows[0].cells
    c0.width = Cm(14.5); c1.width = Cm(1.8)
    p = c0.paragraphs[0]; p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    from PIL import Image
    w, h = Image.open(yol).size
    p.add_run().add_picture(yol, height=Cm(min(h / 300 * 2.54, 2.2)) if w / h < 9 else None,
                            width=Cm(min(w / 300 * 2.54, 14)) if w / h >= 9 else None)
    q = c1.paragraphs[0]; q.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    q.add_run(f'({_say[0]})')
    c1.vertical_alignment = c0.vertical_alignment = 1
    return _say[0]

def FIG(ad, cap, w=16):
    p = doc.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.add_run().add_picture(os.path.join(SEK, ad), width=Cm(w))
    c = P(cap, italic=True, size=9.5, align='c', after=10)

def TAB(rows, widths=None, header=True, fs=9.5):
    t = doc.add_table(rows=len(rows), cols=len(rows[0])); t.style = 'Table Grid'
    t.alignment = WD_TABLE_ALIGNMENT.CENTER
    for i, row in enumerate(rows):
        for j, val in enumerate(row):
            c = t.cell(i, j); c.text = ''
            p = c.paragraphs[0]; _runs(p, str(val), bold=(header and i == 0), size=fs)
            if header and i == 0:
                sh = OxmlElement('w:shd'); sh.set(qn('w:fill'), '1B2F5E'); c._tc.get_or_add_tcPr().append(sh)
                for r in p.runs: r.font.color.rgb = RGBColor(255, 255, 255)
            elif j == 0:
                sh = OxmlElement('w:shd'); sh.set(qn('w:fill'), 'F6F7F9'); c._tc.get_or_add_tcPr().append(sh)
            if widths: c.width = Cm(widths[j])
    doc.add_paragraph().paragraph_format.space_after = Pt(2)
    return t

def BUL(items):
    for it in items:
        p = doc.add_paragraph(style='List Bullet'); _runs(p, it)
        p.paragraph_format.space_after = Pt(2); p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY

# ================================================================= KAPAK
p = doc.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER
p.add_run().add_picture(os.path.join(KOK, '..', '06_Sunum_Presentation', 'varliklar', 'kku_logo.png'), width=Cm(4))
P('T.C. KIRIKKALE ÜNİVERSİTESİ', True, size=14, align='c', after=0)
P('Fen Bilimleri Enstitüsü · Elektrik-Elektronik Mühendisliği ABD', size=12, align='c', after=0)
P('Kablosuz Haberleşme Dersi · Araştırma Ödevi', size=12, align='c', after=30)
P('OTFS: Orthogonal Time Frequency Space', True, size=22, color=NAVY, align='c', after=4)
P('Dikgen Zaman-Frekans-Uzay Modülasyonu — Çalışma İlkesi, Matematiksel Temeli, OFDM ile Karşılaştırma ve Güncel Makale İncelemesi',
  size=13, color=RED, align='c', after=40)
P('Hazırlayan: Melih Demir (268804008)', True, size=12, align='c', after=2)
P('Ders Sorumlusu: Dr. Öğr. Üyesi Zeynep B. Kaykaç Eğilmez', size=12, align='c', after=2)
P('Aralık 2026', size=12, align='c', after=2)
doc.add_page_break()

# ================================================================= OZET
H('Özet')
P('Bu raporda, araştırma konuları arasından **OTFS (Orthogonal Time Frequency Space)** seçilmiştir. OTFS, bilgiyi '
  'OFDM’deki gibi zaman-frekans (TF) ızgarasına değil, **gecikme-Doppler (DD)** ızgarasına yerleştiren bir modülasyondur. '
  'Yüksek hızda (hızlı tren, uçak, LEO uydu, İHA) kanal TF düzleminde milisaniyeler içinde değişirken, aynı kanal DD '
  'düzleminde birkaç sabit noktadan oluşur. OTFS bu “seyrek ve yavaş değişen” görünümden yararlanarak hem Doppler’e '
  'dayanıklılık hem de tam zaman-frekans çeşitlemesi sağlar.')
P(f'Rapor; (i) tekniğin matematiksel temelini (çift dağılımlı kanal, ISFFT/SFFT, Zak dönüşümü, DD giriş-çıkış ilişkisi), '
  f'(ii) verici/alıcı blok diyagramlarını, (iii) OFDM ile karşılaştırmayı, (iv) 2023 ve sonrası yayımlanmış üç IEEE '
  f'makalesinin teknik incelemesini ve (v) kendi Python benzetimimi içerir. Benzetimde Veh-A kanalı, 4 GHz ve 500 km/h '
  f'için BER = 10⁻³ hedefine OTFS {sdb(S["OTFS-LMMSE"])} SNR ile ulaşırken klasik tek katsayılı OFDM {sdb(S["OFDM-1tap"])}.')

# ================================================================= 1 GIRIS
H('1. Giriş ve Geliştirilme Amacı')
P('4G ve 5G’nin fiziksel katmanı CP-OFDM’dir. OFDM geniş bandı çok sayıda dar alt taşıyıcıya böler; döngüsel önek (CP) '
  'sayesinde frekans seçici kanal her alt taşıyıcıda “düz” görünür ve eşitleme tek bir bölmeyle yapılır. Bu yapı, '
  '**kanal bir OFDM sembolü boyunca sabit** kaldığı sürece mükemmel çalışır.')
P('Hareket arttığında iki sorun ortaya çıkar. Birincisi **Doppler kayması** ν = v·f_c / c alt taşıyıcıların dikgenliğini '
  'bozar ve **taşıyıcılar arası girişim (ICI)** oluşur. İkincisi kanalın **uyum zamanı** T_c ≈ 0,423/ν_max kısalır; '
  'kanal kestirimi için pilotları daha sık koymak gerekir ve ek yük artar. Örneğin 4 GHz’de 500 km/h için '
  f'ν_max ≈ {nu_max(500):.0f} Hz ve T_c ≈ {0.423/nu_max(500)*1e3:.2f} ms’dir; yani kanal yaklaşık her 3–4 OFDM sembolünde '
  'yeniden ölçülmelidir.')
P('OTFS, ilk kez Hadani vd. tarafından 2017’de önerilmiştir [1]. Temel fikir şudur: hızlı değişen şey kanalın kendisi '
  'değil, yolların **toplamının** TF düzlemindeki görüntüsüdür. Her yansıtıcının gecikmesi (mesafe) ve Doppler’i (bağıl hız) '
  'milisaniyeler boyunca neredeyse sabittir. Bilgiyi doğrudan bu (τ, ν) düzlemine koyarsak, kanal her sembolü aynı, basit ve '
  'öngörülebilir biçimde etkiler. 6G’de yüksek hızlı tren (≥500 km/h), uçak, LEO uydu (Doppler onlarca kHz) ve mmWave/THz '
  '(Doppler taşıyıcıyla orantılı büyür) senaryoları bu fikri cazip kılmaktadır [7], [9].')

H('OTFS’nin OFDM’ye göre getirdiği yenilikler', 2)
BUL(['**Yeni sinyal düzlemi:** semboller TF ızgarası yerine DD ızgarasına yerleştirilir; kanal 2B dairesel evrişim gibi davranır.',
     '**Tam çeşitleme:** ISFFT, her DD sembolünü bütün TF düzlemine yayar; sembol, kanalın bütün frekans ve zaman sönümlemelerini görür (Şekil 2).',
     '**Seyrek ve yavaş değişen kanal:** P yollu kanal DD’de yalnızca P katsayı ile tanımlanır; tek bir pilotla çerçeve boyunca kestirilebilir.',
     '**Doppler’i düşman değil, çeşitleme kaynağı olarak görmek:** farklı Doppler’li yollar DD’de ayrışır ve alıcıda birleştirilir.',
     '**Geriye uyumluluk:** OTFS, mevcut bir OFDM modemin önüne ISFFT, arkasına SFFT eklenerek gerçeklenebilir (Şekil 4).',
     '**Algılama ile bütünleşme (ISAC):** DD düzlemi doğrudan radarın menzil-hız düzlemidir; aynı dalga biçimi hem haberleşme hem algılama yapar [4].'])

# ================================================================= 2 MATEMATIK
H('2. Çalışma Prensibi ve Matematiksel Temeller')
H('2.1 Çift dağılımlı (doubly-dispersive) kanal', 2)
P('Gecikme ve Doppler yayılımı olan doğrusal zamanla değişen kanalda alınan işaret, gecikme-Doppler yayılma fonksiyonu '
  'h(τ, ν) ile şöyle yazılır:')
EQ(r'r(t)=\int\!\!\int h(\tau,\nu)\,s(t-\tau)\,e^{j2\pi\nu(t-\tau)}\,d\tau\,d\nu + w(t)')
P('P ayrık yansıtıcıdan oluşan kanal için yayılma fonksiyonu P adet noktadan ibarettir:')
EQ(r'h(\tau,\nu)=\sum_{i=1}^{P} h_i\,\delta(\tau-\tau_i)\,\delta(\nu-\nu_i),\qquad \nu_i=\nu_{max}\cos\theta_i,\quad \nu_{max}=\frac{v\,f_c}{c}')
P('Aynı kanalın zaman-frekans görünümü H(t, f) ise bu noktaların Fourier toplamıdır ve sürekli dalgalanır (Şekil 1, sol):')
EQ(r'H(t,f)=\sum_{i=1}^{P} h_i\,e^{j2\pi\nu_i t}\,e^{-j2\pi f\tau_i}')
P('Şekil 1 aynı Veh-A kanalını iki düzlemde göstermektedir: TF düzleminde |H(t,f)| hem zamanda hem frekansta derin sönümler '
  'içerirken DD düzleminde yalnızca birkaç sabit tepe vardır. OTFS’nin bütün felsefesi bu şekildedir.')
FIG('03_tf_vs_dd_kanal.png', 'Şekil 1. Aynı Veh-A kanalı (500 km/h, 4 GHz): solda OFDM’nin gördüğü TF kanalı, sağda OTFS’nin gördüğü DD kanalı. '
    'Beyaz ×: gerçek yol konumları. (Kendi benzetimim, 02_sekiller.py)')

H('2.2 Izgaralar ve çözünürlük', 2)
P(f'OFDM, alt taşıyıcı aralığı Δf ve sembol süresi T = 1/Δf olan bir TF ızgarası kullanır. OTFS bunun “Fourier eşleniği” olan '
  f'DD ızgarasını kullanır. M alt taşıyıcı ve N sembollük bir çerçeve için DD ızgarasının çözünürlükleri şunlardır:')
EQ(r'\Delta\tau=\frac{1}{M\,\Delta f},\qquad \Delta\nu=\frac{1}{N\,T},\qquad \tau_i=\ell_i\,\Delta\tau,\quad \nu_i=(\kappa_i+\epsilon_i)\,\Delta\nu')
P(f'Benim benzetimimde M = {M}, N = {N}, Δf = {DF/1e3:.0f} kHz seçtim: Δτ = {TS*1e6:.2f} µs, Δν = {DF/N:.0f} Hz. ε_i ∈ (−½, ½] '
  '**kesirli Doppler** kısmıdır; gerçek kanallarda yollar ızgaraya tam oturmaz ve bu, OTFS literatürünün ana sorunlarından '
  'biridir (Bölüm 7).')
FIG('08_izgara.png', 'Şekil 2. Solda OFDM’nin TF ızgarası (bir sembol tek bir hücrede), sağda OTFS’nin DD ızgarası '
    '(bir DD sembolü ISFFT ile bütün TF düzlemine yayılır).', 15)

H('2.3 OTFS modülasyonu: ISFFT + Heisenberg dönüşümü', 2)
P('Verici, M×N DD sembol matrisi x[k, l]’yi önce ters simplektik sonlu Fourier dönüşümü (ISFFT) ile TF düzlemine taşır:')
EQ(r'X[n,m]=\frac{1}{\sqrt{NM}}\sum_{k=0}^{M-1}\sum_{l=0}^{N-1} x[k,l]\;e^{\,j2\pi\left(\frac{nl}{N}-\frac{mk}{M}\right)}')
P('Ardından Heisenberg dönüşümü (pratikte bildiğimiz OFDM modülatörü, yani IFFT) ile zaman işareti üretilir; g_tx(t) '
  'verici darbesidir (dikdörtgen darbede doğrudan OFDM’dir):')
EQ(r's(t)=\sum_{n=0}^{N-1}\sum_{m=0}^{M-1} X[n,m]\;g_{tx}(t-nT)\;e^{\,j2\pi m\Delta f\,(t-nT)}')
P('Alıcı tersini yapar: Wigner dönüşümü (OFDM demodülatörü, FFT) ile Y[n, m] elde edilir, sonra SFFT ile DD düzlemine dönülür:')
EQ(r'y[k,l]=\frac{1}{\sqrt{NM}}\sum_{n=0}^{N-1}\sum_{m=0}^{M-1} Y[n,m]\;e^{-j2\pi\left(\frac{nl}{N}-\frac{mk}{M}\right)}')
P('Dikdörtgen darbede ISFFT ile IFFT’nin gecikme ekseni üzerindeki işlemleri birbirini götürür; geriye yalnızca Doppler '
  'ekseninde N noktalı bir IDFT kalır. Bu, **Ayrık Zak Dönüşümü (DZT)** gerçeklemesidir ve benim kodumda (ortak.py, '
  'otfs_mod) tam olarak böyle yazılmıştır. Matris biçiminde, x = vec(X) için:')
EQ(r'\mathbf{s}=(\mathbf{F}_N^{H}\otimes\mathbf{I}_M)\,\mathbf{x},\qquad \mathbf{y}=(\mathbf{F}_N\otimes\mathbf{I}_M)\,\mathbf{r}')

H('2.4 Gecikme-Doppler giriş-çıkış ilişkisi', 2)
P('Çerçevenin başına tek bir CP eklenirse (CP ≥ en büyük gecikme), alıcıdaki zaman örnekleri r = H_t s + w olur. Burada '
  'Π dairesel kaydırma (gecikme), Δ = diag(e^{j2πn/MN}) ise Doppler faz döndürmesidir:')
EQ(r'\mathbf{H}_t=\sum_{i=1}^{P} h_i\,\mathbf{\Delta}^{\kappa_i+\epsilon_i}\,\mathbf{\Pi}^{\ell_i},\qquad \mathbf{y}=\mathbf{H}_{DD}\,\mathbf{x}+\mathbf{w},\quad \mathbf{H}_{DD}=(\mathbf{F}_N\otimes\mathbf{I}_M)\,\mathbf{H}_t\,(\mathbf{F}_N^H\otimes\mathbf{I}_M)')
P('Tam sayı gecikme ve Doppler durumunda bu ilişki eleman eleman çok sadedir: **her yol, DD ızgarasını (ℓ_i, κ_i) kadar '
  'dairesel olarak kaydırır ve bir faz ile çarpar** [2]:')
EQ(r'y[k,l]=\sum_{i=1}^{P} h_i\,e^{\,j2\pi\frac{(k-\ell_i)\kappa_i}{MN}}\;x\left[[k-\ell_i]_M,\,[l-\kappa_i]_N\right]+w[k,l]')
P('Bu, 2B dairesel evrişimdir: kanal, DD düzleminde zamanla değişmeyen bir filtre gibi davranır. Kesirli Doppler varsa '
  '(ε_i ≠ 0) her yol sadece bir noktaya değil, Doppler ekseni boyunca birkaç komşu hücreye “sızar” (Şekil 1 ve 3’teki yayılma).')

H('2.5 Zak-OTFS ve öngörülebilirlik (kristalleşme koşulu)', 2)
P('Yukarıdaki “çok taşıyıcılı OTFS” (MC-OTFS, OTFS 1.0) OFDM üzerine kuruludur. Hadani, Calderbank ve arkadaşları son '
  'yıllarda doğrudan **Zak dönüşümüne** dayanan Zak-OTFS’yi (OTFS 2.0) önermiştir [4]–[6]. Gecikme periyodu τ_p ve Doppler '
  'periyodu ν_p = 1/τ_p için Zak dönüşümü:')
EQ(r'\mathcal{Z}_x(\tau,\nu)=\sqrt{\tau_p}\sum_{n=-\infty}^{\infty} x(\tau+n\tau_p)\,e^{-j2\pi n\nu\tau_p},\qquad M=B\tau_p,\;\; N=T\nu_p')
P('Bu düzlemde kanal “bükülmüş evrişim” (twisted convolution) ile etki eder ve etkin filtre h_eff = w_rx ∗σ h ∗σ w_tx olur. '
  'Kanalın gecikme ve Doppler yayılımları periyotlardan küçükse giriş-çıkış ilişkisi **öngörülebilir ve sönümlemesizdir**. '
  'Yazarlar buna **kristalleşme koşulu** der:')
EQ(r'\tau_p>\tau_{max}-\tau_{min}\qquad \mathrm{ve}\qquad \nu_p>\nu_{max}-\nu_{min}')
P('Bu koşul sağlanırsa tek bir DD pilotunun cevabı, bütün diğer sembollerin cevabını belirler; yani fiziksel yolları tek '
  'tek bulmaya gerek kalmadan etkin filtre katsayıları alınan pilottan **doğrudan okunur** (“model-free” çalışma). Bu, '
  'Bölüm 6’daki makalelerin ortak noktasıdır.')

H('2.6 Kanal kestirimi ve sezim', 2)
P('**Gömülü pilot** [3]: DD çerçevesinin ortasına güçlü tek bir pilot konur; etrafına gecikme ekseninde ±ℓ_max, Doppler '
  'ekseninde (kesirli Doppler varsa bütün eksen boyunca) boş **koruma bölgesi** bırakılır. Alınan çerçevede pilot, kanalın '
  'DD cevabı kadar yayılır ve eşik ile katsayılar okunur (Şekil 3). Ek yük OFDM’nin dağınık pilotlarından çok daha küçüktür.')
FIG('04_pilot_dd.png', 'Şekil 3. Gömülü pilot: solda gönderilen DD çerçevesi, sağda 500 km/h Veh-A kanalından sonra alınan '
    'çerçeve. Pilot enerjisi koruma bölgesinde kalır, kanal buradan okunur.')
P('**Sezim:** y = H_DD x + w ilişkisi MN boyutludur (benim örneğimde 1024). Doğrudan LMMSE O((MN)³) maliyetlidir; '
  'bu yüzden literatürde H_DD’nin seyrekliğini kullanan **mesaj geçirme (MP)** [2], MRC/Rake, Gauss-Seidel, turbo ve '
  'derin öğrenme tabanlı sezicilerle karmaşıklık O(MN·P) mertebesine indirilir. Ben, karşılaştırma adil olsun diye OTFS '
  've OFDM için aynı LMMSE ilkesini kullandım:')
EQ(r'\hat{\mathbf{x}}=\left(\mathbf{H}_{DD}^H\mathbf{H}_{DD}+N_0\,\mathbf{I}\right)^{-1}\mathbf{H}_{DD}^H\,\mathbf{y}')

# ================================================================= 3 BLOK
H('3. Verici ve Alıcı Blok Diyagramları')
FIG('01_otfs_blok.png', 'Şekil 4. OTFS verici ve alıcı blok diyagramı. Yeşil bloklar mevcut OFDM modemdir; lacivert bloklar '
    'OTFS’nin eklediği ön/son işleme (ISFFT, SFFT ve DD eşitleyici).')
FIG('02_ofdm_blok.png', 'Şekil 5. Karşılaştırma için klasik OFDM verici ve alıcısı.')
P('İki şema yan yana konunca fark açıkça görünür: OTFS’nin **donanım çekirdeği OFDM ile aynıdır**. Değişen üç şey vardır: '
  '(1) vericide sembollerin DD ızgarasına konup ISFFT ile TF’ye yayılması, (2) CP’nin her sembol yerine **çerçeve başına '
  'bir kez** eklenebilmesi (CP-OTFS) ve (3) alıcıda tek katsayılı eşitleyici yerine **2B DD eşitleyici** kullanılması. '
  'Bu sonuncusu OTFS’nin asıl maliyetidir.')

# ================================================================= 4 KARSILASTIRMA
H('4. OFDM ile Karşılaştırmalı Avantaj ve Dezavantajlar')
TAB([
    ['Ölçüt', 'OFDM (CP-OFDM, 4G/5G)', 'OTFS'],
    ['Sembolün yerleştiği düzlem', 'Zaman-frekans (t, f)', 'Gecikme-Doppler (τ, ν)'],
    ['Kanalın görünümü', 'Her alt taşıyıcıda farklı ve zamanla hızla değişen tek katsayı', 'Az sayıda, çerçeve boyunca neredeyse sabit DD katsayısı (seyrek)'],
    ['Doppler’e dayanıklılık', 'Zayıf: Doppler ICI üretir, dikgenlik bozulur', 'Güçlü: Doppler DD’de bir kaydırmadır, eşitleyici tarafından giderilir'],
    ['Çeşitleme (kodlamasız)', 'Her sembol tek bir sönümleme görür → çeşitleme 1', 'Her sembol bütün TF düzlemine yayılır → tam çeşitleme (yol sayısına kadar)'],
    ['Kanal kestirimi', 'Sık dağınık pilot (DMRS); hız arttıkça ek yük artar', 'Tek gömülü pilot + koruma; ek yük hızdan büyük ölçüde bağımsız'],
    ['CP ek yükü', f'Her sembolde CP (benzetimde {CP_OFDM}/{M+CP_OFDM} = %{100*CP_OFDM/(M+CP_OFDM):.1f})', f'Çerçeve başına tek CP mümkün (benzetimde {CP_OTFS}/{M*N+CP_OTFS} = %{100*CP_OTFS/(M*N+CP_OTFS):.1f})'],
    ['Eşitleyici karmaşıklığı', 'Çok düşük: alt taşıyıcı başına bir bölme, O(M log M)', 'Yüksek: 2B eşitleme (MP, LMMSE…), O(MN·P) – O((MN)³)'],
    ['Gecikme (latency)', 'Sembol sembol işlenir, düşük', 'Bütün çerçeve beklenir; daha yüksek'],
    ['PAPR', 'Yüksek (Gauss benzeri)', 'MC-OTFS’te OFDM’ye benzer/biraz düşük; Zak-OTFS nokta pilotunda ≈15 dB, yayılı pilotla ≈6 dB (Mohammed vd., arXiv:2404.04182)'],
    ['Çok kullanıcı / esnek kaynak', 'Çok olgun (OFDMA, kaynak blokları)', 'Araştırma aşamasında (DD alanında kaynak ayırma)'],
    ['MIMO ve standart', 'Olgun, 3GPP’de standart', 'Ön araştırma; 6G adayı olarak tartışılıyor'],
    ['Algılama (ISAC)', 'Mümkün ama dolaylı', 'Doğal: DD = radarın menzil-hız haritası'],
    ['Düşük hızda başarım', 'Çok iyi ve en basit çözüm', 'Benzer; ek karmaşıklık kazanç getirmeyebilir'],
], widths=[3.6, 6.3, 6.3])
P('Tablo 1. OTFS ve OFDM’nin karşılaştırması (kaynaklar: [1]–[9] ve kendi benzetimim).', italic=True, size=9.5, align='c')

H('Avantajlar (özet)', 2)
BUL(['Yüksek Doppler’de (yüksek hız, yüksek taşıyıcı frekansı) OFDM’ye göre belirgin BER ve spektral verim kazancı.',
     'Tam çeşitleme sayesinde kodlamasız durumda bile BER eğrisi daha dik düşer.',
     'Pilot ve CP ek yükü daha az; kanal bilgisi çerçeve boyunca geçerli.',
     'Radar ile ortak dalga biçimi (ISAC) için doğal aday.'])
H('Dezavantajlar (özet)', 2)
BUL(['Alıcı karmaşıklığı ve bellek ihtiyacı fazla; 2B eşitleme gerekir.',
     'Çerçeve tabanlı işleme yüzünden gecikme artar; URLLC için uygun olmayabilir.',
     'Kesirli gecikme/Doppler, yol sızıntısı ve faz gürültüsü kestirimi zorlaştırır.',
     'Koruma bölgesi, çok kullanıcılı erişim ve MIMO tasarımı henüz olgun değil; standart desteği yok.',
     'Düşük hareketlilikte OFDM ile benzer başarım verir; ek maliyet her zaman haklı değildir.'])

# ================================================================= 5 BENZETIM
H('5. Kendi Benzetimim: OTFS ve OFDM’nin Yüksek Hızda Karşılaştırılması')
P(f'Teoriyi sınamak için Python’da (numpy) bir benzetim yazdım (03_Kod_Code/). **Bu değerleri ben seçtim:** M = {M} alt taşıyıcı, '
  f'N = {N} sembol, Δf = {DF/1e3:.0f} kHz (5G NR ile aynı), f_c = {FC/1e9:.0f} GHz, 4-QAM (QPSK), kodlamasız. Kanal ITU Veh-A '
  '(6 yol; 0 / 0,31 / 0,71 / 1,09 / 1,73 / 2,51 µs; 0 / −1 / −9 / −10 / −15 / −20 dB), her yolun Doppler’i ν_i = ν_max cos θ_i '
  '(Jakes modeli, kesirli Doppler dâhil). Alıcıda kanal tam bilinir (mükemmel CSI). Her nokta için 30 çerçeve '
  f'(61 440 bit) koşulmuştur. Üç alıcı karşılaştırılmıştır:')
BUL(['**OFDM-1tap:** klasik OFDM, alt taşıyıcı başına tek katsayılı MMSE (bugünkü 4G/5G alıcısı).',
     '**OFDM-LMMSE:** aynı OFDM, ancak ICI’yi de hesaba katan tam LMMSE (OFDM için en iyi doğrusal alıcı).',
     '**OTFS-LMMSE:** OTFS, DD alanında tam çerçeve LMMSE.'])
FIG('05_ber_snr.png', 'Şekil 6. BER – SNR, solda 500 km/h, sağda 120 km/h. (01_otfs_ofdm_ber.py → ber_snr.csv)')
a = b(r500, snr_db=24); c = b(r120, snr_db=24); a16 = b(r500, snr_db=16)
P(f'**Sonuç 1 – çeşitleme kazancı.** 500 km/h’te, 24 dB SNR’de BER değerleri: OFDM-1tap {e(a["OFDM-1tap"])}, '
  f'OFDM-LMMSE {e(a["OFDM-LMMSE"])}, OTFS {e(a["OTFS-LMMSE"])}. BER = 10⁻³ için gereken SNR: OFDM-1tap {sdb(S["OFDM-1tap"])}, '
  f'OFDM-LMMSE {sdb(S["OFDM-LMMSE"])}, OTFS {sdb(S["OTFS-LMMSE"])}. OTFS eğrisinin eğimi belirgin biçimde daha diktir; '
  'bu, Bölüm 1 ve Şekil 2’de anlatılan **tam çeşitlemenin** sayısal kanıtıdır. OFDM’de her sembol tek bir alt taşıyıcının sönümlemesini '
  'gördüğü için eğri Rayleigh kanalındaki gibi yavaş (10 dB’de bir dekat) düşer.')
P(f'**Sonuç 2 – ICI’yi bilmek OFDM’yi kurtarmaz.** OFDM’ye ICI dahil en iyi doğrusal alıcıyı verdiğimde bile '
  f'({e(a["OFDM-LMMSE"])}) OTFS’nin gerisinde kalıyor. Demek ki OTFS’nin üstünlüğü yalnızca “ICI’ye dayanıklılık” değil, '
  'sembolü bütün TF düzlemine yaymasından gelen çeşitlemedir. Bu, Huang–Farhang–Chen [8] gibi çalışmaların da vurguladığı '
  'üzere, **kodlamasız** karşılaştırmanın OTFS’ye avantaj sağladığı anlamına gelir; güçlü kanal kodlaması OFDM’ye de frekans '
  'çeşitlemesi kazandırır ve fark daralır (Bölüm 6.4’teki değerlendirmeme bakınız).')
FIG('06_ber_hiz.png', 'Şekil 7. SNR = 20 dB’de BER’in hızla değişimi (01_otfs_ofdm_ber.py → ber_hiz.csv).', 13.5)
h0 = b(hiz, hiz_kmh=0); h500 = b(hiz, hiz_kmh=500); h1200 = b(hiz, hiz_kmh=1200)
P(f'**Sonuç 3 – hız.** Şekil 7’de SNR 20 dB’de sabit tutulup hız 0’dan 1200 km/h’e çıkarılmıştır. OFDM-1tap’ın BER’i '
  f'{e(h0["OFDM-1tap"])} (0 km/h) → {e(h500["OFDM-1tap"])} (500 km/h) → {e(h1200["OFDM-1tap"])} (1200 km/h) olur; '
  f'OTFS’de ise {e(h0["OTFS-LMMSE"])} → {e(h500["OTFS-LMMSE"])} → {e(h1200["OTFS-LMMSE"])}. Durağan kanalda tüm yollar aynı '
  'Doppler bininde olduğundan OTFS yalnızca gecikme çeşitlemesi görür; hız arttıkça yollar Doppler ekseninde ayrışır ve OTFS '
  '**Doppler’i ek çeşitleme olarak** kullanır. OFDM için ise Doppler yalnızca girişimdir.')
P('**Sınırlamalarım:** (i) mükemmel CSI varsaydım; gerçekte OTFS’de kesirli Doppler kestirim hatası, OFDM’de pilot ek yükü '
  'sonuçları değiştirir. (ii) Kodlamasız 4-QAM kullandım. (iii) Gecikmeleri en yakın örneğe yuvarladım (1,04 µs). '
  '(iv) LMMSE’nin O((MN)³) maliyetini görmezden geldim; pratikte MP gibi düşük karmaşıklıklı sezici gerekir.')

# ================================================================= 6 MAKALELER
H('6. Makale İncelemeleri')
P('Bu bölümde 2023 ve sonrasında IEEE’de yayımlanmış üç makale incelenmiştir. Üçü de aynı araştırma grubundan '
  '(Duke Üniv. – Calderbank, IIT Delhi – Mohammed, IISc – Chockalingam, Cohere Technologies – Hadani) gelir ve birbirini '
  'tamamlayan bir hikâye anlatır: **teori (A) → kodlama ile pratik başarım (B) → 5G OFDM ile sistem düzeyinde kıyas (C)**.')

H('6.1 Makale A — Öngörülebilirlik teorisi (IEEE BITS, 2023)', 2)
P('S. K. Mohammed, R. Hadani, A. Chockalingam, R. Calderbank, “OTFS—Predictability in the Delay-Doppler Domain and Its Value '
  'to Communication and Radar Sensing,” IEEE BITS the Information Theory Magazine, c. 3, s. 2, ss. 7–31, Haz. 2023. '
  'DOI: 10.1109/MBITS.2023.3319595', italic=True, size=10)
P('**Amaç.** Zak-OTFS giriş-çıkış ilişkisinin hangi koşulda **öngörülebilir** ve **sönümlemesiz** olduğunu göstermek; '
  'fiziksel kanalı kestirmeden, tek bir pilottan ilişkiyi doğrudan öğrenen “model-free” çalışmanın mümkün olduğunu '
  'kanıtlamak ve OFDM tabanlı MC-OTFS ile Zak-OTFS’yi karşılaştırmak.')
P('**Yöntem.** Ayrık DD işaretini yarı-periyodik x_dd[k+nM, l+mN] = x[k,l]·e^{j2πnl/N} olarak tanımlar; kanalı bükülmüş '
  'evrişimle h_eff = w_rx ∗σ h_phy ∗σ w_tx olarak modeller. h_eff’i öngörülebilir ve öngörülemez iki parçaya ayıran '
  '“kristal ayrışımını” verir; öngörülemez kısım, gecikme/Doppler yayılımları periyotları aştığında DD **örtüşmesinden '
  '(aliasing)** doğar ve kristalleşme koşulu (makalenin Denk. 12’si) sağlandığında tam olarak sıfırlanır. Pilot (M/2, N/2)’ye konursa '
  'filtre katsayıları alınan pilottan bir faz düzeltmesiyle okunur. Darbe olarak sinc ve kök-yükseltilmiş kosinüs '
  '(RRC, β_τ = 0,1, β_ν = 0,2) incelenir.')
P('**Kanal modeli ve parametreler.** İki yollu öğretici örnek ((0 µs, +815 Hz), (5 µs, −815 Hz)); altı yollu Veh-A '
  '(ν_max = 815 Hz, Doppler yayılımı 1,63 kHz, gecikme yayılımı 2,5 µs); çözülebilir 5 yollu kanal (Doppler yayılımı '
  '4,375 kHz). B = 0,96 MHz, T = 1,6 ms, ν_p = 15–30 kHz, M×N = 64×24 ve 128×12.')
P('**Ölçütler.** Bağıl öngörü hatası (RPE), kodlamasız BER (SNR’a ve ν_max’a göre), 4-QAM, LMMSE eşitleme.')
P('**Sonuçlar.** Kristal bölgede RPE sinc darbede yaklaşık −20 dB, RRC’de yaklaşık −50 dB’dir; koşul bozulunca 0 dB’e '
  'yaklaşır. Veh-A kanalında Zak-OTFS, TDM ve FDM’den iyidir; yalnız gecikmeli kanalda TDM’yi, yalnız Doppler’li kanalda '
  'FDM’yi izler. Model-free çalışma, mükemmel kanal bilgisine çok yakındır; model-dependent yaklaşım (yolları tek tek '
  'kestirme) çözülemeyen yollarda hata tabanına oturur. MC-OTFS’in RPE’si Zak-OTFS’ten büyüktür ve Doppler arttıkça daha '
  'çabuk bozulur.')
P('**Güçlü yönler.** OTFS’ye sağlam bir matematiksel temel verir; “neden çalışıyor ve nerede bozuluyor” sorusunu tek bir '
  'koşula (kristalleşme) bağlar. Radar belirsizlik fonksiyonu ile haberleşmeyi aynı çerçevede ele alır.')
P('**Sınırlamalar.** Bir dergi öğreticisidir; kodlama, çok kullanıcı ve donanım bozulmaları yoktur. Karşılaştırmalar '
  'kodlamasızdır ve çoğunlukla ideal giriş-çıkış bilgisi varsayar. Sinc darbe sızıntısı, RRC ise bant/süre genişlemesi '
  'maliyeti getirir.')

H('6.2 Makale B — Zak-OTFS ve LDPC kodları (IEEE ICC, 2024)', 2)
P('B. Dabak, V. Khammammetti, S. K. Mohammed, R. Calderbank, “Zak-OTFS and LDPC Codes,” ICC 2024 – IEEE International '
  'Conference on Communications, ss. 3785–3790, Haz. 2024. DOI: 10.1109/ICC51166.2024.10622586', italic=True, size=10)
P('**Amaç.** Makale A’daki model-free alıcıda DD hücrelerinin güvenilirliği eşit değildir: pilota yakın hücreler daha '
  'doğru kestirilir. Bu bilgiyi LDPC kodlamasında kullanarak güvenilir haberleşmenin mümkün olduğu Doppler aralığını genişletmek.')
P('**Yöntem.** Pilot (M/2, N/2)’ye konur, H_DD (MN×MN) pilot cevabından kurulur ve MMSE eşitleme yapılır. RPE ısı '
  'haritaları güvenilirlik haritası olarak kullanılır: düşük Doppler’de güvenilir hücreler bütün gecikme eksenini kaplayan '
  'bir dikdörtgendir; yüksek Doppler’de pilotun etrafında toplanır. İki yerleştirme önerilir: “RPE yerleştirme” (kâhin, '
  'gerçeklenemez) ve pratik “şerit (strip) yerleştirme” — bilgi bitleri pilotu ortalayan bir şeride, eşlik bitleri dışarıya. '
  'Kod: oran 1/2, blok uzunluğu 3012, protograf tabanlı yarı-döngüsel LDPC (değişken düğüm derecesi 3, denetim düğümü 6), '
  'katmanlı BP çözücü, 4-QAM.')
P('**Kanal modeli.** ITU-R M.1225 Veh-A (6 yol, yollar 1/B’den yakın olduğu için ayrıştırılamaz), bağımsız Rayleigh '
  'kazançlar, ν_i = ν_max cos θ_i. B = 0,96 MHz, T = 1,6 ms, ν_p = 30 kHz, M = 32, N = 48. Taşıyıcı frekansı verilmemiştir.')
P('**Ölçütler.** BER – ν_max (SNR = 13 dB), BER – SNR, RPE haritaları.')
P('**Sonuçlar.** Kodlamasız iletimde BER, ν_max ≈ 10,5 kHz’in üzerinde bozulur; önerilen yerleştirmeli LDPC ile bozulma '
  'ancak ≈14 kHz’de başlar, yani kristal sınırın (2ν_max < ν_p = 30 kHz → 15 kHz) hemen altına kadar güvenilir haberleşme '
  'sağlanır. 10⁻³ BER hedefi kodlamalı durumda ≈14,5 kHz’e kadar tutturulur. Aynı koşulda MC-OTFS yalnızca ≈4,5 kHz’e kadar '
  'güvenilirken Zak-OTFS ≈14,5 kHz’e kadar güvenilirdir (≈3 kat). LDPC ile sinc ve RRC darbeler arasındaki fark neredeyse '
  'kaybolur; dolayısıyla bant genişliği artırmaya daha az ihtiyaç kalır.')
P('**Güçlü yönler.** Teoriyi (Makale A) pratik bir kodlama tasarımına bağlar; basit, gerçeklenebilir “şerit” kuralı '
  'kâhin yerleştirmeye çok yakın sonuç verir.')
P('**Sınırlamalar.** Tek kanal modeli (Veh-A), tek kod ve tek blok uzunluğu; BER – Doppler grafiği tek bir SNR’da. '
  'Spektral verim, PAPR ve pilot/koruma ek yükü hesaplanmamış. Konferans bildirisi olduğu için ayrıntı sınırlı.')

H('6.3 Makale C — 6G yeni dalga biçimi gerektirir mi? (IEEE BITS, 2026)', 2)
P('I. A. Khan, S. K. Mohammed, R. Hadani, A. Chockalingam, R. Calderbank, A. Monk, S. Kons, S. Rakib, Y. Hebron, “Does 6G '
  'Need a New Waveform: Comparing Zak-OTFS With CP-OFDM,” IEEE BITS the Information Theory Magazine, c. 6, s. 1, ss. 7–25, '
  'Mar. 2026. DOI: 10.1109/MBITS.2026.3718844', italic=True, size=10)
P('**Amaç.** 3GPP 5G NR’nin CP-OFDM’si ile Zak-OTFS’yi **spektral verim** açısından, 6G’nin bütün hareketlilik ve hücre '
  'boyutu bölgelerinde, gerçekçi pilot ve ek yükler dâhil karşılaştırmak. Yazarlara göre seçim “ICI’yi önlemek (OFDM)” ile '
  '“ICI’yi kucaklamak (Zak-OTFS)” arasındaki mimari bir seçimdir.')
P('**Yöntem.** CP-OFDM: 14 sembollük slot, 4 PRB (48 alt taşıyıcı), SCS ∈ {15, 30, 60} kHz (her senaryo için en iyisi), '
  'Type-A DMRS, alt taşıyıcı başına MMSE. Zak-OTFS: tek pilotla I/O edinimi, Gauss-sinc darbe, doğrusal karmaşıklıklı LSMR '
  'birleşik eşitleyici. Spektral verim η = (1−BLER)·N_I / (B(T+τ_s)), BLER ≤ 0,1 olan en yüksek MCS ile.')
P('**Kanal modeli.** Veh-A (6 yol), Jakes tipi Doppler; T = 1 ms, B = 672 kHz, SNR = 12 dB. Gecikme yayılımı '
  'τ_s ∈ {0; 1,15; 2,3; 4,13; 4,7} µs ve ν_max ∈ {0, 100, 400, 800, 1200, 1600, 2000} Hz → 35 senaryo.')
P('**Sonuçlar.** Ek yük: 1,15 µs gecikmede Doppler yayılımı 1→4 kHz olurken CP-OFDM’nin pilot+CP ek yükü %7,68’den %26,4’e '
  'çıkar; Zak-OTFS’te ≈%2,5’tir. Spektral verim (Şekil 8): küçük hücrede Zak-OTFS 0,92–1,04, CP-OFDM 0,82–0,85 bit/s/Hz; '
  'büyük hücre ve 1600 Hz’de Zak-OTFS 0,95, CP-OFDM yalnızca 0,38 bit/s/Hz (≈2,5 kat). Düşük hız + küçük hücrede iki dalga '
  'biçimi birbirine yakındır; gecikme veya Doppler yayılımı arttıkça fark büyür. Yazarlar ν_p = 12 kHz’lik “evrensel” bir '
  'Zak-OTFS yapılandırması önerir (her senaryoda iyi, ama hiçbirinde en iyi değil).')
FIG('07_makale_se.png', 'Şekil 8. Makale C’nin Tablo II ve III verilerinden çizdiğim spektral verim karşılaştırması.')
P('**Güçlü yönler.** “OTFS vs OFDM” tartışmasının en adil hâllerinden biri: OFDM tarafı gerçek 5G NR numerolojisi, DMRS '
  'seçenekleri ve SCS optimizasyonuyla kurulmuş; metrik BER değil, sistem düzeyinde spektral verim.')
P('**Sınırlamalar.** Tek kanal (Veh-A), tek SNR (12 dB), tek zaman-frekans kaynağı; PAPR ve taşıyıcı frekansı yok. '
  'Yazarların bir kısmı OTFS’yi ticarileştiren Cohere Technologies’tendir (çıkar çatışması olasılığı). OFDM için gelişmiş '
  'ICI giderici alıcılar değerlendirilmemiştir.')

H('6.4 Makalelerin karşılaştırılması ve kendi değerlendirmem', 2)
TAB([
    ['', 'Makale A (BITS 2023)', 'Makale B (ICC 2024)', 'Makale C (BITS 2026)'],
    ['Tür', 'Teori / öğretici', 'Bildiri, kodlama', 'Sistem düzeyi kıyas'],
    ['Ana katkı', 'Kristalleşme koşulu, model-free I/O', 'Güvenilirliğe göre LDPC yerleştirme', 'Zak-OTFS vs 5G CP-OFDM, 35 senaryo'],
    ['Kanal', 'İki yollu, Veh-A, 5 yollu', 'Veh-A (ayrıştırılamaz)', 'Veh-A, ölçeklenmiş τ_s'],
    ['B, T', '0,96 MHz, 1,6 ms', '0,96 MHz, 1,6 ms', '672 kHz, 1 ms'],
    ['Doppler aralığı', '815 Hz – 4,4 kHz yayılım', 'ν_max 0,5 – 15 kHz', 'ν_max 0 – 2 kHz'],
    ['Ölçüt', 'RPE, BER (kodlamasız)', 'BER (LDPC 1/2)', 'Spektral verim, ek yük'],
    ['Karşılaştırılan', 'TDM, FDM, MC-OTFS', 'Kodlamasız, MC-OTFS', 'CP-OFDM (5G NR)'],
    ['Ana sonuç', 'Kristal bölgede tek pilot yeter', 'Güvenilir bölge ≈14,5 kHz’e çıkar; MC-OTFS ≈4,5 kHz', 'Yüksek hız + büyük hücrede ≈2,5 kat SE'],
    ['Zayıf yön', 'Kodlama/donanım yok', 'Tek kod, SE/PAPR yok', 'Tek SNR, çıkar çatışması'],
], widths=[2.6, 4.5, 4.5, 4.5])
P('Tablo 2. İncelenen makalelerin teknik karşılaştırması.', italic=True, size=9.5, align='c')
P('**Değerlendirmem.** Üç makale birlikte okunduğunda ortak mesaj şudur: OTFS’nin asıl gücü yalnızca “Doppler’e dayanıklı '
  'olması” değil, kanalın **DD düzleminde öngörülebilir** olmasıdır. Bu sayede kanal bilgisi tek pilotla çerçevenin '
  'tamamı için edinilir; OFDM ise hız arttıkça daha çok pilota ve daha geniş alt taşıyıcı aralığına (yani daha çok CP ek '
  'yüküne) muhtaç kalır. Makale C’nin ek yük ve spektral verim sonuçları, benim benzetimimdeki BER sonuçlarıyla aynı yöndedir.')
P('Bununla birlikte eleştirel olmak gerekir: (1) Üç çalışma da aynı gruptan ve OTFS lehine bir bakış açısına sahiptir. '
  '(2) Kodlamasız karşılaştırmalar OTFS’nin çeşitleme avantajını abartır; güçlü kanal kodlaması ve iteratif alıcı '
  'kullanıldığında OFDM ile fark daralabilir; bu yüzden Huang–Farhang–Chen [8] gibi kodlamalı ve gerçek kanal kestirimli '
  'karşılaştırmalar önemlidir. (3) Hiçbir makale alıcı karmaşıklığını, gecikmeyi ve PAPR’ı başarımla birlikte bir '
  'ödünleşim olarak tartışmamaktadır. (4) Düşük hızlı, küçük hücreli senaryolarda — bugünkü trafiğin büyük kısmı — iki dalga '
  'biçimi benzerdir. Bu nedenle bence OTFS’nin 6G’de OFDM’nin **yerini alması** değil, mevcut OFDM modem üzerine kurulabilen '
  'bir **yüksek hareketlilik/ISAC modu** olarak eklenmesi daha gerçekçidir.')

# ================================================================= 7 ALANLAR
H('7. Kullanım Alanları ve Literatürdeki Açık Araştırma Problemleri')
H('Kullanım alanları', 2)
BUL(['**Yüksek hızlı tren (HST):** 350–500 km/h, büyük Doppler ve sık hücre geçişi.',
     '**Araçlar arası haberleşme (V2X) ve otonom sürüş:** çift yönlü hareket, Doppler yayılımı iki katına çıkar.',
     '**LEO uydu ve uydu-yer bağlantısı:** onlarca kHz Doppler; OTFS uydu tabanlı 6G (NTN) için çalışılıyor.',
     '**İHA, uçak ve hipersonik araçlar.**',
     '**mmWave / THz:** Doppler taşıyıcı frekansıyla orantılıdır; 28 GHz’de 50 km/h bile ≈1,3 kHz Doppler üretir [4].',
     '**Su altı akustik haberleşme:** ses hızı düşük olduğundan çok küçük hızlar bile büyük bağıl Doppler oluşturur.',
     '**Birleşik algılama ve haberleşme (ISAC):** DD ızgarası doğrudan radarın menzil-hız haritasıdır.'])
H('Açık araştırma problemleri', 2)
BUL(['**Kesirli gecikme/Doppler ve ızgara dışı (off-grid) kestirim:** yollar ızgaraya oturmadığında sızıntı oluşur; seyrek Bayes öğrenme, mesaj geçirme ve süper-çözünürlüklü yöntemler çalışılıyor.',
     '**Düşük karmaşıklıklı sezim:** MP, Gauss-Seidel, turbo eşitleme, derin öğrenme; gerçek zamanlı GPU/FPGA gerçeklemeleri.',
     '**Pilot/koruma ek yükü:** gömülü pilotun koruma bölgesi spektral verimi düşürür; üst üste bindirilmiş (superimposed) ve yayılı pilotlar araştırılıyor.',
     '**PAPR ve darbe şekillendirme:** dikdörtgen darbe yan lob üretir; sinc/RRC/Gauss-sinc ödünleşimleri (Makale A ve C).',
     '**Çok kullanıcı, MIMO ve çok erişim (OTFS-NOMA, OTFDMA):** DD alanında kaynak ayırma ve ön kodlama.',
     '**Senkronizasyon ve donanım bozulmaları:** zamanlama/frekans kayması, faz gürültüsü, IQ dengesizliği.',
     '**Gecikme:** çerçeve tabanlı işleme URLLC ile çelişir; daha kısa çerçeveler araştırılıyor.',
     '**Standartlaşma ve geriye uyumluluk:** OTFS’nin 5G NR CP-OFDM çerçevesine gömülmesi (“Zak-OTFS over CP-OFDM”).',
     '**Kardeş dalga biçimleri ile kıyas:** AFDM [10] ve ODDM [11] benzer DD/chirp ilkeleriyle daha düşük karmaşıklık veya daha iyi dikgenlik vaat ediyor.'])

# ================================================================= 8 SONUC
H('8. Genel Değerlendirme ve Sonuç')
P('OTFS, OFDM’nin “kanalı her alt taşıyıcıda düz kabul et” yaklaşımının yüksek hareketlilikte çöktüğü yerde devreye girer. '
  'Bilgiyi gecikme-Doppler düzlemine koyarak (i) hızla değişen kanalı seyrek ve yavaş değişen bir filtreye dönüştürür, '
  '(ii) her sembolü bütün zaman-frekans düzlemine yayarak tam çeşitleme kazanır ve (iii) kanal kestirimini tek bir pilota '
  'indirir. Mevcut OFDM donanımının üzerine ön/son işleme ile kurulabilmesi pratik bir avantajdır.')
P(f'Kendi benzetimim, 500 km/h’te OTFS’nin OFDM’ye göre çok daha dik bir BER eğrisine sahip olduğunu (10⁻³ için OTFS '
  f'{sdb(S["OTFS-LMMSE"])}, OFDM-1tap {sdb(S["OFDM-1tap"])}) ve hız arttıkça OTFS’nin bozulmadığını göstermiştir. İncelenen '
  'makaleler bu bulguları teorik (kristalleşme koşulu), kodlamalı (LDPC ile ≈14,5 kHz’e kadar güvenilirlik) ve sistem '
  'düzeyinde (5G CP-OFDM’ye göre 2,5 kata varan spektral verim) desteklemektedir.')
P('Öte yandan OTFS’nin bedeli alıcı karmaşıklığı, çerçeve gecikmesi ve olgunlaşmamış çok kullanıcılı/MIMO tasarımıdır. '
  'Düşük hareketlilikte OFDM hâlâ en basit ve yeterli çözümdür. Bu nedenle sonuç olarak OTFS’yi, 6G’de yüksek hız, uydu ve '
  'ISAC senaryoları için OFDM’yi **tamamlayan** güçlü bir aday olarak değerlendiriyorum.')

# ================================================================= KAYNAKCA
H('Kaynakça')
KAY = [
 'R. Hadani, S. Rakib, M. Tsatsanis, A. Monk, A. J. Goldsmith, A. F. Molisch, R. Calderbank, “Orthogonal Time Frequency Space Modulation,” IEEE WCNC, 2017, ss. 1–6. DOI: https://doi.org/10.1109/WCNC.2017.7925924',
 'P. Raviteja, K. T. Phan, Y. Hong, E. Viterbo, “Interference Cancellation and Iterative Detection for Orthogonal Time Frequency Space Modulation,” IEEE Trans. Wireless Commun., c. 17, s. 10, ss. 6501–6515, 2018. DOI: https://doi.org/10.1109/TWC.2018.2860011',
 'P. Raviteja, K. T. Phan, Y. Hong, “Embedded Pilot-Aided Channel Estimation for OTFS in Delay–Doppler Channels,” IEEE Trans. Veh. Technol., c. 68, s. 5, ss. 4906–4917, 2019. DOI: https://doi.org/10.1109/TVT.2019.2906357',
 '[Makale A] S. K. Mohammed, R. Hadani, A. Chockalingam, R. Calderbank, “OTFS—Predictability in the Delay-Doppler Domain and Its Value to Communication and Radar Sensing,” IEEE BITS the Information Theory Magazine, c. 3, s. 2, ss. 7–31, 2023. DOI: https://doi.org/10.1109/MBITS.2023.3319595 (arXiv:2302.08705)',
 '[Makale B] B. Dabak, V. Khammammetti, S. K. Mohammed, R. Calderbank, “Zak-OTFS and LDPC Codes,” IEEE ICC 2024, ss. 3785–3790. DOI: https://doi.org/10.1109/ICC51166.2024.10622586 (arXiv:2402.09551)',
 '[Makale C] I. A. Khan, S. K. Mohammed, R. Hadani, A. Chockalingam, R. Calderbank, A. Monk, S. Kons, S. Rakib, Y. Hebron, “Does 6G Need a New Waveform: Comparing Zak-OTFS With CP-OFDM,” IEEE BITS the Information Theory Magazine, c. 6, s. 1, ss. 7–25, 2026. DOI: https://doi.org/10.1109/MBITS.2026.3718844 (arXiv:2601.15602)',
 'W. Yuan, S. Li, Z. Wei, Y. Cui, J. Jiang, H. Zhang, P. Fan, “New Delay Doppler Communication Paradigm in 6G Era: A Survey of Orthogonal Time Frequency Space (OTFS),” China Communications, c. 20, s. 6, ss. 1–25, 2023. DOI: https://doi.org/10.23919/JCC.fa.2022-0578.202306',
 'X. Huang, A. Farhang, R.-R. Chen, “Channel Estimation and Turbo Equalization for Coded OTFS and OFDM: A Comparison,” IEEE Wireless Commun. Lett., c. 12, s. 9, ss. 1613–1617, 2023. DOI: https://doi.org/10.1109/LWC.2023.3284778',
 'Z. Wei, W. Yuan, S. Li, J. Yuan, G. Bharatula, R. Hadani, L. Hanzo, “Orthogonal Time-Frequency Space Modulation: A Promising Next-Generation Waveform,” IEEE Wireless Commun., c. 28, s. 4, ss. 136–144, 2021. DOI: https://doi.org/10.1109/MWC.001.2000408',
 'A. Bemani, N. Ksairi, M. Kountouris, “Affine Frequency Division Multiplexing for Next Generation Wireless Communications,” IEEE Trans. Wireless Commun., c. 22, s. 11, ss. 8214–8229, 2023. DOI: https://doi.org/10.1109/TWC.2023.3260906',
 'H. Lin, J. Yuan, “Orthogonal Delay-Doppler Division Multiplexing Modulation,” IEEE Trans. Wireless Commun., c. 21, s. 12, ss. 11024–11037, 2022. DOI: https://doi.org/10.1109/TWC.2022.3188776',
]
for i, k in enumerate(KAY, 1):
    p = P(f'[{i}] {k}', size=9.5, align='l', after=3)
    p.paragraph_format.left_indent = Cm(0.8); p.paragraph_format.first_line_indent = Cm(-0.8)

H('Ek: Kod ve Veri')
P('Bütün kodlar, sonuç dosyaları ve şekiller KBA klasöründedir (00_OKU_README.md). Benzetim 01_otfs_ofdm_ber.py ile '
  '(sabit tohum 2026), şekiller 02_sekiller.py ile, bu rapor 03_rapor.py ile üretilmiştir; rapordaki benzetim sayılarının '
  'hepsi 04_Sonuclar_Results/*.csv dosyalarından otomatik okunmuştur.', size=10)

# sayfa numarasi
for s in doc.sections:
    fp = s.footer.paragraphs[0]; fp.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r = fp.add_run(); f1 = OxmlElement('w:fldSimple'); f1.set(qn('w:instr'), 'PAGE'); r._r.append(f1)

out = os.path.join(RAP, 'KBA_OTFS_Rapor_Melih_Demir.docx')
doc.save(out)
print('Kaydedildi:', out)
print({k: sdb(v) for k, v in S.items()})

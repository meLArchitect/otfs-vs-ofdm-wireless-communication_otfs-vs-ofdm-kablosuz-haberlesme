# -*- coding: utf-8 -*-
"""
Sunum (pptx) ve seslendirme metni uretir.
  06_Sunum_Presentation/KBA_OTFS_Sunum_Melih_Demir.pptx
  06_Sunum_Presentation/anlatim.json   (her slayt icin okunacak metin)
Sayilar 04_Sonuclar_Results/*.csv dosyalarindan okunur.
"""
import os, csv, json
import numpy as np
from pptx import Presentation
from pptx.util import Inches, Pt, Emu
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.enum.shapes import MSO_SHAPE
from ortak import M, N, DF, FC, nu_max

KOK = os.path.dirname(os.path.abspath(__file__))
SEK = os.path.join(KOK, '..', '05_Sekiller_Figures')
SON = os.path.join(KOK, '..', '04_Sonuclar_Results')
SUN = os.path.join(KOK, '..', '06_Sunum_Presentation')
LOGO = os.path.join(SUN, 'varliklar', 'kku_logo.png')

NAVY, RED, INK, SLATE, PAPER, TINT, TEAL = [RGBColor.from_string(x) for x in
    ['1B2F5E', 'B8232B', '18223A', '6B7A99', 'F6F7F9', 'FBEDEE', '2A7F78']]

def oku(ad):
    with open(os.path.join(SON, ad)) as f: return list(csv.DictReader(f))
snr = oku('ber_snr.csv'); hiz = oku('ber_hiz.csv')
def sec(rows, **kw):
    return next(r for r in rows if all(str(r[k]) == str(v) for k, v in kw.items()))
def snr_for(rows, key, hedef=1e-3):
    s = [float(r['snr_db']) for r in rows]; y = [max(float(r[key]), 1e-9) for r in rows]
    for i in range(1, len(s)):
        if y[i] <= hedef < y[i - 1]:
            a = (np.log10(hedef) - np.log10(y[i - 1])) / (np.log10(y[i]) - np.log10(y[i - 1]))
            return s[i - 1] + a * (s[i] - s[i - 1])
r500 = [r for r in snr if r['hiz_kmh'] == '500']
s_otfs = snr_for(r500, 'OTFS-LMMSE'); s_ofdm = snr_for(r500, 'OFDM-1tap')
def fm(x): return '>24' if x is None else f'{x:.1f}'.replace('.', ',')
a24 = sec(r500, snr_db=24)
def bs(x):
    x = float(x); return '0' if x == 0 else f'{x:.1e}'.replace('.', ',')

prs = Presentation(); prs.slide_width = Inches(13.333); prs.slide_height = Inches(7.5)
BOS = prs.slide_layouts[6]
ANLATIM = []

def yazi(sl, x, y, w, h, metin, size=18, bold=False, color=INK, align=PP_ALIGN.LEFT, anchor=MSO_ANCHOR.TOP):
    tb = sl.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h)); tf = tb.text_frame
    tf.word_wrap = True; tf.vertical_anchor = anchor
    tf.margin_left = tf.margin_right = Inches(0.05)
    satirlar = metin if isinstance(metin, list) else [metin]
    for i, s in enumerate(satirlar):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.alignment = align; p.space_after = Pt(6)
        r = p.add_run(); r.text = s; r.font.size = Pt(size); r.font.bold = bold
        r.font.color.rgb = color; r.font.name = 'Calibri'
    return tb

def madde(sl, x, y, w, h, maddeler, size=19):
    tb = sl.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h)); tf = tb.text_frame; tf.word_wrap = True
    for i, m in enumerate(maddeler):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph(); p.space_after = Pt(9)
        r0 = p.add_run(); r0.text = '▪  '; r0.font.color.rgb = RED; r0.font.size = Pt(size)
        parts = m.split('**')
        for j, t in enumerate(parts):
            if not t: continue
            r = p.add_run(); r.text = t; r.font.size = Pt(size); r.font.name = 'Calibri'
            r.font.bold = (j % 2 == 1); r.font.color.rgb = NAVY if j % 2 == 1 else INK

def kutu(sl, x, y, w, h, metin, fill=TINT, size=16, color=INK, bold=False):
    sh = sl.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(x), Inches(y), Inches(w), Inches(h))
    sh.fill.solid(); sh.fill.fore_color.rgb = fill; sh.line.fill.background(); sh.adjustments[0] = 0.08
    tf = sh.text_frame; tf.word_wrap = True; tf.vertical_anchor = MSO_ANCHOR.MIDDLE
    tf.margin_left = tf.margin_right = Inches(0.18)
    satirlar = metin if isinstance(metin, list) else [metin]
    for i, s in enumerate(satirlar):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph(); p.alignment = PP_ALIGN.LEFT
        r = p.add_run(); r.text = s; r.font.size = Pt(size); r.font.color.rgb = color; r.font.bold = bold; r.font.name = 'Calibri'

def slayt(baslik, anlatim, alt=None):
    sl = prs.slides.add_slide(BOS)
    bg = sl.background.fill; bg.solid(); bg.fore_color.rgb = PAPER
    ser = sl.shapes.add_shape(MSO_SHAPE.RECTANGLE, 0, 0, Inches(0.22), prs.slide_height)
    ser.fill.solid(); ser.fill.fore_color.rgb = NAVY; ser.line.fill.background()
    yazi(sl, 0.6, 0.35, 10.6, 0.9, baslik, size=32, bold=True, color=NAVY, anchor=MSO_ANCHOR.MIDDLE)
    cizgi = sl.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0.65), Inches(1.25), Inches(1.4), Inches(0.06))
    cizgi.fill.solid(); cizgi.fill.fore_color.rgb = RED; cizgi.line.fill.background()
    sl.shapes.add_picture(LOGO, Inches(11.55), Inches(0.12), height=Inches(1.5))
    yazi(sl, 0.6, 7.05, 9, 0.35, alt or 'Melih Demir · Kablosuz Haberleşme · OTFS', size=11, color=SLATE)
    sl.notes_slide.notes_text_frame.text = anlatim
    ANLATIM.append(anlatim)
    return sl

def resim(sl, ad, x, y, w=None, h=None):
    kw = {}
    if w: kw['width'] = Inches(w)
    if h: kw['height'] = Inches(h)
    return sl.shapes.add_picture(os.path.join(SEK, ad), Inches(x), Inches(y), **kw)

# ---------------------------------------------------------------- 1 kapak
sl = prs.slides.add_slide(BOS); bg = sl.background.fill; bg.solid(); bg.fore_color.rgb = NAVY
sl.shapes.add_picture(LOGO, Inches(0.7), Inches(0.5), height=Inches(2.3))
yazi(sl, 0.7, 2.9, 11.5, 1.2, 'OTFS', size=80, bold=True, color=RGBColor(255, 255, 255))
yazi(sl, 0.7, 4.15, 11.5, 0.8, 'Orthogonal Time Frequency Space', size=32, color=RGBColor(0xF3, 0xB4, 0xB8))
yazi(sl, 0.7, 5.0, 11.5, 0.9, 'Yüksek hızda OFDM’nin yerine geçebilir mi? Çalışma ilkesi, OFDM ile karşılaştırma ve güncel makaleler',
     size=20, color=RGBColor(0xDD, 0xE3, 0xF0))
yazi(sl, 0.7, 6.3, 11.5, 0.6, 'Melih Demir · 268804008 · Kırıkkale Üniversitesi · Kablosuz Haberleşme · Aralık 2026', size=16, color=RGBColor(0xDD, 0xE3, 0xF0))
A = ('Merhaba. Ben Melih Demir. Kablosuz Haberleşme dersi araştırma ödevi için, verilen üç konudan OTFS’yi seçtim. '
     'Sunumda önce OTFS neden geliştirildi, nasıl çalışıyor, sonra OFDM ile farkı nedir, ardından iki yüz yirmi altı ve sonrası '
     'IEEE makalelerini inceleyeceğim. Son olarak kendi yazdığım Python benzetiminin sonuçlarını göstereceğim.').replace('iki yüz yirmi altı ve sonrası', 'iki bin yirmi üç ve sonrası')
sl.notes_slide.notes_text_frame.text = A; ANLATIM.append(A)

# ---------------------------------------------------------------- 2 plan
sl = slayt('Sunum planı', 'Sunum altı bölümden oluşuyor: sorun, fikir, matematik, OFDM ile karşılaştırma, makaleler ve kendi benzetimim. Ödevde istenen beş başlığın hepsi bu akışın içinde.')
for i, (t, d) in enumerate([('1', 'Sorun: hızlı kanalda OFDM'), ('2', 'Fikir: gecikme-Doppler düzlemi'), ('3', 'Matematik ve blok diyagramı'),
                            ('4', 'OFDM ile karşılaştırma'), ('5', 'Üç IEEE makalesi (2023–2026)'), ('6', 'Kendi Python benzetimim ve sonuç')]):
    kutu(sl, 0.8 + (i % 2) * 6.0, 1.8 + (i // 2) * 1.6, 5.6, 1.3, [f'{t}   {d}'], fill=TINT if i % 2 == 0 else RGBColor(0xE9, 0xEC, 0xF4), size=22, bold=True, color=NAVY)

# ---------------------------------------------------------------- 3 sorun
nu500 = nu_max(500)
sl = slayt('Sorun: OFDM kanalın sabit kalmasına güveniyor',
           f'OFDM kanalı her alt taşıyıcıda tek bir sayı olarak görür ve bunu tek bölmeyle düzeltir. Bu, kanalın bir sembol boyunca sabit kalmasına dayanır. '
           f'Araç hızlanınca Doppler kayması ortaya çıkar; dört gigahertzde saatte beş yüz kilometre için yaklaşık {nu500:.0f} hertz. '
           f'Bu kayma alt taşıyıcıların dikliğini bozar ve birbirine girişim yapar, buna taşıyıcılar arası girişim denir. '
           f'Kanalın uyum zamanı da yaklaşık {0.423/nu500*1e3:.1f} milisaniyeye düşer, yani kanalı çok sık yeniden ölçmek gerekir.')
madde(sl, 0.7, 1.7, 6.3, 5, ['**OFDM:** her alt taşıyıcı kendi “düz” kanalını görür, eşitleme tek bölme',
                             '**Varsayım:** kanal bir sembol boyunca sabit',
                             '**Hız artınca:** Doppler → alt taşıyıcılar arası girişim (ICI)',
                             f'**4 GHz, 500 km/h:** ν_max ≈ **{nu500:.0f} Hz**, uyum zamanı ≈ **{0.423/nu500*1e3:.1f} ms**',
                             '**Sonuç:** daha çok pilot, daha çok ek yük, daha kötü BER'], size=20)
resim(sl, '08_izgara.png', 7.0, 2.0, w=6.1)
yazi(sl, 7.0, 4.6, 6.1, 1.0, 'OFDM sembolü = tek bir zaman-frekans hücresi', size=15, color=SLATE, align=PP_ALIGN.CENTER)

# ---------------------------------------------------------------- 4 fikir
sl = slayt('Fikir: bilgiyi gecikme-Doppler düzlemine koy',
           'OTFS’nin fikri şu: hızlı değişen şey kanalın kendisi değil, yolların zaman-frekans düzlemindeki görüntüsüdür. '
           'Soldaki şekil aynı kanalın zaman-frekans görünümü; sürekli ve derin sönümlerle dalgalanıyor. Sağdaki ise aynı kanalın gecikme-Doppler görünümü. '
           'Orada sadece birkaç sabit nokta var; beyaz çarpılar gerçek yansıtıcılar. Her yansıtıcının mesafesi ve bağıl hızı milisaniyeler boyunca neredeyse değişmez. '
           'OTFS sembolleri doğrudan bu düzleme yerleştirir.')
resim(sl, '03_tf_vs_dd_kanal.png', 0.6, 1.6, w=12.2)
kutu(sl, 0.8, 6.0, 11.7, 0.85, ['Aynı Veh-A kanalı: TF’de sürekli dalgalanma → DD’de birkaç sabit yol. Kendi benzetimimden.'], size=17, color=NAVY, bold=True)

# ---------------------------------------------------------------- 5 matematik
sl = slayt('Matematik: ISFFT, Heisenberg ve DD giriş-çıkış ilişkisi',
           'Matematiği üç adımda anlatayım. Birincisi kanal: P tane yansıtıcı varsa kanal, gecikme ve Doppler düzleminde P tane Dirac darbesinden oluşur. '
           'İkincisi verici: M çarpı N boyutlu gecikme-Doppler sembol matrisi önce ters simplektik Fourier dönüşümüyle zaman-frekansa taşınır, sonra Heisenberg dönüşümüyle, yani bildiğimiz IFFT ile zaman işaretine çevrilir. '
           'Üçüncüsü sonuç: çerçeve başına tek bir döngüsel önekle, her yol gecikme-Doppler ızgarasını dairesel olarak kaydırır ve bir faz ile çarpar. '
           'Yani kanal, zamanla değişmeyen iki boyutlu bir evrişim gibi davranır.')
yazi(sl, 0.7, 1.6, 12, 0.5, 'Kanal', size=17, bold=True, color=RED)
resim(sl, 'denklemler/d02.png', 0.9, 2.05, h=0.6)
yazi(sl, 0.7, 2.9, 12, 0.5, 'Verici: DD → TF → zaman', size=17, bold=True, color=RED)
resim(sl, 'denklemler/d05.png', 0.9, 3.4, h=0.95)
resim(sl, 'denklemler/d06.png', 0.9, 4.45, h=0.8)
yazi(sl, 0.7, 5.4, 12, 0.5, 'DD alanında giriş-çıkış (tam sayı gecikme ve Doppler)', size=17, bold=True, color=RED)
resim(sl, 'denklemler/d09.png', 0.9, 5.85, h=0.85)

# ---------------------------------------------------------------- 6 blok
sl = slayt('Verici ve alıcı blok diyagramı',
           'Blok diyagramı OTFS’nin en pratik yönünü gösteriyor. Yeşil bloklar mevcut OFDM modemin ta kendisi. OTFS bunun önüne ISFFT, arkasına SFFT ekliyor. '
           'Asıl fark alıcıda: tek katsayılı eşitleyici yerine iki boyutlu gecikme-Doppler eşitleyici gerekiyor. Bu, OTFS’nin asıl maliyeti. '
           'Altta klasik OFDM var; karşılaştırınca fark net görünüyor.')
resim(sl, '01_otfs_blok.png', 0.5, 1.5, w=12.3)
resim(sl, '02_ofdm_blok.png', 2.0, 4.65, w=9.4)

# ---------------------------------------------------------------- 7 pilot
sl = slayt('Kanal kestirimi: tek gömülü pilot',
           'OFDM’de hız arttıkça pilotlar sıklaşır. OTFS’de ise gecikme-Doppler çerçevesinin ortasına tek bir güçlü pilot konur, etrafı boş bırakılır. '
           'Sağ şekilde görüldüğü gibi pilot kanalın cevabı kadar yayılır ve kanal doğrudan oradan okunur. '
           'Makalelerin ortak mesajı da bu: kanalın yayılımı gecikme ve Doppler periyotlarından küçükse, yani kristalleşme koşulu sağlanıyorsa, tek pilot bütün çerçevenin kanalını verir.')
resim(sl, '04_pilot_dd.png', 0.5, 1.6, w=12.3)
kutu(sl, 0.8, 5.95, 11.7, 0.9, ['Kristalleşme koşulu:  τ_p > τ yayılımı   ve   ν_p > ν yayılımı  →  giriş-çıkış ilişkisi öngörülebilir'], size=19, color=NAVY, bold=True)

# ---------------------------------------------------------------- 8 karsilastirma tablosu
sl = slayt('OFDM ile karşılaştırma',
           'Karşılaştırma tablosu. Sembol OFDM’de zaman-frekans, OTFS’de gecikme-Doppler düzleminde. OFDM’de Doppler girişim üretir; OTFS’de bir kaydırmadır ve eşitleyici tarafından giderilir. '
           'OTFS her sembolü bütün düzleme yaydığı için tam çeşitleme verir. Pilot ve döngüsel önek ek yükü daha azdır. Bedeli ise alıcı karmaşıklığı ve çerçeve gecikmesi. '
           'Çok kullanıcı, MIMO ve standartlaşma tarafında OFDM çok daha olgun.')
satirlar = [['Ölçüt', 'OFDM', 'OTFS'],
            ['Düzlem', 'Zaman-frekans', 'Gecikme-Doppler'],
            ['Doppler', 'ICI üretir, dikgenlik bozulur', 'DD’de kaydırma, eşitlenir'],
            ['Çeşitleme', 'Sembol başına 1', 'Tam (TF’ye yayılır)'],
            ['Kanal kestirimi', 'Sık dağınık pilot', 'Tek gömülü pilot'],
            ['CP ek yükü', 'Her sembolde', 'Çerçevede bir kez'],
            ['Eşitleyici', 'Çok basit (bölme)', 'Karmaşık (2B, MP/LMMSE)'],
            ['Gecikme', 'Düşük', 'Çerçeve kadar'],
            ['Olgunluk', 'Standart (4G/5G)', 'Araştırma, 6G adayı']]
tb = sl.shapes.add_table(len(satirlar), 3, Inches(0.8), Inches(1.6), Inches(11.7), Inches(5.2)).table
tb.columns[0].width = Inches(2.7); tb.columns[1].width = Inches(4.5); tb.columns[2].width = Inches(4.5)
for i, row in enumerate(satirlar):
    for j, v in enumerate(row):
        c = tb.cell(i, j); c.text = v; p = c.text_frame.paragraphs[0]; p.runs[0].font.size = Pt(18); p.runs[0].font.name = 'Calibri'
        c.fill.solid()
        if i == 0: c.fill.fore_color.rgb = NAVY; p.runs[0].font.color.rgb = RGBColor(255, 255, 255); p.runs[0].font.bold = True
        else:
            c.fill.fore_color.rgb = RGBColor(0xFF, 0xFF, 0xFF) if i % 2 else RGBColor(0xEE, 0xF1, 0xF7)
            p.runs[0].font.color.rgb = INK; p.runs[0].font.bold = (j == 0)

# ---------------------------------------------------------------- 9 makale A
sl = slayt('Makale A: OTFS—Predictability in the Delay-Doppler Domain',
           'Birinci makale, Mohammed, Hadani, Chockalingam ve Calderbank’ın IEEE BITS dergisinde iki bin yirmi üçte yayımlanan çalışması. '
           'Amaç, Zak-OTFS giriş-çıkış ilişkisinin ne zaman öngörülebilir ve sönümlemesiz olduğunu göstermek. Katkı, kristalleşme koşulu: kanalın gecikme ve Doppler yayılımı periyotlardan küçükse, '
           'kanalı tek bir pilottan okuyabiliyoruz ve fiziksel yolları kestirmek gerekmiyor. Kanal olarak iki yollu örnek, altı yollu Veh-A ve beş yollu bir kanal kullanılmış. '
           'Ölçüt bağıl öngörü hatası ve kodlamasız BER. Sonuç olarak Veh-A kanalında Zak-OTFS, TDM ve FDM’den iyi; öngörü hatası yaklaşık eksi yirmi desibel. '
           'Sınırlama: öğretici nitelikte, kodlama ve donanım bozulmaları yok.',
           alt='DOI: 10.1109/MBITS.2023.3319595')
madde(sl, 0.7, 1.6, 12, 5, ['**Dergi:** IEEE BITS the Information Theory Magazine, c. 3, s. 2, 2023',
                            '**Amaç:** Zak-OTFS I/O ilişkisi ne zaman öngörülebilir ve sönümlemesiz?',
                            '**Yöntem:** bükülmüş evrişim, kristal ayrışımı, tek pilottan katsayı okuma, sinc/RRC darbe',
                            '**Kanal:** iki yollu, 6 yollu Veh-A (ν_max = 815 Hz), 5 yollu; B = 0,96 MHz, T = 1,6 ms',
                            '**Ölçüt:** bağıl öngörü hatası (RPE), kodlamasız BER, 4-QAM, LMMSE',
                            '**Sonuç:** kristal bölgede RPE ≈ −20 dB (sinc), ≈ −50 dB (RRC); Veh-A’da TDM/FDM’den iyi',
                            '**Sınırlama:** öğretici; kodlama, çok kullanıcı, donanım bozulması yok'], size=19)

# ---------------------------------------------------------------- 10 makale B
sl = slayt('Makale B: Zak-OTFS and LDPC Codes',
           'İkinci makale, Dabak, Khammammetti, Mohammed ve Calderbank’ın IEEE ICC iki bin yirmi dört bildirisi. Gözlem şu: gecikme-Doppler hücrelerinin güvenilirliği eşit değil, pilota yakın hücreler daha doğru. '
           'Yazarlar bilgi bitlerini güvenilir hücrelere, eşlik bitlerini diğerlerine koyan bir LDPC yerleştirmesi öneriyor. Kod, oran bir bölü iki, blok uzunluğu üç bin on iki. '
           'Kodlamasız iletimde BER, yaklaşık on buçuk kilohertz Doppler’den sonra bozuluyor; kodlamayla bu sınır yaklaşık on dört kilohertze çıkıyor. '
           'Aynı koşulda çok taşıyıcılı OTFS yalnızca yaklaşık dört buçuk kilohertze kadar güvenilir. Sınırlama: tek kanal modeli ve tek kod.',
           alt='DOI: 10.1109/ICC51166.2024.10622586')
madde(sl, 0.7, 1.6, 12, 5, ['**Konferans:** IEEE ICC 2024, ss. 3785–3790',
                            '**Amaç:** DD hücrelerinin güvenilirlik farkını LDPC ile kullanıp güvenilir Doppler aralığını genişletmek',
                            '**Yöntem:** pilot ortada, RPE’ye göre bilgi bitleri “şerit” içinde, eşlik bitleri dışarıda',
                            '**Kod:** oran 1/2, n = 3012, protograf tabanlı QC-LDPC, katmanlı BP, 4-QAM',
                            '**Kanal:** Veh-A (ayrıştırılamaz), B = 0,96 MHz, T = 1,6 ms, ν_p = 30 kHz',
                            '**Sonuç:** güvenilir bölge ≈ 10,5 kHz → ≈ 14,5 kHz; MC-OTFS yalnız ≈ 4,5 kHz',
                            '**Sınırlama:** tek kanal, tek kod, SE/PAPR ve pilot ek yükü yok'], size=19)

# ---------------------------------------------------------------- 11 makale C
sl = slayt('Makale C: Does 6G Need a New Waveform?',
           'Üçüncü makale, Khan ve arkadaşlarının iki bin yirmi altı IEEE BITS çalışması ve OFDM ile en adil kıyas bu. 5G NR’nin CP-OFDM’si, gerçek numeroloji ve DMRS seçenekleriyle, Zak-OTFS ile spektral verim açısından karşılaştırılmış. '
           'Otuz beş farklı hız ve gecikme yayılımı senaryosu var. Küçük hücre ve düşük hızda ikisi birbirine yakın. Ama büyük hücre ve yüksek Doppler’de Zak-OTFS yaklaşık sıfır virgül doksan beş, CP-OFDM yalnızca sıfır virgül otuz sekiz bit bölü saniye bölü hertz; yaklaşık iki buçuk kat. '
           'Ek yük de OFDM’de yüzde yedi buçuktan yirmi altıya çıkarken Zak-OTFS’te yaklaşık yüzde iki buçuk. Sınırlama: tek kanal, tek SNR ve yazarların bir kısmı OTFS’yi ticarileştiren bir şirketten.',
           alt='DOI: 10.1109/MBITS.2026.3718844')
resim(sl, '07_makale_se.png', 0.5, 1.55, w=8.0)
madde(sl, 8.6, 1.6, 4.5, 5.2, ['**BITS 2026**, c. 6, s. 1', '**Kıyas:** Zak-OTFS vs 5G CP-OFDM, 35 senaryo, Veh-A, SNR 12 dB',
                               '**Küçük hücre:** benzer', '**Büyük hücre, 1,6 kHz:** 0,95 vs 0,38 bit/s/Hz (≈2,5×)',
                               '**Ek yük:** %7,7→%26,4 vs ≈%2,5', '**Sınırlama:** tek SNR, çıkar çatışması'], size=16)

# ---------------------------------------------------------------- 12 benzetim kurulum
sl = slayt('Kendi benzetimim: kurulum',
           f'Şimdi kendi benzetimim. Burada değerleri ben seçtim: altmış dört alt taşıyıcı, on altı sembol, on beş kilohertz alt taşıyıcı aralığı, dört gigahertz taşıyıcı, dörtlü QAM, kodlamasız. '
           f'Kanal ITU Veh-A, altı yol, her yolun Doppler’i Jakes modeline göre rastgele. Kanal alıcıda tam biliniyor. Üç alıcı karşılaştırdım: klasik tek katsayılı OFDM, ICI’yi de hesaba katan LMMSE’li OFDM ve gecikme-Doppler alanında LMMSE’li OTFS. '
           f'Yazdığım kanal modelini, örnek örnek hesaplanan kanalla karşılaştırarak doğruladım; fark on üzeri eksi on beş mertebesinde.')
madde(sl, 0.7, 1.6, 12, 5, [f'**Sistem:** M = {M}, N = {N}, Δf = 15 kHz, f_c = 4 GHz, 4-QAM, kodlamasız (parametreleri ben seçtim)',
                            '**Kanal:** ITU Veh-A (6 yol, 0–2,51 µs), Jakes Doppler, kesirli Doppler dahil; mükemmel CSI',
                            '**OFDM-1tap:** bugünkü 4G/5G alıcısı (alt taşıyıcı başına tek katsayı)',
                            '**OFDM-LMMSE:** ICI’yi bilen en iyi doğrusal OFDM alıcısı',
                            '**OTFS-LMMSE:** DD alanında tam çerçeve LMMSE',
                            '**Doğrulama:** matris modeli ↔ örnek örnek kanal farkı ≈ 10⁻¹⁵'], size=20)

# ---------------------------------------------------------------- 13 sonuc ber
sl = slayt('Sonuç: BER – SNR',
           f'İşte sonuç. Soldaki grafik saatte beş yüz kilometre. OTFS eğrisi çok daha dik düşüyor. On üzeri eksi üç bit hata oranı için OTFS yaklaşık {fm(s_otfs)} desibel SNR istiyor; klasik OFDM ise yirmi dört desibele kadar bu hedefe ulaşamıyor. '
           f'Yirmi dört desibelde OFDM’nin hata oranı {bs(a24["OFDM-1tap"])}, OTFS’nin {bs(a24["OTFS-LMMSE"])}. '
           'Dikkat çekici nokta: OFDM’ye ICI’yi bilen en iyi alıcıyı versem bile OTFS’nin gerisinde kalıyor. Yani üstünlük sadece girişime dayanıklılıktan değil, sembolün bütün düzleme yayılmasıyla gelen çeşitlemeden geliyor.')
resim(sl, '05_ber_snr.png', 0.5, 1.55, w=12.3)
kutu(sl, 0.8, 6.1, 11.7, 0.8, [f'10⁻³ BER için: OTFS ≈ {fm(s_otfs)} dB  ·  OFDM tek katsayılı {fm(s_ofdm)} dB   (500 km/h, kodlamasız)'], size=19, color=NAVY, bold=True)

# ---------------------------------------------------------------- 14 hiz
h0 = sec(hiz, hiz_kmh=0); h5 = sec(hiz, hiz_kmh=500); h12 = sec(hiz, hiz_kmh=1200)
sl = slayt('Sonuç: hız arttıkça ne olur?',
           f'İkinci deney: SNR yirmi desibelde sabit, hızı sıfırdan bin iki yüz kilometreye çıkardım. OFDM’nin hata oranı {bs(h0["OFDM-1tap"])} değerinden {bs(h5["OFDM-1tap"])} ve {bs(h12["OFDM-1tap"])} değerine bozuluyor. '
           f'OTFS’de ise {bs(h0["OTFS-LMMSE"])}, {bs(h5["OTFS-LMMSE"])}, {bs(h12["OTFS-LMMSE"])}. Hız arttıkça yollar Doppler ekseninde ayrışıyor ve OTFS bunu ek çeşitleme olarak kullanıyor; OFDM için Doppler yalnızca girişim.')
resim(sl, '06_ber_hiz.png', 1.7, 1.55, w=9.9)
yazi(sl, 0.8, 6.6, 11.7, 0.4, 'Kısıtlar: mükemmel CSI, kodlamasız, LMMSE karmaşıklığı hesaba katılmadı. Kodlama OFDM’ye de çeşitleme kazandırır, fark daralabilir.', size=13, color=SLATE)

# ---------------------------------------------------------------- 15 acik problemler
sl = slayt('Kullanım alanları ve açık problemler',
           'Kullanım alanları yüksek hızlı tren, araçlar arası haberleşme, düşük yörüngeli uydular, İHA’lar, milimetre dalga ve terahertz bantları ve haberleşme ile algılamanın birleşimi. '
           'Açık problemler ise kesirli gecikme ve Doppler kestirimi, düşük karmaşıklıklı sezim, pilot ek yükü, tepe-ortalama güç oranı, çok kullanıcı ve MIMO tasarımı, senkronizasyon, gecikme ve standartlaşma. '
           'Kardeş teknikler AFDM ve ODDM de benzer sorunlara farklı yollardan yaklaşıyor.')
kutu(sl, 0.8, 1.7, 5.8, 5.0, ['Kullanım alanları', '▪ Yüksek hızlı tren, V2X', '▪ LEO uydu, İHA, uçak', '▪ mmWave / THz', '▪ Su altı akustik', '▪ ISAC: haberleşme + radar'], fill=TINT, size=20, color=INK)
kutu(sl, 6.9, 1.7, 5.8, 5.0, ['Açık problemler', '▪ Kesirli gecikme/Doppler', '▪ Düşük karmaşıklıklı sezim', '▪ Pilot ek yükü, PAPR', '▪ Çok kullanıcı, MIMO', '▪ Senkronizasyon, gecikme', '▪ Standartlaşma (AFDM, ODDM ile kıyas)'], fill=RGBColor(0xE9, 0xEC, 0xF4), size=20, color=INK)

# ---------------------------------------------------------------- 16 sonuc
sl = slayt('Genel değerlendirme',
           'Sonuç olarak OTFS, OFDM’nin yüksek hareketlilikte çöktüğü yerde devreye giriyor: hızlı değişen kanalı seyrek ve yavaş bir filtreye çeviriyor, her sembole tam çeşitleme kazandırıyor ve kanal kestirimini tek pilota indiriyor. '
           'Kendi benzetimim ve incelediğim üç makale aynı yönü gösteriyor. Ama bedeli alıcı karmaşıklığı, çerçeve gecikmesi ve olgunlaşmamış çok kullanıcılı tasarım. '
           'Düşük hızda OFDM hâlâ yeterli ve en basit çözüm. Bu yüzden bence OTFS, OFDM’nin yerine geçmekten çok, yüksek hız ve algılama senaryoları için onu tamamlayan bir mod olacak. Dinlediğiniz için teşekkür ederim.')
madde(sl, 0.7, 1.7, 12, 5.2, ['**Güçlü:** Doppler’e dayanıklı, tam çeşitleme, tek pilot, ISAC uyumlu, OFDM donanımı üzerine kurulabilir',
                              '**Zayıf:** alıcı karmaşıklığı, çerçeve gecikmesi, çok kullanıcı/MIMO olgun değil, standart yok',
                              f'**Kendi bulgum:** 500 km/h’te 10⁻³ BER için OTFS ≈ {fm(s_otfs)} dB, OFDM {fm(s_ofdm)} dB',
                              '**Görüşüm:** OTFS, 6G’de OFDM’nin yerini almaktan çok, yüksek hız/ISAC için onu **tamamlayan** bir mod'], size=21)

# ---------------------------------------------------------------- 17 kaynak
sl = slayt('Kaynakça (DOI)', 'Kaynakça slaytında makalelerin DOI bağlantıları yer alıyor. Teşekkürler.', alt='Tüm DOI’ler Crossref üzerinden doğrulandı')
yazi(sl, 0.7, 6.35, 12, 0.6, 'Müzik: “Neon Waves” — Icosphere, #Uppbeat · uppbeat.io/c/icosphere · Lisans kodu: X2HCWU7NWSZKWP2W', size=13, color=SLATE)
madde(sl, 0.7, 1.6, 12.2, 5.3, [
    '**[A]** Mohammed vd., IEEE BITS 3(2), 2023 — doi.org/10.1109/MBITS.2023.3319595',
    '**[B]** Dabak vd., IEEE ICC 2024 — doi.org/10.1109/ICC51166.2024.10622586',
    '**[C]** Khan vd., IEEE BITS 6(1), 2026 — doi.org/10.1109/MBITS.2026.3718844',
    'Yuan vd., China Commun. 20(6), 2023 — doi.org/10.23919/JCC.fa.2022-0578.202306',
    'Huang, Farhang, Chen, IEEE WCL 12(9), 2023 — doi.org/10.1109/LWC.2023.3284778',
    'Hadani vd., IEEE WCNC 2017 — doi.org/10.1109/WCNC.2017.7925924',
    'Raviteja vd., IEEE TWC 17(10), 2018 — doi.org/10.1109/TWC.2018.2860011'], size=17)

os.makedirs(SUN, exist_ok=True)
prs.save(os.path.join(SUN, 'KBA_OTFS_Sunum_Melih_Demir.pptx'))
json.dump(ANLATIM, open(os.path.join(SUN, 'anlatim.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print('Slayt:', len(prs.slides), '| anlatim:', len(ANLATIM), '| kelime:', sum(len(a.split()) for a in ANLATIM))

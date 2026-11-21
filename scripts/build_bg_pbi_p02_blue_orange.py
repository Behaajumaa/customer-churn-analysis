"""Power BI page backgrounds for Project 02 (design v3), English (LTR) and Arabic (mirrored RTL).
Only static elements are drawn; every number, title and chart comes from Power BI.
Usage: python build_bg_pbi_p02_v2.py <out_dir>  ->  p02v3_powerbi_background_en.svg / _ar.svg"""
import sys
OUT = sys.argv[1]
# V2 Ocean Blue palette
DEEP, VIO, ICE, PALE, WHITE = '#0D47A1', '#2196F3', '#90CAF9', '#E3F2FD', '#FFFFFF'
INK, MUTED, LINE = '#0B1F3A', '#5F6B7A', '#D6E6F5'
PLUM = '#1565C0'
W = 1280

def esc(s): return str(s).replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;')
def mix(a, b, f):
    a = [int(a[i:i + 2], 16) for i in (1, 3, 5)]; b = [int(b[i:i + 2], 16) for i in (1, 3, 5)]
    return '#%02X%02X%02X' % tuple(round(a[j] + (b[j] - a[j]) * f) for j in range(3))
def ramp(f): f = max(0, min(1, f)); return mix(ICE, VIO, f * 2) if f < .5 else mix(VIO, DEEP, (f - .5) * 2)

TR = {  # English -> Arabic for every static label
    'Customer Churn Analysis': 'تحليل فقدان العملاء', 'California telecom · Q2 2022': 'شركة اتصالات في كاليفورنيا · الربع الثاني 2022',
    'Overview': 'نظرة عامة', 'City ·': 'المدينة ·', 'Contract': 'العقد', 'CHURN SNAPSHOT': 'ملخص فقدان العملاء', 'churn rate': 'معدل الفقدان',
    'Monthly revenue lost': 'الإيراد الشهري المفقود', 'Lifetime revenue lost': 'إجمالي الإيراد المفقود',
    'Tenure at churn': 'مدة الاشتراك عند المغادرة', 'New customers': 'عملاء جدد', 'CALL FIRST': 'اتصل بهم أولاً',
    'WHERE': 'أين', 'WHEN': 'متى', 'WHY': 'لماذا', 'WHO': 'مَن', 'COST': 'التكلفة', 'FIX': 'الحل',
    'BY REGION · ALL CUSTOMERS': 'حسب المنطقة · جميع العملاء', 'BY CITY · CITIES WITH 30+ CUSTOMERS': 'حسب المدينة · مدن بها 30 عميلاً فأكثر',
    'months as a customer →': '← عدد أشهر الاشتراك',
}

def build(lang):
    ar = lang == 'ar'
    o = []
    X = (lambda x, w=0: W - x - w) if ar else (lambda x, w=0: x)   # mirror a box/point for RTL
    def t(x, y, s, size, color=INK, wt=400, anchor='start', ls=None, op=None, keep=False):
        """Text placed in LTR coordinates; in Arabic it is translated, mirrored and right-aligned."""
        if ar and not keep:
            s = TR.get(s, s); x = W - x; anchor = {'start': 'end', 'end': 'start'}.get(anchor, anchor)
            fam, ls, size = 'Cairo', None, size + 1
            extra = ' direction="rtl"'
            # with direction=rtl, text-anchor start = right edge
            anchor = {'end': 'start', 'start': 'end'}.get(anchor, anchor)
        else:
            fam, extra = 'Plus Jakarta Sans', ''
            if keep and ar: x = W - x
        e = extra + (f' letter-spacing="{ls}"' if ls else '') + (f' fill-opacity="{op}"' if op is not None else '')
        a = '' if anchor == 'start' else f' text-anchor="{anchor}"'
        return f'<text x="{x:g}" y="{y:g}" font-family="{fam}" font-size="{size}" font-weight="{wt}" fill="{color}"{a}{e}>{esc(s)}</text>'
    def rect(x, y, w, h, fill, rx=0, extra=''):
        r = f' rx="{rx}"' if rx else ''
        return f'<rect x="{X(x, w):g}" y="{y:g}" width="{w:g}" height="{h:g}"{r} fill="{fill}"{(" " + extra) if extra else ""}/>'

    o.append('<svg xmlns="http://www.w3.org/2000/svg" width="1280" height="720" viewBox="0 0 1280 720"><defs>'
             f'<filter id="sh" x="-10%" y="-10%" width="120%" height="130%"><feDropShadow dx="0" dy="4" stdDeviation="8" flood-color="{DEEP}" flood-opacity="0.08"/></filter>'
             f'<linearGradient id="hero" x1="{1 if ar else 0}" y1="0" x2="{0.6 if ar else 0.4}" y2="1"><stop offset="0" stop-color="{PLUM}"/><stop offset="1" stop-color="#0A2F6B"/></linearGradient>'
             f'<clipPath id="hc"><rect x="{X(24, 312)}" y="80" width="312" height="616" rx="28"/></clipPath></defs>')
    o.append(rect(0, 0, W, 720, PALE))
    o.append(f'<g fill="{ICE}" fill-opacity="0.7">' + ''.join(f'<circle cx="{x}" cy="{y}" r="1.2"/>' for x in range(36, W, 48) for y in range(100, 720, 48)) + '</g>')
    # ---- top bar
    o.append(rect(0, 0, W, 64, WHITE) + rect(0, 63, W, 1, LINE))
    o.append(rect(24, 16, 32, 32, DEEP, 10) + f'<g transform="translate({X(32, 16)},24)" fill="none" stroke="{ICE}" stroke-width="1.8" stroke-linecap="round">'
             '<path d="M8 2.5a6 6 0 1 0 6 6"/><path d="M14 2.5v3.5h-3.5"/></g>')
    o.append(t(68, 30, 'Customer Churn Analysis', 16, INK, 800) + t(68, 46, 'California telecom · Q2 2022', 10.5, MUTED, 500))
    o.append(t(330, 37, 'Overview', 12, INK, 700) + rect(330, 61, 62, 3, VIO, 1.5))
    o.append(t(650, 37, 'Contract', 10.5, MUTED, 600))
    o.append(rect(1124, 20, 132, 26, WHITE, 13, f'stroke="{LINE}"') + t(1138, 37, 'City ·', 11, INK, 600))
    # ---- story panel
    o.append(rect(24, 80, 312, 616, 'url(#hero)', 28))
    o.append('<g clip-path="url(#hc)">' + ''.join(
        f'<circle cx="{X(336)}" cy="80" r="{r}" fill="none" stroke="{ICE}" stroke-opacity="{op}" stroke-width="2"/>'
        for r, op in [(90, .10), (130, .07), (170, .05)]) + '</g>')
    o.append(t(52, 120, 'CHURN SNAPSHOT', 9.5, ICE, 700, ls='1.6'))
    o.append(t(180, 260, 'churn rate', 11, ICE, 500, 'middle'))
    for i, lab in enumerate(['Monthly revenue lost', 'Lifetime revenue lost', 'Tenure at churn', 'New customers']):
        y = 366 + i * 58
        o.append(rect(52, y, 256, 1, WHITE, 0, 'fill-opacity="0.12"') + t(52, y + 22, lab, 10.5, ICE, 500))
    o.append(rect(40, 614, 280, 66, WHITE, 18, 'fill-opacity="0.1"') + t(56, 634, 'CALL FIRST', 9, '#FFAB91', 800, ls='1.4'))
    # ---- cards
    cards = [((352, 80, 272, 616), '01', 'WHERE'), ((640, 80, 616, 196), '02', 'WHEN'), ((640, 292, 300, 196), '03', 'WHY'),
             ((956, 292, 300, 196), '04', 'WHO'), ((640, 504, 300, 192), '05', 'COST'), ((956, 504, 300, 192), '06', 'FIX')]
    for (x, y, w, h), num, eb in cards:
        o.append(rect(x, y, w, h, WHITE, 24, 'filter="url(#sh)"'))
        o.append(f'<circle cx="{X(x + 34)}" cy="{y + 34}" r="13" fill="{PALE}"/>')
        o.append(t(x + 34, y + 38, num, 10.5, VIO, 800, 'middle', keep=True))
        o.append(t(x + 56, y + 30, eb, 9, MUTED, 700, ls='1.2'))
    # 01 extras: colour key, cities label, callout box
    o.append(t(372, 150, 'BY REGION · ALL CUSTOMERS', 8.5, MUTED, 700, ls='1.2'))
    o.append(rect(372, 446, 232, 1, LINE))
    o.append(t(372, 462, 'BY CITY · CITIES WITH 30+ CUSTOMERS', 8.5, MUTED, 700, ls='1.2'))
    o.append(rect(368, 630, 240, 50, PALE, 14))
    # 02 extra
    o.append(t(1232, 110, 'months as a customer →', 9.5, MUTED, 500, 'end'))
    o.append('</svg>')
    return ''.join(o)

open(f'{OUT}/p02v3_blue_orange_powerbi_background.svg', 'w', encoding='utf-8').write(build('en'))
print('ok')

# -*- coding: utf-8 -*-
"""
SEMUA GRAFIK UNTUK CEK HASIL REGRESI - Sewa Jas Tanjungpinang
Pakai: python grafik_regresi_lengkap.py 2   (Formal/Informal)  atau  python grafik_regresi_lengkap.py 4  (4 kelompok)
Input : DATA_SIAP_MINING.xlsx / DATA_SIAP_MINING_4kelompok.xlsx
Output: grafik_<k>k_1_garis.png ... grafik_<k>k_6_slope_ci.png, dan sheet 'Grafik' di HASIL_REGRESI(.xlsx)
"""
import sys
from pathlib import Path

import numpy as np, pandas as pd
from scipy import stats
import matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt
from openpyxl import load_workbook
from openpyxl.drawing.image import Image as XLImage

BASE = Path(__file__).resolve().parent
DATA_DIR = BASE.parent / 'SiapMining_2401020164'
HASIL = BASE.parent / 'Algoritma regresi' / 'HASIL_REGRESI.xlsx'

K = sys.argv[1] if len(sys.argv) > 1 else '4'
if K == '2':
    DATA, EV, P = DATA_DIR / 'DATA_SIAP_MINING.xlsx', ['Formal', 'Informal'], 'grafik2k'
else:
    DATA = DATA_DIR / 'DATA_SIAP_MINING_4kelompok.xlsx'
    EV, P = ['Pendidikan', 'Profesional dan Organisasi', 'Keluarga dan Perayaan', 'Kreatif'], 'grafik4k'

t = pd.read_excel(DATA, sheet_name='Transaksi')
bln = t.pivot_table(index='Bulan', columns='Event', values='ID', aggfunc='count', fill_value=0).reindex(range(4, 10), fill_value=0)[EV]
LBL = ['Apr', 'Mei', 'Jun', 'Jul', 'Agu', 'Sep', 'Okt']
x = np.arange(1, 7); xs = np.arange(1, 8); n = 6; tc = stats.t.ppf(0.975, n - 2)

fit = {}
for e in EV:
    y = bln[e].values.astype(float); r = stats.linregress(x, y)
    yh = r.intercept + r.slope * x; res = y - yh; s = np.sqrt((res ** 2).sum() / (n - 2))
    pred = r.intercept + r.slope * 7
    sp = s * np.sqrt(1 + 1 / n + (7 - x.mean()) ** 2 / ((x - x.mean()) ** 2).sum())
    fit[e] = dict(y=y, r=r, yh=yh, res=res, pred=pred, lo=pred - tc * sp, hi=pred + tc * sp,
                  cl=r.slope - tc * r.stderr, ch=r.slope + tc * r.stderr)
def ncol(): return 1 if len(EV) <= 2 else 2
def grid(h=4):
    rows = int(np.ceil(len(EV) / 2)); f, a = plt.subplots(rows, 2, figsize=(11, h * rows), squeeze=False); return f, a.ravel()
files = []
def simpan(f, nama):
    f.tight_layout(); fn = BASE / ('%s_%s.png' % (P, nama)); f.savefig(fn, dpi=140); plt.close(f); files.append(fn)

# 1. Grafik garis jumlah transaksi per Event per bulan
f, ax = plt.subplots(figsize=(9, 4.5))
for e in EV: ax.plot(x, fit[e]['y'], 'o-', label=e)
ax.set_xticks(x); ax.set_xticklabels(LBL[:6]); ax.set_ylabel('Jumlah transaksi'); ax.set_title('Jumlah transaksi per Event per bulan'); ax.legend()
simpan(f, '1_garis')

# 2. Proporsi tiap Event per bulan
prop = bln.div(bln.sum(axis=1), axis=0) * 100
f, ax = plt.subplots(figsize=(9, 4.5)); bawah = np.zeros(6)
for e in EV:
    ax.bar(x, prop[e].values, bottom=bawah, label=e)
    bawah += prop[e].values
ax.set_xticks(x); ax.set_xticklabels(LBL[:6]); ax.set_ylabel('Proporsi (%)'); ax.set_title('Proporsi Event terhadap seluruh transaksi bulan itu'); ax.legend(fontsize=8, loc='lower left')
simpan(f, '2_proporsi')

# 3. Garis regresi + prediksi Oktober
f, axes = grid()
for ax, e in zip(axes, EV):
    d = fit[e]; r = d['r']
    ax.plot(x, d['y'], 'o-', label='Data aktual'); ax.plot(xs, r.intercept + r.slope * xs, '--', label='Garis regresi')
    ax.plot([7], [d['pred']], 's', color='red', label='Prediksi Okt'); ax.vlines(7, d['lo'], d['hi'], color='red', alpha=.4)
    ax.set_xticks(xs); ax.set_xticklabels(LBL); ax.set_title('%s (R²=%.2f)' % (e, r.rvalue ** 2)); ax.set_ylabel('Jumlah transaksi'); ax.legend(fontsize=8)
for ax in axes[len(EV):]: ax.axis('off')
simpan(f, '3_regresi')

# 4. Residual per bulan
f, axes = grid(3.5)
for ax, e in zip(axes, EV):
    ax.bar(x, fit[e]['res'], color=['tab:green' if v >= 0 else 'tab:red' for v in fit[e]['res']]); ax.axhline(0, color='k', lw=.8)
    ax.set_xticks(x); ax.set_xticklabels(LBL[:6]); ax.set_title('Residual %s (aktual - garis)' % e); ax.set_ylabel('Selisih transaksi')
for ax in axes[len(EV):]: ax.axis('off')
simpan(f, '4_residual')

# 5. Aktual vs prediksi garis
f, axes = grid(4)
for ax, e in zip(axes, EV):
    d = fit[e]; lim = [0, max(d['y'].max(), d['yh'].max()) * 1.1]
    ax.plot(lim, lim, 'k--', lw=.8, label='Pas sempurna'); ax.scatter(d['yh'], d['y'])
    for i, b in enumerate(LBL[:6]): ax.annotate(b, (d['yh'][i], d['y'][i]), fontsize=8, xytext=(3, 3), textcoords='offset points')
    ax.set_xlabel('Nilai dari garis regresi'); ax.set_ylabel('Data aktual'); ax.set_title('Aktual vs garis: %s' % e); ax.legend(fontsize=8)
for ax in axes[len(EV):]: ax.axis('off')
simpan(f, '5_aktual_vs_prediksi')

# 6. Kemiringan dengan CI 95%
f, ax = plt.subplots(figsize=(9, 1.6 + 0.9 * len(EV))); yy = np.arange(len(EV))[::-1]
for yi, e in zip(yy, EV):
    d = fit[e]; ax.errorbar(d['r'].slope, yi, xerr=[[d['r'].slope - d['cl']], [d['ch'] - d['r'].slope]], fmt='o', capsize=4)
ax.axvline(0, color='r', ls='--', lw=1); ax.set_yticks(yy); ax.set_yticklabels(EV)
ax.set_xlabel('Kemiringan (transaksi per bulan), CI 95%'); ax.set_title('Kemiringan regresi per Event (garis merah = 0)')
simpan(f, '6_slope_ci')

# Masukkan semua grafik ke sheet 'Grafik' di file hasil regresi
wb = load_workbook(HASIL)
if 'Grafik' in wb.sheetnames: del wb['Grafik']
ws = wb.create_sheet('Grafik'); baris = 1
for fn in files:
    im = XLImage(str(fn)); im.width, im.height = im.width * 0.55, im.height * 0.55
    ws['A%d' % baris] = fn; ws.add_image(im, 'A%d' % (baris + 1)); baris += int(im.height / 20) + 4
wb.save(HASIL)
print(files)

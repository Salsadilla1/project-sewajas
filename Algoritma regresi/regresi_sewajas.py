# -*- coding: utf-8 -*-
"""
REGRESI LINEAR PER EVENT - Sewa Jas Tanjungpinang
Input : DATA_SIAP_MINING_4kelompok.xlsx (sheet Transaksi) dari siapmining_sewajas.py
Output: HASIL_REGRESI_4kelompok.xlsx (Data Bulanan, Hasil Regresi) dan grafik_regresi_4kelompok.png
Model : jumlah transaksi per bulan ~ urutan bulan (April = 1 ... September = 6), prediksi Oktober (7)
"""
from pathlib import Path

import numpy as np, pandas as pd
from scipy import stats
import matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt
from openpyxl import load_workbook
from openpyxl.styles import Font, PatternFill, Alignment
from openpyxl.utils import get_column_letter

BASE = Path(__file__).resolve().parent
DATA = BASE.parent / 'SiapMining_2401020164' / 'DATA_SIAP_MINING_4kelompok.xlsx'
OUT = BASE / 'HASIL_REGRESI.xlsx'

t = pd.read_excel(DATA, sheet_name='Transaksi')
NAMA = {4: 'April', 5: 'Mei', 6: 'Juni', 7: 'Juli', 8: 'Agustus', 9: 'September'}
bulanan = t.pivot_table(index='Bulan', columns='Event', values='ID', aggfunc='count', fill_value=0).reindex(range(4, 10), fill_value=0)
bulanan.insert(0, 'Urutan Bulan', range(1, 7)); bulanan.insert(1, 'Nama Bulan', [NAMA[b] for b in bulanan.index])

x = np.arange(1, 7); n = len(x); xn = 7
tcrit = stats.t.ppf(0.975, n - 2)
rows, fit = [], {}
EV = ['Pendidikan', 'Profesional dan Organisasi', 'Keluarga dan Perayaan', 'Kreatif']
for ev in EV:
    y = bulanan[ev].values.astype(float)
    r = stats.linregress(x, y)
    res = y - (r.intercept + r.slope * x)
    s = np.sqrt((res ** 2).sum() / (n - 2))
    pred = r.intercept + r.slope * xn
    sp = s * np.sqrt(1 + 1 / n + (xn - x.mean()) ** 2 / ((x - x.mean()) ** 2).sum())
    fit[ev] = (r, pred, pred - tcrit * sp, pred + tcrit * sp)
    rows.append({'Event': ev, 'Intercept': r.intercept, 'Kemiringan (transaksi/bulan)': r.slope, 'R2': r.rvalue ** 2,
                 'p-value': r.pvalue, 'CI 95% bawah': r.slope - tcrit * r.stderr, 'CI 95% atas': r.slope + tcrit * r.stderr,
                 'MAE': np.abs(res).mean(), 'RMSE': np.sqrt((res ** 2).mean()),
                 'Prediksi Oktober 2026': pred, 'PI 95% bawah': pred - tcrit * sp, 'PI 95% atas': pred + tcrit * sp})
h = pd.DataFrame(rows)
# koreksi Holm
p = h['p-value'].values; o = np.argsort(p); m = len(p); adj = np.empty(m); run = 0
for k, i in enumerate(o): run = max(run, min(1, (m - k) * p[i])); adj[i] = run
h['p-value Holm'] = adj
h['Arah Tren'] = np.where(h['Kemiringan (transaksi/bulan)'] > 0, 'Naik', 'Turun')
h['Signifikan (Holm < 0,05)'] = np.where(h['p-value Holm'] < 0.05, 'Ya', 'Tidak')
h['Prediksi dibulatkan'] = h['Prediksi Oktober 2026'].clip(lower=0).round().astype(int)

fig, axes = plt.subplots(2, 2, figsize=(11, 7))
for ax, ev in zip(axes.ravel(), fit):
    r, pred, lo, hi = fit[ev]; xs = np.arange(1, 8)
    ax.plot(x, bulanan[ev].values, 'o-', label='Data aktual')
    ax.plot(xs, r.intercept + r.slope * xs, '--', label='Garis regresi')
    ax.plot([7], [pred], 's', color='red', label='Prediksi Okt'); ax.vlines(7, lo, hi, color='red', alpha=.4)
    ax.set_xticks(xs); ax.set_xticklabels(['Apr', 'Mei', 'Jun', 'Jul', 'Agu', 'Sep', 'Okt'])
    ax.set_title('Event %s' % ev); ax.set_ylabel('Jumlah transaksi'); ax.legend(fontsize=8)
plt.tight_layout(); plt.savefig(BASE / 'grafik_regresi_4kelompok.png', dpi=150)

with pd.ExcelWriter(OUT, engine='openpyxl') as w:
    bulanan.reset_index().to_excel(w, sheet_name='Data Bulanan', index=False)
    h.to_excel(w, sheet_name='Hasil Regresi', index=False)
wb = load_workbook(OUT)
for ws in wb:
    for row in ws.iter_rows():
        for c in row:
            c.font = Font(name='Arial', size=10)
            if isinstance(c.value, float): c.number_format = '0.0000'
    for c in ws[1]:
        c.font = Font(name='Arial', size=10, bold=True, color='FFFFFF'); c.fill = PatternFill('solid', start_color='1F3864')
        c.alignment = Alignment(horizontal='center', vertical='center', wrap_text=True)
    for i, col in enumerate(ws.columns, 1):
        ws.column_dimensions[get_column_letter(i)].width = min(max(10, max(len(str(c.value or '')) for c in col) + 2), 40)
    ws.freeze_panes = 'A2'
wb.save(OUT)
print(bulanan); print(h.T)

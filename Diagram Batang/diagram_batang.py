# -*- coding: utf-8 -*-
"""
DIAGRAM BATANG - Sewa Jas Tanjungpinang
Pakai: python diagram_batang.py 2  atau  python diagram_batang.py 4
Output: batang<k>k_1_per_bulan.png (batang berkelompok per bulan), batang<k>k_2_total_event.png (total per Event)
"""
import sys
from pathlib import Path

import numpy as np, pandas as pd
import matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt

BASE = Path(__file__).resolve().parent
DATA_DIR = BASE.parent / 'SiapMining_2401020164'

K = sys.argv[1] if len(sys.argv) > 1 else '4'
if K == '2': DATA, EV = DATA_DIR / 'DATA_SIAP_MINING.xlsx', ['Formal', 'Informal']
else: DATA, EV = DATA_DIR / 'DATA_SIAP_MINING_4kelompok.xlsx', ['Pendidikan', 'Profesional dan Organisasi', 'Keluarga dan Perayaan', 'Kreatif']
t = pd.read_excel(DATA, sheet_name='Transaksi')
b = t.pivot_table(index='Bulan', columns='Event', values='ID', aggfunc='count', fill_value=0).reindex(range(4, 10), fill_value=0)[EV]
BL = ['April', 'Mei', 'Juni', 'Juli', 'Agustus', 'September']

# 1. Batang berkelompok per bulan
f, ax = plt.subplots(figsize=(10, 5)); w = 0.8 / len(EV); x = np.arange(6)
for i, e in enumerate(EV):
    bars = ax.bar(x + (i - (len(EV) - 1) / 2) * w, b[e].values, w, label=e)
    ax.bar_label(bars, fontsize=8, padding=2)
ax.set_xticks(x); ax.set_xticklabels(BL); ax.set_ylabel('Jumlah transaksi')
ax.set_title('Jumlah transaksi per Event per bulan (%s kelompok)' % K); ax.set_ylim(0, b.values.max() * 1.25); ax.legend(fontsize=9, loc='upper left', ncol=len(EV))
f.tight_layout(); f.savefig(BASE / ('batang%sk_1_per_bulan.png' % K), dpi=140); plt.close(f)

# 2. Batang total transaksi per Event
tot = b.sum()
f, ax = plt.subplots(figsize=(8, 4.5)); bars = ax.bar(EV, tot.values, color=plt.cm.tab10(np.arange(len(EV))))
ax.bar_label(bars, labels=['%d (%.1f%%)' % (v, v / tot.sum() * 100) for v in tot.values], fontsize=9, padding=2)
ax.set_ylabel('Jumlah transaksi'); ax.set_title('Total transaksi per Event, April-September 2026 (%s kelompok)' % K)
if K == '4': plt.setp(ax.get_xticklabels(), rotation=12, ha='right')
ax.set_ylim(0, tot.max() * 1.15); f.tight_layout(); f.savefig(BASE / ('batang%sk_2_total_event.png' % K), dpi=140); plt.close(f)
print(b, tot)

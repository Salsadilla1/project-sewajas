# -*- coding: utf-8 -*-
"""
DATA BERSIH FINAL (siap mining) - Sewa Jas Tanjungpinang
Input : DATA_BERSIH.xlsx (hasil databersih_sewajas.py)
Output: DATA_SIAP_MINING_4kelompok.xlsx (sheet Log Preprocessing, Transaksi, Detail)
Isi   : cuma penyesuaian data dan log, tidak ada algoritma. Regresi ada di regresi_sewajas.py
"""
import re
from pathlib import Path

import numpy as np, pandas as pd
from openpyxl import load_workbook
from openpyxl.styles import Font, PatternFill, Alignment
from openpyxl.utils import get_column_letter

BASE = Path(__file__).resolve().parent
SUMBER = BASE / 'DATA_BERSIH.xlsx'

t = pd.read_excel(SUMBER, sheet_name='Transaksi Bersih')
d = pd.read_excel(SUMBER, sheet_name='Detail Bersih')
log0 = pd.read_excel(SUMBER, sheet_name='Log Preprocessing')
n_awal = len(t)

# Event diringkas jadi 4 kelompok
PETA = {'Pendidikan': 'Pendidikan', 'Profesional': 'Profesional dan Organisasi', 'Organisasi': 'Profesional dan Organisasi',
        'Formal': 'Profesional dan Organisasi', 'Keluarga': 'Keluarga dan Perayaan',
        'Perayaan Kemerdekaan': 'Keluarga dan Perayaan', 'Kreatif': 'Kreatif'}
t['Event'] = t['Event'].map(PETA)
EVENTS = ['Pendidikan', 'Profesional dan Organisasi', 'Keluarga dan Perayaan', 'Kreatif']
# Paket + Tambahan dianggap Paket One Set
n_pt = int((t['Jenis Transaksi'] == 'Paket + Tambahan').sum())
t['Jenis Transaksi'] = t['Jenis Transaksi'].replace({'Paket + Tambahan': 'Paket One Set'})
# Kolom yang dibuang
kolom_buang = ['Kegiatan', 'Jenis Acara', 'Jenis Transaksi (Grup)', 'Biaya Paket (Rp)',
               'Kategori Diimputasi', 'Tanggal Dikoreksi', 'Kegiatan Diimputasi',
               'Durasi Dikoreksi', 'Biaya Dikoreksi', 'Event Diimputasi']
t = t.drop(columns=kolom_buang)
t = t[['ID', 'Tanggal Sewa', 'Hari', 'Bulan', 'Kategori Pelanggan', 'Event', 'Jenis Transaksi',
       'Durasi (hari)', 'Jumlah Jenis', 'Biaya Tambahan (Rp)', 'Total (Rp)']]
# Tanggal ditulis sebagai teks YYYY-MM-DD supaya tidak muncul jam 00:00:00 di aplikasi apa pun
tgl = pd.to_datetime(t['Tanggal Sewa'])
t['Tanggal Sewa'] = tgl.dt.strftime('%Y-%m-%d')

# ===== Log Preprocessing =====
# log lama: buang baris yang sudah tidak berlaku, rapikan keterangan yang menyebut kolom penanda
buang = (log0['Tahap'].isin(['Akhir', 'Pemeriksaan akhir'])
         | ((log0['Tahap'] == 'Event') & log0['Keterangan'].str.startswith('  - '))
         | log0['Keterangan'].str.startswith('Kolom baru'))
L = log0[~buang].copy()
L['Keterangan'] = (L['Keterangan']
                   .str.replace(r'\s*\(ditandai di kolom [^)]*\)', '', regex=True)
                   .str.replace(r';\s*ditandai di kolom [^;]*$', '', regex=True))
tt = pd.to_datetime(t['Tanggal Sewa'])
baru = [
 ('Siap mining', 'Event diringkas jadi 4 kelompok: Pendidikan (wisuda, sidang, seminar, presentasi, kampus, sekolah)', int((t.Event == 'Pendidikan').sum())),
 ('Siap mining', 'Event diringkas jadi 4 kelompok: Profesional dan Organisasi (profesional, wawancara kerja, organisasi, acara formal umum)', int((t.Event == 'Profesional dan Organisasi').sum())),
 ('Siap mining', 'Event diringkas jadi 4 kelompok: Keluarga dan Perayaan (pernikahan, 17 Agustusan)', int((t.Event == 'Keluarga dan Perayaan').sum())),
 ('Siap mining', 'Event diringkas jadi 4 kelompok: Kreatif (pemotretan)', int((t.Event == 'Kreatif').sum())),
 ('Siap mining', 'Jenis Transaksi Paket + Tambahan digabung ke Paket One Set (hasil: Paket One Set)', int((t['Jenis Transaksi'] == 'Paket One Set').sum())),
 ('Siap mining', '  - dari Paket + Tambahan', n_pt),
 ('Siap mining', 'Jenis Transaksi Satuan', int((t['Jenis Transaksi'] == 'Satuan').sum())),
 ('Siap mining', 'Kolom Kegiatan dan Jenis Acara tidak dibawa karena sudah diringkas ke Event', 2),
 ('Siap mining', 'Kolom penanda dan kolom biaya yang dibuang: Biaya Paket, Kategori Diimputasi, Tanggal Dikoreksi, Kegiatan Diimputasi, Durasi Dikoreksi, Biaya Dikoreksi, Event Diimputasi (dan Jenis Transaksi (Grup))', 8),
 ('Siap mining', 'Tanggal Sewa ditulis sebagai teks YYYY-MM-DD (tanpa jam)', len(t)),
 ('Fitur', 'Kolom turunan di data siap mining: Event, Bulan, Hari, Jumlah Jenis, Jenis Transaksi', 5),
 ('Akhir', 'Transaksi siap mining', len(t)),
 ('Akhir', 'Baris detail siap mining', len(d)),
]
cek = [
 ('Nilai kosong pada Transaksi', int(t.isna().sum().sum())),
 ('Nilai kosong pada Detail', int(d.isna().sum().sum())),
 ('ID transaksi ganda', int(t.ID.duplicated().sum())),
 ('Barang ganda dalam satu transaksi', int(d.duplicated(['ID', 'Kode Barang']).sum())),
 ('Detail tanpa transaksi', int((~d.ID.isin(t.ID)).sum())),
 ('Transaksi tanpa detail', int((~t.ID.isin(d.ID)).sum())),
 ('Jumlah Jenis tidak sama dengan jumlah barang detail', int((t.set_index('ID')['Jumlah Jenis'] != d.groupby('ID').size()).sum())),
 ('Tanggal di luar April-September 2026', int(((tt < '2026-04-01') | (tt > '2026-09-30')).sum())),
 ('Bulan tidak sama dengan tanggal', int((tt.dt.month != t['Bulan']).sum())),
 ('Durasi di luar 1-3 hari', int((~t['Durasi (hari)'].between(1, 3)).sum())),
 ('Total <= 0', int((t['Total (Rp)'] <= 0).sum())),
 ('Event selain 4 kelompok', int((~t.Event.isin(EVENTS)).sum())),
 ('Jenis Transaksi selain Satuan/Paket One Set', int((~t['Jenis Transaksi'].isin(['Satuan', 'Paket One Set'])).sum())),
]
baru += [('Pemeriksaan akhir', 'Jumlah masalah: ' + p, j) for p, j in cek]
LOG = pd.concat([L, pd.DataFrame(baru, columns=L.columns)], ignore_index=True)

OUT = BASE / 'DATA_SIAP_MINING_4kelompok.xlsx'
with pd.ExcelWriter(OUT, engine='openpyxl') as w:
    LOG.to_excel(w, sheet_name='Log Preprocessing', index=False)
    t.to_excel(w, sheet_name='Transaksi', index=False)
    d.to_excel(w, sheet_name='Detail', index=False)
wb = load_workbook(OUT)
for ws in wb:
    for row in ws.iter_rows():
        for c in row: c.font = Font(name='Arial', size=10)
    for c in ws[1]:
        c.font = Font(name='Arial', size=10, bold=True, color='FFFFFF'); c.fill = PatternFill('solid', start_color='1F3864')
        c.alignment = Alignment(horizontal='center', vertical='center', wrap_text=True)
    for i, col in enumerate(ws.columns, 1):
        ws.column_dimensions[get_column_letter(i)].width = min(max(10, max(len(str(c.value or '')) for c in col) + 2), 40 if ws.title != 'Log Preprocessing' else 90)
    ws.freeze_panes = 'A2'
wb.save(OUT)
print(t.shape, d.shape, len(LOG)); print(t['Tanggal Sewa'].head(3).tolist()); print(LOG.tail(30).to_string())

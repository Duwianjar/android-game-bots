# Fruit Blade Pop Crush - Analisis Monetisasi & Panduan Bot

Panduan teknis dan catatan monetisasi untuk game **Fruit Blade Pop Crush**.

- **Nama Game**: Fruit Blade Pop Crush
- **Package ID**: `com.starlightgame.fruitbladepopcrush`
- **Developer / Perusahaan**: ACM PROJECTS & AUTOMATION LTD / Elias Galvin
- **Kategori**: Blade / Fruit Slice Puzzle
- **Skrip Bot**: `fruit-blade-pop-crush/fruit_blade_guardian_bot.py`

---

## 1. Catatan Penarikan & Analisis Monetisasi

| Parameter | Keterangan |
|---|---|
| **Instalasi Pertama** | Tersedia bot guardian otomatis; rawan terblokir. Belum ada catatan penarikan awal. |
| **Instalasi Kedua** | **Penarikan kedua perlu pakai OVO nomor baru.** |
| **Instalasi Ketiga** | Belum ada catatan. |
| **Instalasi Keempat** | **Penarikan Rp10.000 aman dan cepat pakai OVO.** Jangan WD sebelum saldo Rp25.000 kalau bisa. |
| **Instalasi Kelima** | **Aman, penarikan Rp2.000, Rp1.000, dan Rp2.000.** |
| **Instalasi Keenam** | **Terblokir (seperti Woodland).** |
| **Rekomendasi Instalasi** | **Prioritas 6 (di bawah Woodland Tile Match).** Gunakan OVO nomor baru mulai instalasi kedua. |
| **Metode Pencairan** | DANA / OVO / Rekening Baru. |

---

## 2. Fitur Bot Guardian (`fruit_blade_guardian_bot.py`)

- **Auto Foreground**: Membuka game otomatis jika tertutup atau teralihkan ke app lain.
- **Smart Ad Dismissal**: Deteksi & tutup iklan otomatis (UI dump, contour, arrow detection).
- **DOBEL & Bubble Handler**: Auto tap reward DOBEL / gelembung saldo.
- **Telegram Notification**: Monitoring saldo berkala dan kirim progres ke Telegram.

### Cara Menjalankan Bot:
```bash
cd /Users/macbookair/android-game-bots/fruit-blade-pop-crush
./run_fruit_blade_guardian_bot.sh
```

#!/usr/bin/env python3
"""Bot Lucky Fruit Quest: lempar pisau lewat ADB.

Pisau diketuk hanya jika layar game ada di depan, pisau terlihat, dan ada
buah di jalur atasnya. Tombol lain (Tukar, iklan, popup) tidak pernah disentuh.
Jika peti dengan tombol BUKA (iklan) muncul, bot berbunyi dan menunggu Anda.
Setelah Anda mengetuk BUKA sendiri, bot menunggu 60 detik lalu mencari tombol
tutup (X, >, >>, >|) di pojok kiri atas atau kanan atas.

Pakai:  python3 bot_lucky_fruit_quest.py            (berhenti dengan Ctrl+C)
        python3 bot_lucky_fruit_quest.py --maks 5   (maksimal 5 lemparan)
"""
import argparse
import os
import shutil
import struct
import subprocess
import sys
import time

PAKET = "com.lucky.fruit.quest"
ADB = shutil.which("adb") or os.path.expanduser("~/Library/Android/sdk/platform-tools/adb")

# Koordinat acuan diambil pada layar 720x1640, lalu diskalakan.
DASAR_L, DASAR_T = 720, 1640
KOTAK_GAGANG = (345, 1300, 375, 1420)
KOTAK_BILAH = (345, 1200, 375, 1310)
JALUR_BUAH = (320, 420, 400, 1100)
TITIK_PISAU = (360, 1310)
TOMBOL_BUKA = ((175, 1245, 198, 1320), (528, 1245, 545, 1320))  # sisi kiri dan kanan


def adb(*args):
    return subprocess.run([ADB, *args], capture_output=True, check=True, timeout=15).stdout


def layar():
    """Tangkapan layar mentah (RGBA), tanpa library tambahan."""
    data = adb("exec-out", "screencap")
    lebar, tinggi = struct.unpack("<II", data[:8])
    header = len(data) - lebar * tinggi * 4
    return lebar, tinggi, memoryview(data)[header:]


def rasio(gambar, kotak, cocok, langkah=4):
    """Bagian piksel di dalam kotak yang lolos fungsi cocok(r, g, b)."""
    lebar, tinggi, px = gambar
    x1, y1, x2, y2 = kotak
    x1, x2 = x1 * lebar // DASAR_L, x2 * lebar // DASAR_L
    y1, y2 = y1 * tinggi // DASAR_T, y2 * tinggi // DASAR_T
    total = kena = 0
    for y in range(y1, y2, langkah):
        for x in range(x1, x2, langkah):
            i = (y * lebar + x) * 4
            total += 1
            kena += cocok(px[i], px[i + 1], px[i + 2])
    return kena / total


def jingga(r, g, b):
    return r > 180 and 60 < g < 170 and b < 90


def terang(r, g, b):
    return r > 140 and g > 160 and b > 180


def warna_buah(r, g, b):
    # Buah berwarna pekat; latar biru dan cipratan pudar tidak lolos.
    return max(r, g) > 170 and b < max(r, g) * 0.55


def ada_pisau(gambar):
    return rasio(gambar, KOTAK_GAGANG, jingga) > 0.15 and rasio(gambar, KOTAK_BILAH, terang) > 0.15


def ada_buah(gambar):
    return rasio(gambar, JALUR_BUAH, warna_buah) > 0.04


def hijau(r, g, b):
    return g > 120 and r < 190 and b < 100 and g > r


def ada_tombol_buka(gambar):
    return all(rasio(gambar, k, hijau) > 0.8 for k in TOMBOL_BUKA)


def activity_depan():
    return adb("shell", "dumpsys activity activities | grep mResumedActivity").decode(errors="replace")


SUDUT = ((570, 95, 710, 200), (10, 95, 150, 200))  # kanan atas dulu; kiri atas sering berisi ikon suara


def cari_tombol_tutup(gambar, pucat=False):
    """Titik tengah ikon tutup (X, >, >>, >|) di pojok atas, atau None.

    Dibaca dari gambar karena ikon iklan tidak muncul di daftar elemen Android.
    Ikon dicari sebagai bentuk kecil yang kontras di atas latar polos.
    """
    lebar, tinggi, px = gambar
    for x1, y1, x2, y2 in SUDUT:
        x1, x2 = x1 * lebar // DASAR_L, x2 * lebar // DASAR_L
        y1, y2 = y1 * tinggi // DASAR_T, y2 * tinggi // DASAR_T
        terangnya = {}
        for y in range(y1, y2, 2):
            for x in range(x1, x2, 2):
                i = (y * lebar + x) * 4
                terangnya[x, y] = (px[i] + px[i + 1] + px[i + 2]) // 3
        latar = sorted(terangnya.values())[len(terangnya) // 2]
        if sum(abs(v - latar) < 30 for v in terangnya.values()) < 0.6 * len(terangnya):
            continue  # latar ramai (video masih diputar)
        if pucat:  # ikon putih di atas latar terang, kontrasnya rendah
            sisa = {k for k, v in terangnya.items() if v > 245 and v - latar > 18}
        else:
            sisa = {k for k, v in terangnya.items() if abs(v - latar) > 90}
        calon = []
        while sisa:
            tumpukan = [sisa.pop()]
            bentuk = []
            while tumpukan:
                x, y = tumpukan.pop()
                bentuk.append((x, y))
                for t in ((x + dx, y + dy) for dx in (-6, -4, -2, 0, 2, 4, 6) for dy in (-2, 0, 2)):
                    if t in sisa:
                        sisa.remove(t)
                        tumpukan.append(t)
            xs, ys = [k[0] for k in bentuk], [k[1] for k in bentuk]
            l, t = max(xs) - min(xs) + 2, max(ys) - min(ys) + 2
            isi = len(bentuk) * 4 / (l * t)
            batas = lebar / DASAR_L
            utuh = min(xs) > x1 and max(xs) < x2 - 2 and min(ys) > y1 and max(ys) < y2 - 2
            if utuh and 14 * batas <= l <= 60 * batas and 12 * batas <= t <= 60 * batas and 0.1 < isi < 0.75:
                calon.append(((min(xs) + max(xs)) // 2, (min(ys) + max(ys)) // 2))
        if calon:
            # Ikon tutup ada di sisi paling tepi; tulisan di sebelahnya diabaikan.
            return min(calon) if x1 < lebar // 2 else max(calon)
    return None if pucat else cari_tombol_tutup(gambar, pucat=True)


def main():
    p = argparse.ArgumentParser(description="Bot lempar pisau")
    p.add_argument("--maks", type=int, default=0, help="batas jumlah lemparan (0 = tanpa batas)")
    p.add_argument("--jeda", type=float, default=0.8, help="jeda setelah melempar, detik")
    p.add_argument("--waktu", type=float, default=0, help="berhenti setelah sekian detik (0 = tanpa batas)")
    p.add_argument("--tunggu-iklan", type=float, default=60, help="detik menunggu sebelum menutup iklan")
    a = p.parse_args()

    lemparan = 0
    mulai = time.time()
    status_lama = None
    iklan_sejak = None
    print("Bot berjalan. Tekan Ctrl+C untuk berhenti.", flush=True)
    while (not a.maks or lemparan < a.maks) and (not a.waktu or time.time() - mulai < a.waktu):
        depan = activity_depan()
        # Semua layar lain milik game dianggap iklan (AdMob, AppLovin, dll).
        if f"{PAKET}/" in depan and f"{PAKET}/.GameActivity" not in depan:
            iklan_sejak = iklan_sejak or time.time()
            if time.time() - iklan_sejak < a.tunggu_iklan:
                status, tunggu = f"iklan diputar, menunggu {a.tunggu_iklan:.0f} detik", 2
            else:
                titik = cari_tombol_tutup(layar())
                if titik:
                    adb("shell", "input", "tap", str(titik[0]), str(titik[1]))
                    status, tunggu = f"tombol tutup diketuk di {titik}", 3
                else:
                    status, tunggu = "tombol tutup belum ketemu (tutup manual jika perlu)", 3
                    if status != status_lama:
                        print("\a", end="")
        elif iklan_sejak and ("com.android.vending/" in depan or "com.android.chrome/" in depan):
            # Iklan kadang membuka Play Store atau Chrome; kembali ke game.
            adb("shell", "input", "keyevent", "4")
            status, tunggu = "Play Store/Chrome terbuka dari iklan, menekan Kembali", 3
        elif f"{PAKET}/.GameActivity" not in depan:
            iklan_sejak = None
            status, tunggu = "game tidak di depan", 2
        else:
            iklan_sejak = None
            gambar = layar()
            if ada_tombol_buka(gambar):
                status, tunggu = "peti muncul: pilih BUKA atau LEVEL BERIKUTNYA di HP", 2
                if status != status_lama:
                    print("\a", end="")
            elif not ada_pisau(gambar):
                status, tunggu = "pisau tidak terlihat", 1
            elif not ada_buah(gambar):
                status, tunggu = "menunggu buah di atas pisau", 0
            else:
                x = TITIK_PISAU[0] * gambar[0] // DASAR_L
                y = TITIK_PISAU[1] * gambar[1] // DASAR_T
                adb("shell", "input", "tap", str(x), str(y))
                lemparan += 1
                status, tunggu = f"lempar #{lemparan}", a.jeda
        if status != status_lama:
            print(status, flush=True)
            status_lama = status
        time.sleep(tunggu)
    print(f"Selesai. Total lemparan: {lemparan}")


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\nBot dihentikan.")
    except (subprocess.SubprocessError, OSError) as e:
        sys.exit(f"ADB gagal: {e}. Cek kabel USB dan 'adb devices'.")

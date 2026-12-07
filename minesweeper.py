import random #IMPORT dari library python untuk membuat angka acak 

BARIS = 5
KOLOM = 5
JUMLAH_BOM = 5

# 8 arah tetangga: (delta_baris, delta_kolom) untuk basis posisi
ARAH_TETANGGA = [
    (-1, -1), (-1, 0), (-1, 1),
    (0, -1),           (0, 1),
    (1, -1),  (1, 0),  (1, 1),
]

#Buat fungsi untuk menambah bom secara acak di papan permainan 
def buat_papan_bom(baris, kolom, jumlah_bom):
    papan = [[0 for _ in range(kolom)] for _ in range(baris)]
    terpasang = 0
    while terpasang < jumlah_bom:
        r = random.randrange(baris)
        c = random.randrange(kolom)
        if papan[r][c] == 0:
            papan[r][c] = 1
            terpasang += 1
    return papan

#Buat fungsi untuk menampilkan papan permainan dengan sel tertutup
def buat_papan_tampil(baris, kolom):
    return [["#" for _ in range(kolom)] for _ in range(baris)]

#Buat fungsi untuk mengecek apakah koordinat berada dalam batas papan permainan 
def dalam_batas(r, c, baris=BARIS, kolom=KOLOM):
    return 0 <= r < baris and 0 <= c < kolom

#Buat fungsi untuk menghitung jumlah bom di sekitar sel tertentu
def hitung_bom_sekitar(papan_bom, r, c):
    total_bom = 0
    for dr, dc in ARAH_TETANGGA:
        nr, nc = r + dr, c + dc
        if dalam_batas(nr, nc) and papan_bom[nr][nc] == 1:
            total_bom += 1
    return total_bom

#Buat fungsi untuk tampilan posisi baris,kolom, bendera, arahan, yang lebih rapih.
def tampil_papan(papan_tampil):
    print("\n    " + " ".join(f"{j + 1}" for j in range(KOLOM)))
    print("   +" + "-" * (KOLOM * 2 + 1))
    for i in range(BARIS):
        label_baris = chr(ord("A") + i)
        isi_baris = " ".join(papan_tampil[i][j] for j in range(KOLOM))
        print(f" {label_baris} | {isi_baris}")
    print("\nKeterangan: # = tertutup | F = bendera | 0-8 = jumlah bom sekitar")

#Buat fungsi untuk input pengguna masukkan koordinat
def baca_koordinat(pesan="Masukkan koordinat (contoh B3): "):
    raw = input(pesan).strip().upper()
    if len(raw) < 2:
        return None

    huruf = raw[0]
    angka_str = raw[1:]

    if not huruf.isalpha() or not angka_str.isdigit():#jika input tidak valid, maka akan mengembalikan None.
        return None

    r = ord(huruf) - ord("A")
    c = int(angka_str) - 1

    if not dalam_batas(r, c):
        return None
    return r, c

#Buat fungsi untuk buka sel
def buka_sel(papan_bom, papan_tampil, r, c):
    if papan_tampil[r][c] != "#":
        return

    jumlah_bom = hitung_bom_sekitar(papan_bom, r, c)
    papan_tampil[r][c] = str(jumlah_bom)

    # Jika tidak ada bom di sekitar (0), buka tetangga yang masih tertutup secara berantai
    if jumlah_bom == 0:
        for dr, dc in ARAH_TETANGGA:
            nr, nc = r + dr, c + dc
            if dalam_batas(nr, nc) and papan_tampil[nr][nc] == "#":
                buka_sel(papan_bom, papan_tampil, nr, nc)

#Buat fungsi untuk menandai bendera pada sel tertentu 
def tandai_bendera(papan_tampil, r, c):
    if papan_tampil[r][c] == "#":
        papan_tampil[r][c] = "F"
        print(f">> Bendera dipasang di {chr(ord('A') + r)}{c + 1}.")
    elif papan_tampil[r][c] == "F":
        papan_tampil[r][c] = "#"
        print(f">> Bendera dilepas dari {chr(ord('A') + r)}{c + 1}.")
    else:
        print(">> Sel sudah terbuka, tidak bisa diberi bendera.")

#Buat fungsi untuk mengungkap semua bom ketika permainan berakhir
def ungkap_semua_bom(papan_bom, papan_tampil):
    for i in range(BARIS):
        for j in range(KOLOM):
            if papan_bom[i][j] == 1:
                papan_tampil[i][j] = "*"

#Buat fungsi untuk mengecek apakah pemain telah menang
def cek_menang(papan_bom, papan_tampil):
    for i in range(BARIS):
        for j in range(KOLOM):
            # Jika masih ada sel non-bom yang belum terbuka dengan angka/0
            if papan_bom[i][j] == 0 and papan_tampil[i][j] in ("#", "F"):
                return False
    return True

#Buat fungsi utama untuk menjalankan permainan Minesweeper
def main():
    papan_bom = buat_papan_bom(BARIS, KOLOM, JUMLAH_BOM)
    papan_tampil = buat_papan_tampil(BARIS, KOLOM)

    print("=== MINESWEEPER SEDERHANA (ARRAY 2D) ===")
    while True:
        tampil_papan(papan_tampil)
        print("\nAksi: [B]uka sel | [F]lag/bendera | [Q]uit")
        aksi = input("Pilih aksi: ").strip().upper()

        if aksi == "Q":
            print("Permainan dihentikan.")
            break
        elif aksi not in ("B", "F"):
            print(">> Pilihan aksi tidak valid. Gunakan B, F, atau Q.")
            continue

        koordinat = baca_koordinat()
        if koordinat is None:
            print(">> Koordinat tidak valid! Contoh format benar: A1 s.d. E5.")
            continue

        r, c = koordinat

        if aksi == "F":
            tandai_bendera(papan_tampil, r, c)
            continue

        if papan_tampil[r][c] == "F":
            print(">> Sel ditandai bendera (F). Lepas bendera dulu jika ingin membuka.")
            continue

        if papan_tampil[r][c] != "#":
            print(">> Sel tersebut sudah terbuka.")
            continue

        if papan_bom[r][c] == 1:
            ungkap_semua_bom(papan_bom, papan_tampil)
            tampil_papan(papan_tampil)
            print(f"\n>> BOOM! Kamu membuka sel {chr(ord('A') + r)}{c + 1} yang berisi bom. Game Over!")
            break

        buka_sel(papan_bom, papan_tampil, r, c)

        if cek_menang(papan_bom, papan_tampil):
            ungkap_semua_bom(papan_bom, papan_tampil)
            tampil_papan(papan_tampil)
            print("\n>> Selamat! Semua sel aman berhasil dibuka. Kamu menang!")
            break

#Tandai agar tidak dijalankan saat diimpot sebagai modul
if __name__ == "__main__":
    main()
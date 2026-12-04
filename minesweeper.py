import random
from flask import Flask, jsonify, render_template, request

app = Flask(__name__)

BARIS = 5
KOLOM = 5
JUMLAH_BOM = 5

ARAH_TETANGGA = [
    (-1, -1), (-1, 0), (-1, 1),
    (0, -1),           (0, 1),
    (1, -1),  (1, 0),  (1, 1),
]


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


def buat_papan_tampil(baris, kolom):
    return [["#" for _ in range(kolom)] for _ in range(baris)]


def dalam_batas(r, c, baris=BARIS, kolom=KOLOM):
    return 0 <= r < baris and 0 <= c < kolom


def hitung_bom_sekitar(papan_bom, r, c):
    total = 0
    for dr, dc in ARAH_TETANGGA:
        nr, nc = r + dr, c + dc
        if dalam_batas(nr, nc) and papan_bom[nr][nc] == 1:
            total += 1
    return total


def buka_sel(papan_bom, papan_tampil, r, c):
    if papan_tampil[r][c] != "#":
        return

    jumlah = hitung_bom_sekitar(papan_bom, r, c)
    papan_tampil[r][c] = str(jumlah)

    if jumlah == 0:
        for dr, dc in ARAH_TETANGGA:
            nr, nc = r + dr, c + dc
            if dalam_batas(nr, nc) and papan_tampil[nr][nc] == "#":
                buka_sel(papan_bom, papan_tampil, nr, nc)


def ungkap_bom(papan_bom, papan_tampil):
    for i in range(BARIS):
        for j in range(KOLOM):
            if papan_bom[i][j] == 1:
                papan_tampil[i][j] = "*"


def cek_menang(papan_bom, papan_tampil):
    for i in range(BARIS):
        for j in range(KOLOM):
            if papan_bom[i][j] == 0 and papan_tampil[i][j] in ("#", "F"):
                return False
    return True


def init_game():
    return {
        "papan_bom": buat_papan_bom(BARIS, KOLOM, JUMLAH_BOM),
        "papan_tampil": buat_papan_tampil(BARIS, KOLOM),
        "status": "playing",  # playing | win | lose
        "pesan": "Klik kiri untuk buka sel, klik kanan untuk pasang bendera.",
    }


game = init_game()


def response_state():
    return jsonify({
        "baris": BARIS,
        "kolom": KOLOM,
        "papan_tampil": game["papan_tampil"],
        "status": game["status"],
        "pesan": game["pesan"],
    })


@app.route("/")
def index():
    return render_template("index.html")


@app.route("/api/state", methods=["GET"])
def get_state():
    return response_state()


@app.route("/api/reset", methods=["POST"])
def reset_game():
    global game
    game = init_game()
    return response_state()


@app.route("/api/open", methods=["POST"])
def open_cell():
    if game["status"] != "playing":
        return response_state()

    data = request.get_json(silent=True) or {}
    r = data.get("r")
    c = data.get("c")

    if not isinstance(r, int) or not isinstance(c, int) or not dalam_batas(r, c):
        game["pesan"] = "Koordinat tidak valid!"
        return response_state(), 400

    papan_bom = game["papan_bom"]
    papan_tampil = game["papan_tampil"]

    if papan_tampil[r][c] == "F":
        game["pesan"] = "Sel ditandai bendera. Klik kanan dulu untuk melepas."
        return response_state()

    if papan_tampil[r][c] != "#":
        game["pesan"] = "Sel tersebut sudah terbuka."
        return response_state()

    if papan_bom[r][c] == 1:
        ungkap_bom(papan_bom, papan_tampil)
        game["status"] = "lose"
        game["pesan"] = "BOOM! Kamu mengenai bom. Game Over!"
        return response_state()

    buka_sel(papan_bom, papan_tampil, r, c)

    if cek_menang(papan_bom, papan_tampil):
        ungkap_bom(papan_bom, papan_tampil)
        game["status"] = "win"
        game["pesan"] = "Selamat! Semua sel aman terbuka. Kamu menang!"
    else:
        game["pesan"] = "Aman! Lanjutkan memilih sel."

    return response_state()


@app.route("/api/flag", methods=["POST"])
def flag_cell():
    if game["status"] != "playing":
        return response_state()

    data = request.get_json(silent=True) or {}
    r = data.get("r")
    c = data.get("c")

    if not isinstance(r, int) or not isinstance(c, int) or not dalam_batas(r, c):
        game["pesan"] = "Koordinat tidak valid!"
        return response_state(), 400

    papan_tampil = game["papan_tampil"]
    if papan_tampil[r][c] == "#":
        papan_tampil[r][c] = "F"
        game["pesan"] = "Bendera dipasang."
    elif papan_tampil[r][c] == "F":
        papan_tampil[r][c] = "#"
        game["pesan"] = "Bendera dilepas."
    else:
        game["pesan"] = "Sel sudah terbuka, tidak bisa diberi bendera."

    return response_state()


if __name__ == "__main__":
    app.run(debug=True)
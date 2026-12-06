const boardEl = document.getElementById("board");
const statusEl = document.getElementById("status");
const resetBtn = document.getElementById("reset-button");

const IMG_FLAG = "/static/images/flag.png";
const IMG_BOMB = "/static/images/bomb.png";

async function kirimRequest(url, method = "GET", body = null) {
    const options = { method, headers: {} };
    if (body !== null) {
        options.headers["Content-Type"] = "application/json";
        options.body = JSON.stringify(body);
    }
    const res = await fetch(url, options);
    return res.json();
}

function buatGambarAset(src, alt) {
    const img = document.createElement("img");
    img.src = src;
    img.alt = alt;
    img.className = "cell-icon";
    return img;
}

function renderPapan(state) {
    statusEl.textContent = state.pesan;
    boardEl.innerHTML = "";

    state.papan_tampil.forEach((baris, r) => {
        baris.forEach((nilai, c) => {
            const btn = document.createElement("button");
            btn.type = "button";
            btn.className = "cell";

            if (nilai === "#") {
                btn.textContent = "";
            } else if (nilai === "F") {
                btn.classList.add("flag");
                btn.appendChild(buatGambarAset(IMG_FLAG, "Bendera"));
            } else if (nilai === "*") {
                btn.classList.add("bomb");
                btn.appendChild(buatGambarAset(IMG_BOMB, "Bom"));
            } else {
                btn.classList.add("open");
                if (nilai !== "0") {
                    btn.textContent = nilai;
                    btn.classList.add(`num-${nilai}`);
                }
            }

            if (state.status !== "playing") {
                btn.disabled = true;
            }

            btn.addEventListener("click", async () => {
                const next = await kirimRequest("/api/open", "POST", { r, c });
                renderPapan(next);
            });

            btn.addEventListener("contextmenu", async (e) => {
                e.preventDefault();
                const next = await kirimRequest("/api/flag", "POST", { r, c });
                renderPapan(next);
            });

            boardEl.appendChild(btn);
        });
    });
}

resetBtn.addEventListener("click", async () => {
    const next = await kirimRequest("/api/reset", "POST");
    renderPapan(next);
});

(async () => {
    const initialState = await kirimRequest("/api/state");
    renderPapan(initialState);
})();
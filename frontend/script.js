//JavaScripti autor: Karl Matthias Kulo
//Kasutatud TI-assistent: Google Gemini

const nupp = document.getElementById("teemaNupp");
const root = document.documentElement;

//Kontrollime, kas praegu on tume või hele teema veebilehe peal.
function onTumeTeema() {
    if (root.classList.contains("dark")) return true;
    if (root.classList.contains("light")) return false;
    return window.matchMedia("(prefers-color-scheme: dark)").matches;
}

//Siis kui muudad teemat nupuga, muutub ka nupu sees olev sümbol.
function uuendaNupuTekst() {
    if (!nupp) return;
    nupp.textContent = onTumeTeema() ? "☾" : "☀";
}

//Salvestame teema uue oleku nupuvajutusel ja siis uuendame nupu teksti.
const salvestatud = localStorage.getItem("teema");
if (salvestatud === "light" || salvestatud === "dark") {
    root.classList.add(salvestatud);
}
uuendaNupuTekst();


//Ootame nupuvajutust ja vahetame teemat.
if (nupp) {
    nupp.addEventListener("click", () => {
        const uusTeema = onTumeTeema() ? "light" : "dark";
        root.classList.remove("light", "dark");
        root.classList.add(uusTeema);
        localStorage.setItem("teema", uusTeema);
        uuendaNupuTekst();
    });
}

//Jälgime, kui kasutaja muudab oma brauseri seadetes teemat.
window.matchMedia("(prefers-color-scheme: dark)").addEventListener("change", () => {
    if (!localStorage.getItem("teema")) {
        uuendaNupuTekst();
    }
});
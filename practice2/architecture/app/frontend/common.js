"use strict";

const $ = (id) => document.getElementById(id);

function formatBytes(bytes) {
    return bytes >= 1024 * 1024
        ? (bytes / (1024 * 1024)).toFixed(2) + " MiB"
        : (bytes / 1024).toFixed(1) + " KiB";
}

function bindFileInput(input, selectFile, isBusy) {
    input.addEventListener("change", () => selectFile(input.files[0]));
    const dropZone = $("drop-zone");
    dropZone.addEventListener("dragover", event => {
        event.preventDefault();
        if (!isBusy()) dropZone.classList.add("dragging");
    });
    dropZone.addEventListener("dragleave", () => dropZone.classList.remove("dragging"));
    dropZone.addEventListener("drop", event => {
        event.preventDefault();
        dropZone.classList.remove("dragging");
        if (isBusy() || !event.dataTransfer.files.length) return;
        const transfer = new DataTransfer();
        transfer.items.add(event.dataTransfer.files[0]);
        input.files = transfer.files;
        selectFile(input.files[0]);
    });
}

function startElapsedTimer() {
    const elapsed = $("elapsed");
    elapsed.textContent = "00:00";
    const started = performance.now();
    return setInterval(() => {
        const seconds = Math.floor((performance.now() - started) / 1000);
        elapsed.textContent = String(Math.floor(seconds / 60)).padStart(2, "0") + ":" + String(seconds % 60).padStart(2, "0");
    }, 250);
}

async function checkHealth() {
    const health = $("health");
    try {
        const response = await fetch("/health", { cache: "no-store" });
        if (!response.ok) throw new Error("Unreachable");
        health.className = "health online";
        health.lastChild.textContent = "API online";
    } catch {
        health.className = "health offline";
        health.lastChild.textContent = "API offline";
    }
}

checkHealth();

const theme = $("theme");
function applyTheme(mode) {
    document.documentElement.dataset.theme = mode;
    const dark = mode === "dark";
    theme.textContent = dark ? "☀" : "☾";
    theme.title = "Switch to " + (dark ? "light" : "dark") + " mode";
    theme.setAttribute("aria-label", theme.title);
}
applyTheme(localStorage.getItem("monster-theme") || "dark");
theme.onclick = () => {
    applyTheme(document.documentElement.dataset.theme === "dark" ? "light" : "dark");
    localStorage.setItem("monster-theme", document.documentElement.dataset.theme);
};

const reel = $("reel");
if (reel) {
    const toggle = $("reel-toggle");
    const updateToggle = () => {
        toggle.textContent = reel.paused ? "▶" : "Ⅱ";
        toggle.setAttribute("aria-label", reel.paused ? "Play preview" : "Pause preview");
    };
    reel.onerror = () => {
        toggle.disabled = true;
        $("timecode").textContent = "Sample unavailable";
    };
    reel.onplay = reel.onpause = updateToggle;
    reel.ontimeupdate = () => {
        $("timecode").textContent = "00:" + String(Math.floor(reel.currentTime)).padStart(2, "0");
    };
    toggle.onclick = () => reel.paused ? reel.play() : reel.pause();
    if (!matchMedia("(prefers-reduced-motion: reduce)").matches) reel.play().catch(updateToggle);
    else reel.currentTime = 2;
}

// Shared author credit on the home page and both workspaces.
const siteFooter = document.createElement("footer");
siteFooter.className = "site-footer";
siteFooter.innerHTML = `
    <div class="author-credit">
        <a href="https://www.upf.edu/" aria-label="Universitat Pompeu Fabra">
            <img src="upf.jpg" alt="Universitat Pompeu Fabra" width="116" height="40">
        </a>
        <p>Video Coding 2026 <strong>Blanca &amp; Carles</strong></p>
    </div>`;
const filmCredit = document.querySelector(".credit");
if (filmCredit) siteFooter.append(filmCredit);
document.body.append(siteFooter);

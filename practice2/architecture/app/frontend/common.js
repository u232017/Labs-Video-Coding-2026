"use strict";

const $ = (id) => document.getElementById(id);

function formatBytes(bytes) {
    return bytes >= 1024 * 1024
        ? (bytes / (1024 * 1024)).toFixed(2) + " MiB"
        : (bytes / 1024).toFixed(1) + " KiB";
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
    reel.onplay = reel.onpause = updateToggle;
    reel.ontimeupdate = () => {
        $("timecode").textContent = "00:0" + Math.floor(reel.currentTime);
    };
    toggle.onclick = () => reel.paused ? reel.play() : reel.pause();
    if (!matchMedia("(prefers-reduced-motion: reduce)").matches) reel.play().catch(updateToggle);
    else reel.currentTime = 2;
}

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

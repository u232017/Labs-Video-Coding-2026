"use strict";

// Keep results on this device. Stream records refer to server-side HLS assets.
const records = new Promise((resolve, reject) => {
    const request = indexedDB.open("monster-studio", 1);
    request.onupgradeneeded = () => request.result.createObjectStore("results", { keyPath: "id" });
    request.onsuccess = () => resolve(request.result);
    request.onerror = () => reject(request.error);
});

async function historyRequest(method, ...args) {
    const db = await records;
    const transaction = db.transaction("results", method === "getAll" ? "readonly" : "readwrite");
    const request = transaction.objectStore("results")[method](...args);
    return new Promise((resolve, reject) => {
        transaction.oncomplete = () => resolve(request.result);
        transaction.onabort = () => reject(transaction.error);
    });
}

async function remember(record) {
    try {
        await historyRequest("put", record);
        const all = await historyRequest("getAll");
        for (const old of all.slice(0, -5)) await historyRequest("delete", old.id);
        await renderHistory();
    } catch {
        showNote("The result is ready, but browser storage is unavailable or full.");
    }
}

async function renderHistory() {
    const items = (await historyRequest("getAll")).reverse();
    const list = $("history");
    list.replaceChildren();
    list.parentElement.hidden = !items.length;
    for (const item of items) {
        const row = document.createElement("div");
        row.className = "history-row";
        const title = document.createElement("strong");
        title.textContent = item.source.name;
        const info = document.createElement("small");
        info.textContent = [item.type, new Date(item.id).toLocaleString(), item.blob && formatBytes(item.blob.size)]
            .filter(Boolean).join(" · ");
        title.append(info);
        const open = document.createElement("a");
        open.textContent = "Open";
        open.href = (item.path ? "tools.html?category=video&result=" : "practice2.html?result=") + item.id;
        const save = document.createElement("a");
        save.textContent = "Download";
        save.download = item.name;
        if (item.blob) {
            save.href = "#";
            save.onclick = event => {
                event.preventDefault();
                const link = document.createElement("a");
                link.href = URL.createObjectURL(item.blob);
                link.download = item.name;
                link.click();
                setTimeout(() => URL.revokeObjectURL(link.href), 30000);
            };
        } else save.href = item.stream.download_url;
        const remove = document.createElement("button");
        remove.textContent = "Remove";
        remove.title = "Remove from this browser";
        remove.onclick = async () => {
            await historyRequest("delete", item.id);
            await renderHistory();
        };
        row.append(title, open, save, remove);
        list.append(row);
    }
    return items;
}

async function restoreHistory() {
    if ($("tool-form") && requestedCategory !== "video") return;
    const items = await renderHistory();
    const id = Number(new URLSearchParams(location.search).get("result"));
    if (!id) return;
    const record = items.find(item => item.id === id);
    if (record) {
        const files = new DataTransfer();
        files.items.add(record.source);
        input.files = files.files;
        if (record.path) return restoreTool(record);
        selectFile(record.source);
        if (record.type === "HLS" || record.type === "ZIP") {
            form.querySelector('[value="ladder"]').checked = true;
            $("ladder-output").value = record.stream ? "stream" : "zip";
        } else if (record.mode === "effects") {
            form.querySelector('[value="effects"]').checked = true;
            $("color-effect").value = record.effect;
            $("effect-codec").value = record.codec;
        } else {
            form.querySelector('[value="' + record.type + '"]').checked = true;
        }
        updateMode();
        displayResult(record);
        updateProgress("Saved result", 100);
    }
}

document.addEventListener("DOMContentLoaded", () => {
    restoreHistory().catch(() => { /* History is optional in private browsing. */ });
});

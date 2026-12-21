"use strict";

const form = $("conversion-form");
const input = $("video-file");
const player = $("player");
const download = $("download");
const progress = $("progress");
const statusText = $("status");

let sourceFile = null;
let mediaUrl = null;
let hls = null;
let busy = false;
let stage = "idle";
let activeJob = null;

function updateProgress(message, percent = null) {
    statusText.textContent = message;
    if (percent === null) {
        progress.removeAttribute("value");
        $("percentage").textContent = "";
    } else {
        progress.value = percent;
        $("percentage").textContent = Math.round(percent) + "%";
    }
}

function showNote(message = "") {
    $("playback-note").textContent = message;
    $("playback-note").hidden = !message;
}

function selectedMode() {
    return form.querySelector('input[name="mode"]:checked').value;
}

function updateMode() {
    const ladder = selectedMode() === "ladder";
    $("codec-controls").hidden = ladder;
    $("ladder-controls").hidden = !ladder;
    const stream = $("ladder-output").value === "stream";
    $("submit-button").firstChild.textContent = ladder
        ? (stream ? "Create adaptive stream " : "Create MP4 bundle ")
        : "Convert video ";
}

function setBusy(value) {
    busy = value;
    $("cancel").hidden = !value;
    $("cancel").disabled = false;
    $("live-stats").textContent = "";
    document.querySelector(".configuration").setAttribute("aria-busy", String(value));
    for (const control of form.querySelectorAll("input, select")) control.disabled = value;
    $("submit-button").disabled = value || !sourceFile;
}

function resetPlayer() {
    resetStudio();
    if (hls) {
        hls.destroy();
        hls = null;
    }
    player.pause();
    player.removeAttribute("src");
    player.load();
    if (mediaUrl) URL.revokeObjectURL(mediaUrl);
    mediaUrl = null;
    $("quality-panel").hidden = true;
    $("quality-buttons").replaceChildren();
    $("placeholder").hidden = true;
    $("sample").hidden = false;
    player.hidden = false;
    $("player-tools").hidden = false;
    showNote();
}

function clearDownload() {
    download.removeAttribute("href");
    download.removeAttribute("download");
    download.classList.add("disabled");
    download.setAttribute("aria-disabled", "true");
    $("result-name").textContent = "Output file";
    $("result-details").textContent = "Download becomes available once processing finishes.";
    $("result-type").hidden = true;
}

function selectFile(file) {
    if (!file || busy) return;
    $("error").hidden = true;
    if (file.size > 256 * 1024 * 1024) {
        $("error").textContent = "Choose a video smaller than 256 MiB.";
        $("error").hidden = false;
        input.value = "";
        if (sourceFile) {
            const previous = new DataTransfer();
            previous.items.add(sourceFile);
            input.files = previous.files;
        }
        return;
    }
    sourceFile = file;
    $("file-name").textContent = file.name;
    $("file-details").textContent = formatBytes(file.size);
    clearDownload();
    resetPlayer();
    mediaUrl = URL.createObjectURL(file);
    player.src = mediaUrl;
    $("player-subtitle").textContent = "Source preview";
    updateProgress("Ready to encode", 0);
    $("elapsed").textContent = "00:00";
    $("submit-button").disabled = false;
}

input.addEventListener("change", () => selectFile(input.files[0]));
const dropZone = $("drop-zone");
dropZone.addEventListener("dragover", (event) => {
    event.preventDefault();
    if (!busy) dropZone.classList.add("dragging");
});
dropZone.addEventListener("dragleave", () => dropZone.classList.remove("dragging"));
dropZone.addEventListener("drop", (event) => {
    event.preventDefault();
    dropZone.classList.remove("dragging");
    if (!busy && event.dataTransfer.files.length) {
        const selection = new DataTransfer();
        selection.items.add(event.dataTransfer.files[0]);
        input.files = selection.files;
        selectFile(input.files[0]);
    }
});
form.addEventListener("change", (event) => {
    if (event.target.name === "mode" || event.target.id === "ladder-output") updateMode();
});

function enableDownload(url, filename, details) {
    download.href = url;
    download.download = filename;
    download.classList.remove("disabled");
    download.setAttribute("aria-disabled", "false");
    $("result-name").textContent = filename;
    $("result-details").textContent = details;
}

function markQuality(index) {
    for (const button of $("quality-buttons").children) {
        button.setAttribute("aria-pressed", String(Number(button.dataset.level) === index));
    }
}

function addQualityButton(label, index) {
    const button = document.createElement("button");
    button.type = "button";
    button.textContent = label;
    button.dataset.level = index;
    button.setAttribute("aria-pressed", "false");
    button.addEventListener("click", () => {
        if (!hls) return;
        hls.currentLevel = index;
        markQuality(index);
        player.play().catch(() => {});
    });
    $("quality-buttons").append(button);
}

function showPlaybackDimensions() {
    if (player.videoWidth) {
        $("playing-at").textContent = "Playing at " + player.videoWidth + " × " + player.videoHeight;
    }
}

player.addEventListener("resize", showPlaybackDimensions);
player.addEventListener("loadedmetadata", showPlaybackDimensions);
player.addEventListener("error", () => {
    if (player.getAttribute("src")) {
        showNote("This browser cannot play this video. You can still process the source or download the result.");
    }
});

function playCodecResult(blob, filename, codec) {
    resetPlayer();
    mediaUrl = URL.createObjectURL(blob);
    player.src = mediaUrl;
    $("player-subtitle").textContent = "Converted video";
    $("result-type").textContent = codec;
    $("result-type").hidden = false;
    enableDownload(mediaUrl, filename, formatBytes(blob.size));
    player.play().catch(() => {});
}

function playLadderResult(result) {
    resetPlayer();
    $("player-subtitle").textContent = "Adaptive HLS stream";
    $("result-type").textContent = "HLS";
    $("result-type").hidden = false;
    enableDownload(result.download_url, "encoding-ladder.zip", "Four H.264 MP4 renditions");
    $("quality-panel").hidden = false;
    $("playing-at").textContent = "Loading stream…";

    // hls.js 1.6.13 is also used by the Exercise 5 player.
    // https://github.com/video-dev/hls.js
    if (window.Hls && Hls.isSupported()) {
        hls = new Hls({ startLevel: 0 });
        hls.on(Hls.Events.MANIFEST_PARSED, (_, data) => {
            addQualityButton("Auto", -1);
            data.levels.forEach((level, index) => addQualityButton(level.height + "p", index));
            markQuality(-1);
            player.play().catch(() => {});
        });
        hls.on(Hls.Events.LEVEL_SWITCHED, showPlaybackDimensions);
        hls.on(Hls.Events.ERROR, (_, data) => {
            if (data.fatal) showNote("Stream playback failed: " + data.details + ". The MP4 bundle is available to download.");
        });
        hls.loadSource(result.playlist_url);
        hls.attachMedia(player);
    } else if (player.canPlayType("application/vnd.apple.mpegurl")) {
        player.src = result.playlist_url;
        showNote("The browser is managing streaming quality automatically.");
        player.play().catch(() => {});
    } else {
        showNote("HLS playback is unavailable in this browser. Download the MP4 bundle to play the renditions separately.");
    }
}

function showBundleResult(blob) {
    resetPlayer();
    player.hidden = true;
    $("player-tools").hidden = true;
    $("placeholder").hidden = false;
    $("sample").hidden = true;
    $("placeholder").querySelector("strong").textContent = "MP4 bundle ready";
    $("placeholder").querySelector("span").textContent = "Download the ZIP to play individual renditions.";
    mediaUrl = URL.createObjectURL(blob);
    $("player-subtitle").textContent = "Encoding ladder";
    $("result-type").textContent = "ZIP";
    $("result-type").hidden = false;
    enableDownload(mediaUrl, "encoding-ladder.zip", "Four H.264 MP4 renditions · " + formatBytes(blob.size));
}

function uploadVideo(url, file, progressId, mode) {
    return new Promise((resolve, reject) => {
        const xhr = new XMLHttpRequest();
        xhr.open("POST", url);
        xhr.responseType = "blob";
        activeJob.xhr = xhr;
        xhr.onabort = () => reject(new DOMException("Cancelled", "AbortError"));
        if (mode === "codec" && $("score").checked) xhr.setRequestHeader("X-Measure-VMAF", "true");
        xhr.setRequestHeader("X-Progress-Id", progressId);
        xhr.upload.onprogress = (event) => {
            stage = "upload";
            updateProgress("Uploading video", event.lengthComputable ? 100 * event.loaded / event.total : null);
        };
        xhr.upload.onload = () => {
            stage = "encode";
            updateProgress(mode === "ladder" ? "Encoding four renditions" : "Encoding video");
        };
        xhr.onprogress = (event) => {
            stage = "download";
            updateProgress("Receiving result", event.lengthComputable ? 100 * event.loaded / event.total : null);
        };
        xhr.onerror = () => reject(new Error("Could not reach the API. Check that the Practice 2 stack is running."));
        xhr.onload = async () => {
            if (xhr.status >= 200 && xhr.status < 300) {
                resolve({ blob: xhr.response, metrics: JSON.parse(xhr.getResponseHeader("X-Video-Metrics") || "{}"), disposition: xhr.getResponseHeader("Content-Disposition") || "" });
                return;
            }
            let detail = "HTTP " + xhr.status;
            try {
                const error = JSON.parse(await xhr.response.text());
                if (typeof error.detail === "string") detail = error.detail;
            } catch {
                // The server might have returned a non-JSON error.
            }
            reject(new Error(detail));
        };
        const data = new FormData();
        data.append("video", file, file.name);
        xhr.send(data);
    });
}

async function pollProgress(progressId, mode) {
    if (stage !== "encode") return;
    try {
        const response = await fetch("/video/progress/" + progressId, { cache: "no-store" });
        if (!response.ok) return;
        const data = await response.json();
        if (stage !== "encode" || activeJob?.id !== progressId) return;
        const stats = [];
        if (data.frame > 0) stats.push(data.frame + " frames");
        if (data.speed && data.frame > 0) stats.push(data.speed + "× speed");
        if (data.frame > 0 && data.eta != null && !data.finalizing) stats.push("~" + data.eta + " s left");
        $("live-stats").textContent = stats.join(" · ");
        if (data.stage === "quality") {
            $("live-stats").textContent = "";
            updateProgress("Measuring VMAF");
        } else if (data.finalizing) {
            updateProgress(mode === "ladder" ? "Packaging renditions" : "Finalizing video", 100);
        } else {
            updateProgress(mode === "ladder" ? "Encoding four renditions" : "Encoding video", data.percent);
        }
    } catch {
        // The upload request determines success or failure.
    }
}

$("cancel").onclick = async () => {
    const job = activeJob;
    if (!job) return;
    $("cancel").disabled = true;
    if (stage === "upload" || stage === "download") {
        job.xhr.abort();
        return;
    }
    try {
        // The server registers the ID after parsing the upload and probing duration.
        for (let attempt = 0; attempt < 20 && activeJob === job; attempt++) {
            const res = await fetch("/video/progress/" + job.id, {method: "DELETE"});
            if (res.ok) {
                job.cancelled = true;
                return;
            }
            if (res.status !== 404) break;
            await new Promise(resolve => setTimeout(resolve, 250));
        }
    } catch {
        // Keep the conversion active if the cancellation request fails.
    } finally {
        if (activeJob === job && !job.cancelled) {
            $("cancel").disabled = false;
            showNote("Cancellation is unavailable at this stage. Try again shortly.");
        }
    }
};

form.addEventListener("submit", async (event) => {
    event.preventDefault();
    if (busy || !sourceFile) return;

    const mode = selectedMode();
    const codec = form.querySelector('input[name="codec"]:checked').value;
    const stream = $("ladder-output").value === "stream";
    const url = mode === "ladder"
        ? (stream ? "/video/encoding-ladder/stream" : "/video/encoding-ladder")
        : "/video/codec-convert?codec=" + encodeURIComponent(codec);
    const progressId = crypto.randomUUID();
    activeJob = {id: progressId};
    const started = performance.now();
    $("elapsed").textContent = "00:00";
    selectFile(sourceFile);
    setBusy(true);
    stage = "upload";
    updateProgress("Uploading video", 0);
    const elapsedTimer = setInterval(() => {
        const seconds = Math.floor((performance.now() - started) / 1000);
        $("elapsed").textContent = String(Math.floor(seconds / 60)).padStart(2, "0") + ":" + String(seconds % 60).padStart(2, "0");
    }, 250);
    const progressTimer = setInterval(() => pollProgress(progressId, mode), 600);

    try {
        const response = await uploadVideo(url, sourceFile, progressId, mode);
        const isStream = mode === "ladder" && stream;
        const record = {
            id: Date.now(), source: sourceFile, metrics: response.metrics,
            name: response.disposition.match(/filename="([^"]+)"/)?.[1] || "encoding-ladder.zip",
            type: mode === "codec" ? codec : isStream ? "HLS" : "ZIP",
            stream: isStream ? JSON.parse(await response.blob.text()) : null,
            blob: isStream ? null : response.blob,
        };
        displayResult(record);
        if ($("remember").checked) remember(record);
        updateProgress("Complete", 100);
    } catch (error) {
        if (error.name === "AbortError" || activeJob.cancelled || error.message === "Conversion cancelled") {
            updateProgress("Cancelled", 0);
            return;
        }
        updateProgress("Conversion failed", 0);
        $("error").textContent = error.message;
        $("error").hidden = false;
    } finally {
        activeJob = null;
        stage = "idle";
        clearInterval(elapsedTimer);
        clearInterval(progressTimer);
        setBusy(false);
    }
});

updateMode();
document.addEventListener("DOMContentLoaded", () => { if (!sourceFile && input.files.length) selectFile(input.files[0]); });

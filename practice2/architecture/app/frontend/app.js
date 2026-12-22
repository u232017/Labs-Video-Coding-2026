"use strict";

const form = $("conversion-form");
const input = $("video-file");
const download = $("download");
let sourceFile = null;
let mediaUrl = null;
let busy = false;

function selectedMode() {
    return form.querySelector('input[name="mode"]:checked').value;
}

function selectedCodec() {
    const codec = form.elements.codec.value;
    return codec === "AV1" && $("speedrun").checked ? "AV1 Speedrun" : codec;
}

function updateMode() {
    const speedrun = selectedCodec() === "AV1 Speedrun";
    $("av1-format").textContent = speedrun ? "MP4 · AAC" : "WebM · Opus";
    const mode = selectedMode();
    const ladder = mode === "ladder";
    $("codec-controls").hidden = mode !== "codec";
    $("effect-controls").hidden = mode !== "effects";
    $("ladder-controls").hidden = !ladder;
    const stream = $("ladder-output").value === "stream";
    $("submit-button").firstChild.textContent = ladder
        ? (stream ? "Create adaptive stream " : "Create MP4 bundle ")
        : mode === "effects" ? "Apply color effect "
            : speedrun ? "Run AV1 Speedrun " : "Convert video ";
}

function setBusy(value) {
    busy = value;
    $("sample").disabled = value;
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
let standardScore = $("score").checked;
form.addEventListener("change", (event) => {
    if (event.target.id === "score" && selectedCodec() !== "AV1 Speedrun") {
        standardScore = event.target.checked;
    }
    if (event.target.name === "codec" || event.target.id === "speedrun") {
        if (event.target.name === "codec") $("speedrun").checked = false;
        $("score").checked = selectedCodec() === "AV1 Speedrun" || standardScore;
        updateMode();
    }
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
    $("placeholder").querySelector("strong").textContent = "MP4 bundle ready";
    $("placeholder").querySelector("span").textContent = "Download the ZIP to play individual renditions.";
    mediaUrl = URL.createObjectURL(blob);
    $("player-subtitle").textContent = "Encoding ladder";
    $("result-type").textContent = "ZIP";
    $("result-type").hidden = false;
    enableDownload(mediaUrl, "encoding-ladder.zip", "Four H.264 MP4 renditions · " + formatBytes(blob.size));
}

form.addEventListener("submit", async (event) => {
    event.preventDefault();
    if (busy || !sourceFile) return;

    const mode = selectedMode();
    const stream = $("ladder-output").value === "stream";
    const codec = mode === "effects" ? $("effect-codec").value : selectedCodec();
    const effect = $("color-effect").value;
    const url = mode === "ladder"
        ? (stream ? "/video/encoding-ladder/stream" : "/video/encoding-ladder")
        : mode === "effects"
            ? "/video/color-effects?codec=" + encodeURIComponent(codec) + "&effect=" + encodeURIComponent(effect)
            : "/video/codec-convert?codec=" + encodeURIComponent(codec);
    selectFile(sourceFile);
    setBusy(true);
    try {
        const response = await requestVideo(url, sourceFile, mode);
        const isStream = mode === "ladder" && stream;
        const record = {
            id: Date.now(), source: sourceFile, metrics: response.metrics,
            name: response.disposition.match(/filename="([^"]+)"/)?.[1] || "encoding-ladder.zip",
            type: mode === "codec" ? codec
                : mode === "effects" ? $("color-effect").selectedOptions[0].textContent + " · " + codec
                    : isStream ? "HLS" : "ZIP",
            mode: mode === "effects" ? "effects" : undefined,
            effect: mode === "effects" ? effect : undefined,
            codec: mode === "effects" ? codec : undefined,
            stream: isStream ? JSON.parse(await response.blob.text()) : null,
            blob: isStream ? null : response.blob,
        };
        displayResult(record);
        if ($("remember").checked) remember(record);
        updateProgress("Complete", 100);
    } catch (error) {
        if (error.name === "AbortError") {
            updateProgress("Cancelled", 0);
            return;
        }
        updateProgress("Conversion failed", 0);
        $("error").textContent = error.message;
        $("error").hidden = false;
    } finally {
        setBusy(false);
    }
});

updateMode();
document.addEventListener("DOMContentLoaded", () => { if (!sourceFile && input.files.length) selectFile(input.files[0]); });

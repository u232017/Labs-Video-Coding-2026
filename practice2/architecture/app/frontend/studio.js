"use strict";

const original = $("original");
const wipe = $("wipe");
const stageBox = document.querySelector(".video-stage");
const split = wipe.querySelector("input");
const localUrls = [];
let displayed = null;

function localMedia(blob) {
    const url = URL.createObjectURL(blob);
    localUrls.push(url);
    return url;
}

function clearResults() {
    displayed = null;
    original.pause();
    original.removeAttribute("src");
    original.load();
    setComparison(false);
    $("settings").setAttribute("aria-expanded", "false");
    $("stats").setAttribute("aria-expanded", "false");
    for (const id of ["compare", "settings", "technical", "metrics", "renditions", "quality-panel"]) {
        $(id).hidden = true;
    }
    $("metrics").replaceChildren();
    $("renditions").replaceChildren();
    for (const url of localUrls.splice(0)) URL.revokeObjectURL(url);
}

function resetStudio() {
    clearResults();
    $("speed").value = "1";
    player.playbackRate = 1;
}

async function loadSample() {
    if (busy) return;
    const previous = input.files[0];
    $("sample").disabled = true;
    $("sample").textContent = "Loading 20 s sample…";
    try {
        const response = await fetch("/video/sample");
        if (!response.ok) throw new Error();
        const file = new File([await response.blob()], "BBB_1080p60_20s.mp4", {type:"video/mp4"});
        if (busy || input.files[0] !== previous) return;
        const files = new DataTransfer();
        files.items.add(file);
        input.files = files.files;
        selectFile(file);
    } catch {
        $("error").textContent = "Sample unavailable. Add BBB_1080p60_20s.mp4 to practice2/bbb_mp4 or choose a video.";
        $("error").hidden = false;
    } finally {
        $("sample").disabled = busy;
        $("sample").textContent = "Use Big Buck Bunny · 20 s";
    }
}
$("sample").onclick = loadSample;
document.addEventListener("DOMContentLoaded", () => {
    const videoPage = $("conversion-form") || new URLSearchParams(location.search).get("category") === "video";
    if (videoPage && !input.files.length && !new URLSearchParams(location.search).has("result")) loadSample();
});

function syncOriginal(force = false) {
    if (original.hidden || original.readyState === 0) return;
    if (force || Math.abs(original.currentTime - player.currentTime) > 0.08) {
        original.currentTime = player.currentTime;
    }
    original.playbackRate = player.playbackRate;
    if (!player.paused && !player.seeking && player.readyState >= 3 && original.paused) {
        original.play().catch(() => {});
    }
}

split.oninput = () => stageBox.style.setProperty("--split", split.value + "%");
const seek = $("compare-time");
function comparisonIcon(id, alternate, label) {
    const button = $(id);
    button.classList.toggle("alternate", alternate);
    button.title = label;
    button.setAttribute("aria-label", label);
}
document.addEventListener("fullscreenchange", updateComparison);
function updateComparison() {
    comparisonIcon("compare-play", !player.paused, player.paused ? "Play" : "Pause");
    comparisonIcon("compare-sound", player.muted, player.muted ? "Unmute" : "Mute");
    const expanded = document.fullscreenElement === stageBox;
    comparisonIcon("compare-expand", expanded, expanded ? "Exit fullscreen" : "Fullscreen comparison");
    seek.max = Number.isFinite(player.duration) ? player.duration : 0;
    seek.value = player.currentTime;
}
for (const event of ["play", "pause", "durationchange", "timeupdate", "volumechange"]) {
    player.addEventListener(event, updateComparison);
}
seek.oninput = () => player.currentTime = Number(seek.value);
$("compare-sound").onclick = () => player.muted = !player.muted;
$("compare-play").onclick = () => player.paused ? player.play() : player.pause();
player.addEventListener("click", () => {
    if (!wipe.hidden) $("compare-play").click();
});
$("compare").onclick = () => setComparison(original.hidden);
function setComparison(enabled) {
    player.controls = !enabled;
    original.hidden = wipe.hidden = $("compare-controls").hidden = !enabled;
    updateComparison();
    $("compare").setAttribute("aria-pressed", String(enabled));
    if (enabled) {
        if (!original.hasAttribute("src")) original.src = localMedia(displayed.source);
        syncOriginal(true);
    } else original.pause();
}
original.onloadedmetadata = () => syncOriginal(true);
original.onerror = () => {
    if (!original.hasAttribute("src")) return;
    setComparison(false);
    $("compare").hidden = true;
    showNote("This browser cannot decode the original for comparison.");
};
for (const event of ["playing","ratechange","seeked","timeupdate"]) {
    player.addEventListener(event, () => syncOriginal(event === "seeked"));
}
for (const event of ["pause","waiting","seeking"]) {
    player.addEventListener(event, () => {
        original.pause();
        if (event === "pause") syncOriginal(true);
    });
}

$("speed").onchange = () => player.playbackRate = Number($("speed").value);
$("expand").onclick = () => document.fullscreenElement ? document.exitFullscreen() : stageBox.requestFullscreen();
$("compare-expand").onclick = $("expand").onclick;
$("compare-expand").hidden = $("expand").hidden = !document.fullscreenEnabled;
function togglePanel(button, panel) {
    $(panel).hidden = !$(panel).hidden;
    $(button).setAttribute("aria-expanded", String(!$(panel).hidden));
}
$("settings").onclick = () => togglePanel("settings","quality-panel");
$("stats").onclick = () => {
    togglePanel("stats","technical");
    showStats();
};
function showStats() {
    if ($("technical").hidden) return;
    const quality = player.getVideoPlaybackQuality?.();
    const parts = [player.videoWidth + " × " + player.videoHeight];
    if (quality) parts.push(quality.droppedVideoFrames + " dropped / " + quality.totalVideoFrames + " frames");
    for (let i=0; i<player.buffered.length; i++) {
        if (player.buffered.start(i) <= player.currentTime && player.buffered.end(i) >= player.currentTime) {
            parts.push((player.buffered.end(i)-player.currentTime).toFixed(1) + " s buffered");
        }
    }
    if (hls && Number.isFinite(hls.bandwidthEstimate)) parts.push((hls.bandwidthEstimate/1e6).toFixed(1)+" Mb/s estimated");
    $("technical").textContent = parts.join(" · ");
}
player.addEventListener("timeupdate", showStats);

function metric(label, value, score) {
    const field = document.createElement("span");
    field.textContent = label;
    const number = document.createElement("strong");
    number.textContent = value;
    if (score != null) {
        number.className = "ring";
        number.style.setProperty("--score", score+"%");
    }
    field.append(number);
    $("metrics").append(field);
}

function showMetrics(record) {
    const {blob,source,metrics} = record;
    $("metrics").hidden = false;
    const saving = (1-blob.size/source.size)*100;
    metric("Source", formatBytes(source.size));
    metric("Output", formatBytes(blob.size));
    metric(saving >= 0 ? "Saved" : "Larger by", Math.abs(saving).toFixed(1)+"%");
    const practice = Boolean($("conversion-form"));
    const resizing = record.path === "/video/resolution";
    if (metrics.width && (practice || resizing)) {
        metric("Resolution", metrics.width+" × "+metrics.height);
    }
    if (practice && metrics.width) {
        metric("Frame rate", metrics.fps ? metrics.fps.toFixed(2)+" fps" : "Unavailable");
    }
    if (metrics.width && (practice || resizing)) {
        metric("Video bitrate", metrics.bitrate ? Math.round(metrics.bitrate/1000).toLocaleString("en-US")+" kb/s" : "Unavailable");
    }
    if (Number.isFinite(metrics.seconds)) {
        metric("Encode time", metrics.seconds.toFixed(record.type === "AV1 Speedrun" ? 3 : 2)+" s");
    }
    if (practice && "vmaf" in metrics) metric("VMAF", metrics.vmaf ?? "Unavailable", metrics.vmaf);
}

// The backend uses ZIP_STORED with local sizes. Slice the MP4s without
// decompressing or copying the entire bundle into JavaScript memory.
async function bundleVideos(blob) {
    const files = new Map();
    let offset = 0;
    while (offset + 30 <= blob.size && files.size < 4) {
        const view = new DataView(await blob.slice(offset,offset+30).arrayBuffer());
        if (view.getUint32(0,true) !== 0x04034b50 || view.getUint16(8,true) !== 0) break;
        const size = view.getUint32(18,true);
        const length = view.getUint16(26,true);
        const name = await blob.slice(offset+30,offset+30+length).text();
        offset += 30+length+view.getUint16(28,true);
        if (!size || offset+size > blob.size) break;
        files.set(name,blob.slice(offset,offset+size,"video/mp4"));
        offset += size;
    }
    return files;
}

async function showRenditions(record) {
    const files = record.stream ? null : await bundleVideos(record.blob);
    if (displayed !== record) return;
    const list = $("renditions");
    list.hidden = false;
    for (const [height, rate] of [[1080,5000],[720,2800],[480,1400],[360,700]]) {
        const name = height+"p.mp4";
        if (files && !files.has(name)) continue;
        const url = files ? localMedia(files.get(name)) : new URL(name, location.origin+record.stream.playlist_url).href;
        const row = document.createElement("div");
        row.className = "level";
        const preview = document.createElement("button");
        preview.className = "secondary";
        preview.textContent = height+"p";
        preview.title = "Play "+height+"p";
        preview.onclick = () => {
            if (hls) {
                const index = hls.levels.findIndex(level => level.height === height);
                if (index >= 0) $("quality-buttons").querySelector('[data-level="'+index+'"]')?.click();
                return;
            }
            player.hidden = $("player-tools").hidden = false;
            $("placeholder").hidden = true;
            player.src = url;
            $("player-subtitle").textContent = "Preview · "+height+"p";
            player.play().catch(()=>{});
        };
        const bar = document.createElement("meter");
        bar.max = 5000;
        bar.value = rate;
        bar.setAttribute("aria-label", height+"p target bitrate");
        const save = document.createElement("a");
        save.href = url;
        save.download = name;
        save.textContent = "MP4 ↓";
        save.setAttribute("aria-label","Download "+height+"p");
        row.append(preview,bar,rate.toLocaleString("en-US")+" kb/s",save);
        list.append(row);
    }
}

function displayResult(record) {
    if (record.stream) {
        playLadderResult(record.stream);
        $("settings").hidden = false;
        $("settings").setAttribute("aria-expanded","true");
    } else if (record.type === "ZIP") {
        showBundleResult(record.blob);
    } else {
        playCodecResult(record.blob,record.name,record.label || record.type);
        showMetrics(record);
    }
    displayed = record;
    if (record.stream || record.type === "ZIP") showRenditions(record).catch(() => showNote("Download the bundle to view the files."));
}

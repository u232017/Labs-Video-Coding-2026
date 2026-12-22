"use strict";

// Both video workspaces use the same controls, progress events and cancellation.
$("video-panel").innerHTML = `
<div class="video-stage">
    <div id="placeholder" class="placeholder">
        <img src="monster.svg" width="58" height="58" alt="">
        <strong>No video loaded</strong>
        <span>Choose a source or try the sample clip.</span>
    </div>
    <video id="player" controls playsinline preload="metadata" hidden></video>
    <video id="original" muted playsinline hidden></video>
    <div id="wipe" hidden>
        <span>Original</span><span>Encoded</span><i aria-hidden="true"></i>
        <input type="range" min="0" max="100" value="50" aria-label="Comparison split, original on left, encoded on right">
    </div>
    <div id="compare-controls" hidden>
        <button type="button" id="compare-play" aria-label="Play"><svg aria-hidden="true" width="21" height="21" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M7 4v16l13-8Z"/></svg><svg aria-hidden="true" width="21" height="21" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M8 5v14m8-14v14"/></svg></button>
        <input id="compare-time" type="range" min="0" max="0" step="any" value="0" aria-label="Seek video">
        <button type="button" id="compare-sound" aria-label="Mute"><svg aria-hidden="true" width="21" height="21" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M3 9h4l5-4v14l-5-4H3ZM16 9q3 3 0 6m3-9q6 6 0 12"/></svg><svg aria-hidden="true" width="21" height="21" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M3 9h4l5-4v14l-5-4H3ZM16 10l5 5m0-5-5 5"/></svg></button>
        <button type="button" id="compare-expand" aria-label="Fullscreen comparison"><svg aria-hidden="true" width="21" height="21" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M3 9V4h5m8 0h5v5m0 6v5h-5m-8 0H3v-5"/></svg><svg aria-hidden="true" width="21" height="21" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M8 4v5H3m18 0h-5V4m0 16v-5h5M3 15h5v5"/></svg></button>
    </div>
</div>
<div class="player-tools" hidden id="player-tools">
    <button id="compare" class="secondary" aria-pressed="false" hidden>Compare</button>
    <button id="settings" class="secondary" aria-expanded="false" hidden>⚙ Quality</button>
    <label>Speed <select id="speed" aria-label="Playback speed"><option>0.5</option><option selected>1</option><option>1.5</option><option>2</option></select>×</label>
    <button id="stats" class="secondary" aria-expanded="false">Stats</button>
    <button id="expand" class="secondary" aria-label="Fullscreen">⛶</button>
</div>
<p id="technical" hidden></p>
<div id="quality-panel" class="quality-panel" hidden>
    <div>
        <h3>Playback quality</h3>
        <p id="playing-at" aria-live="polite">Waiting for stream…</p>
    </div>
    <div id="quality-buttons" class="quality-buttons" aria-label="HLS quality"></div>
</div>
<p id="playback-note" class="playback-note" role="status" hidden></p>
<div id="metrics" hidden></div>
<div id="renditions" hidden></div>

`;
const player = $("player");

const progress = $("progress");
const statusText = $("status");
let hls = null;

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
            updateProgress("Uploading video", event.lengthComputable ? 5 * event.loaded / event.total : null);
        };
        xhr.upload.onload = () => {
            stage = "encode";
            if (mode === "inspect") {
                $("cancel").hidden = true;
                updateProgress("Reading video data");
            } else updateProgress(mode === "ladder" ? "Encoding four renditions" : "Preparing video", 5);
        };
        xhr.onprogress = (event) => {
            stage = "download";
            $("live-stats").textContent = "";
            updateProgress("Receiving result", event.lengthComputable ? 95 + 4 * event.loaded / event.total : 95);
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
    if (stage !== "encode" || mode === "inspect") return;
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
            updateProgress("Measuring VMAF", 95);
        } else if (data.finalizing) {
            updateProgress(mode === "ladder" ? "Packaging renditions" : "Finalizing video", 95);
        } else {
            const label = data.stage === "motion" ? "Analyzing motion" :
                mode === "ladder" ? "Encoding four renditions" : "Encoding video";
            // Reserve 5% at either end for upload and delivery. A partial progress
            // line or a late poll must not rewind the bar.
            const processed = 5 + (data.percent ?? 0) * 0.9;
            updateProgress(label, Math.max(progress.value, processed));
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

async function requestVideo(url, file, mode) {
    const progressId = crypto.randomUUID();
    activeJob = {id: progressId};
    const started = performance.now();
    $("elapsed").textContent = "00:00";
    $("cancel").hidden = false;
    $("cancel").disabled = false;
    stage = "upload";
    updateProgress("Uploading video", 0);
    const elapsedTimer = setInterval(() => {
        const seconds = Math.floor((performance.now() - started) / 1000);
        $("elapsed").textContent = String(Math.floor(seconds / 60)).padStart(2, "0") + ":" + String(seconds % 60).padStart(2, "0");
    }, 250);
    const progressTimer = setInterval(() => pollProgress(progressId, mode), 600);

    try {
        return await uploadVideo(url, file, progressId, mode);
    } catch (error) {
        if (activeJob.cancelled || error.message === "Conversion cancelled") {
            throw new DOMException("Cancelled", "AbortError");
        }
        throw error;
    } finally {
        activeJob = null;
        stage = "idle";
        $("cancel").hidden = true;
        $("live-stats").textContent = "";
        clearInterval(elapsedTimer);
        clearInterval(progressTimer);
    }
}

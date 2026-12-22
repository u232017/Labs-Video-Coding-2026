"use strict";

const sampling = {
    name: "sampling", label: "Chroma subsampling", choices: ["4:4:4", "4:2:2", "4:2:0"],
    value: "4:2:0",
};

const categories = {
    color: {
        title: "Color",
        description: "Convert color component values using the Practice 1 API.",
        tools: [
            {
                path: "/color/rgb-to-yuv", title: "RGB to YUV", exercise: "Practice 1 · Exercise 4",
                description: "Enter the red, green and blue components to obtain Y, U and V.",
                fields: [
                    { name: "r", label: "Red (R)", type: "number", value: 255, step: "any", required: true },
                    { name: "g", label: "Green (G)", type: "number", value: 0, step: "any", required: true },
                    { name: "b", label: "Blue (B)", type: "number", value: 0, step: "any", required: true },
                ],
                jsonBody: true, filename: "rgb-to-yuv.json",
            },
        ],
    },
    images: {
        title: "Images",
        description: "Apply color effects, resize images, change sampling and compare image compression.",
        tools: [
            {
                path: "/image/color-effects", title: "Image color effects", exercise: "Practice 2",
                description: "Apply an original, sepia, black-and-white or negative effect to the uploaded image.",
                upload: "image", filename: "color-effect.png",
                fields: [{ name: "effect", label: "Color effect", choices: ["original", "sepia", "black-and-white", "negative"], value: "original" }],
            },
            {
                path: "/image/resize", title: "Resize image", exercise: "Practice 1 · Exercise 4",
                description: "Reduce the image dimensions by a selected factor.",
                upload: "image", filename: "resized.jpg",
                fields: [
                    { name: "factor", label: "Resizing factor", choices: ["2", "4", "8"], value: "2" },
                    { name: "algorithm", label: "Scaling algorithm", choices: [
                        ["", "Default"], "bilinear", "bicubic", "lanczos", "neighbor",
                    ], value: "" },
                ],
            },
            {
                path: "/image/chroma", title: "Image chroma subsampling", exercise: "Practice 1 · Exercise 4",
                description: "Convert the image to JPEG using the selected chroma format.",
                upload: "image", filename: "chroma.jpg", fields: [sampling],
            },
            {
                path: "/image/compare-codecs", title: "JPEG vs JPEG 2000", exercise: "Practice 1 · Exercise 6",
                description: "Compare encoded sizes, PSNR and SSIM against the same byte budget.",
                upload: "image", filename: "codec-comparison.json",
                fields: [{ name: "target_size_bytes", label: "Target size (bytes)", type: "number", min: 1, value: 10000, required: true }],
            },
        ],
    },
    jpeg: {
        title: "JPEG",
        description: "Inspect the mini-JPEG encoder from Practice 1.",
        tools: [
            {
                path: "/jpeg/encode", title: "Mini-JPEG", exercise: "Practice 1 · Exercise 4",
                description: "Estimate compressed size and grayscale PSNR. A null PSNR means exact reconstruction.",
                upload: "image", filename: "mini-jpeg.json",
                fields: [{ name: "quality", label: "Quality", type: "number", min: 1, max: 100, value: 50, required: true }],
            },
        ],
    },
    video: {
        title: "Video",
        description: "Explore video processing and inspection from Seminar 2.",
        tools: [
            {
                path: "/video/resolution", title: "Video resolution", exercise: "Seminar 2 · Exercise 2",
                description: "Resize a video and optionally apply a color effect or target a specified bitrate.",
                upload: "video", filename: "resized.mp4",
                fields: [
                    { name: "resolution", label: "Resolution", choices: ["160x90", "320x180", "426x240", "640x360", "854x480", "1280x720", "1920x1080", "2560x1440", "3840x2160"], value: "640x360" },
                    { name: "effect", label: "Color effect", choices: ["original", "sepia", "black-and-white", "negative"], value: "original" },
                    { name: "bitrate", label: "Target bitrate (kb/s)", type: "number", min: 1, max: 100000, hint: "Leave blank for automatic quality." },
                ],
            },
            {
                path: "/video/chroma", title: "Video chroma subsampling", exercise: "Seminar 2 · Exercise 3",
                description: "Re-encode the video with the selected chroma format.",
                upload: "video", filename: "chroma.mp4", fields: [sampling],
            },
            {
                path: "/video/metadata", title: "Video metadata", exercise: "Seminar 2 · Exercise 4",
                description: "Read codec, frame rate, dimensions, bitrates and duration using FFprobe.",
                upload: "video", filename: "metadata.json",
            },
            {
                path: "/video/audio-tracks", title: "Three audio tracks", exercise: "Seminar 2 · Exercise 5",
                description: "Package a 20-second clip with AAC mono, MP3 stereo and AC-3. Use a source with audio and at least 20 seconds of video.",
                upload: "video", filename: "video_20s.zip",
            },
            {
                path: "/video/tracks", title: "MP4 tracks", exercise: "Seminar 2 · Exercise 6",
                description: "Count the video's tracks and inspect their types and codecs.",
                upload: "video", filename: "tracks.json",
            },
            {
                path: "/video/motion-vectors", title: "Motion vectors", exercise: "Seminar 2 · Exercise 7",
                description: "Upload H.264 footage to visualize macroblocks and optical flow. Yellow arrows show scene motion and cyan arrows show local motion.",
                upload: "video", filename: "motion_vectors.mp4",
            },
            {
                path: "/video/yuv-histogram", title: "YUV histogram", exercise: "Seminar 2 · Exercise 8",
                description: "Render an MP4 with side-by-side Y, U and V histograms.",
                upload: "video", filename: "yuv_histogram.mp4",
            },
            {
                path: "/video/gop", title: "GOP inspection", exercise: "Seminar 2 · Exercise 9",
                description: "Inspect frame types and sizes. Supplying either parameter re-encodes the video with H.264 before inspecting it.",
                upload: "video", filename: "gop.json",
                fields: [
                    { name: "g", label: "Maximum GOP length (frames)", type: "number", min: 1, max: 2147483647, hint: "Encoding default: 48." },
                    { name: "bf", label: "Maximum consecutive B-frames", type: "number", min: 0, max: 16, hint: "Encoding default: 3." },
                ],
            },
        ],
    },
};

const requestedCategory = new URLSearchParams(location.search).get("category");
const category = Object.hasOwn(categories, requestedCategory) ? categories[requestedCategory] : categories.color;
const form = $("tool-form");
const input = $("tool-file");
const download = $("download");
const result = $("result-content");
const toolList = $("tool-list");
let tool = category.tools[0];
let source = null;
let mediaUrl = null;
let busy = false;

function showStatus(message, percent) {
    updateProgress(message, percent);
}

function showError(message = "") {
    $("error").textContent = message;
    $("error").hidden = !message;
}

function resetResult() {
    resetStudio();
    player.pause();
    player.removeAttribute("src");
    player.load();
    $("video-panel").hidden = true;
    result.replaceChildren();
    if (mediaUrl) URL.revokeObjectURL(mediaUrl);
    mediaUrl = null;
    download.removeAttribute("href");
    download.removeAttribute("download");
    download.classList.add("disabled");
    download.setAttribute("aria-disabled", "true");
    $("result-type").hidden = true;
    $("playback-note").hidden = true;
    $("result-name").textContent = "Output file";
    $("result-details").textContent = "Download becomes available once processing finishes.";
    $("result-subtitle").textContent = "Run the selected exercise to see its output.";
}

function showEmpty(message) {
    const placeholder = document.createElement("div");
    placeholder.className = "empty-result";
    placeholder.textContent = message;
    result.replaceChildren(placeholder);
}

function showMedia(url, type) {
    if (type === "video") {
        $("video-panel").hidden = $("player-tools").hidden = player.hidden = false;
        $("placeholder").hidden = true;
        player.src = url;
        return;
    }
    const element = document.createElement("img");
    element.alt = "Image preview";
    element.src = url;
    result.replaceChildren(element);
}

player.addEventListener("error", () => {
    if (player.hasAttribute("src")) showNote("This format cannot be previewed here. You can still download the output.");
});

function uploadHint() {
    return tool.upload === "image" ? "PNG or JPEG · Up to 64 MiB" : "Choose or drop a video · Up to 256 MiB";
}

function updateSubmit() {
    $("submit-tool").disabled = busy || Boolean(tool.upload && !source);
}

function selectFile(file) {
    showError();
    const limit = (tool.upload === "image" ? 64 : 256) * 1024 * 1024;
    if (file && file.size > limit) {
        showError("The file exceeds the API's upload size limit.");
        input.value = "";
        file = null;
    }
    source = file || null;
    resetResult();
    $("file-name").textContent = source ? source.name : (tool.upload ? "Choose a " + tool.upload : "Choose a file");
    $("file-details").textContent = source ? formatBytes(source.size) : uploadHint();
    $("remove-file").hidden = !source;
    if (source) {
        mediaUrl = URL.createObjectURL(source);
        $("result-subtitle").textContent = "Source preview";
        showMedia(mediaUrl, tool.upload === "image" ? "img" : "video");
    } else {
        showEmpty("Your result will appear here.");
    }
    showStatus("Ready", 0);
    $("elapsed").textContent = "00:00";
    updateSubmit();
}

function parameterControl(field) {
    const label = document.createElement("label");
    label.className = field.type === "checkbox" ? "form-field checkbox-field" : "form-field";
    const caption = document.createElement("span");
    caption.textContent = field.label;
    let control;
    if (field.choices) {
        control = document.createElement("select");
        for (const choice of field.choices) {
            const [value, text] = Array.isArray(choice) ? choice : [choice, choice];
            control.add(new Option(text, value));
        }
    } else {
        control = document.createElement("input");
        control.type = field.type;
        for (const attribute of ["min", "max", "step"]) {
            if (field[attribute] !== undefined) control[attribute] = field[attribute];
        }
        control.required = Boolean(field.required);
    }
    control.name = field.name;
    if (field.value !== undefined) control.value = field.value;
    if (field.type === "checkbox") label.append(control, caption);
    else label.append(caption, control);
    if (field.hint) {
        const hint = document.createElement("small");
        hint.textContent = field.hint;
        label.append(hint);
    }
    return label;
}

function selectTool(index) {
    tool = category.tools[index];
    for (const [position, button] of Array.from(toolList.children).entries()) {
        button.setAttribute("aria-current", String(position === index));
    }
    $("operation-title").textContent = tool.title;
    $("operation-description").textContent = tool.description;
    $("operation-route").textContent = "POST " + tool.path;
    $("upload-controls").hidden = !tool.upload;
    input.required = Boolean(tool.upload);
    input.accept = tool.upload === "image" ? "image/png,image/jpeg,.png,.jpg,.jpeg" : "video/*,.mp4,.mov,.mkv,.avi,.webm";
    const isVideo = tool.upload === "video";
    $("sample").hidden = $("remember-option").hidden = !isVideo;
    if (!isVideo) input.value = "";
    $("upload-legend").textContent = tool.upload === "image" ? "Source image" : "Source video";
    $("parameters").replaceChildren(...(tool.fields || []).map(parameterControl));
    $("submit-tool").firstChild.textContent = "Run " + tool.title + " ";
    selectFile(isVideo ? source : null);
}

function setBusy(value) {
    busy = value;
    document.querySelector(".configuration").setAttribute("aria-busy", String(value));
    for (const control of form.querySelectorAll("input, select, button")) control.disabled = value;
    for (const button of toolList.children) button.disabled = value;
    updateSubmit();
}

function resultFilename(response) {
    const disposition = response.headers.get("Content-Disposition") || "";
    const match = /filename="([^"]+)"/.exec(disposition);
    return match ? match[1] : tool.filename;
}

function enableDownload(blob, filename, label) {
    mediaUrl = URL.createObjectURL(blob);
    download.href = mediaUrl;
    download.download = filename;
    download.classList.remove("disabled");
    download.setAttribute("aria-disabled", "false");
    $("result-type").textContent = label;
    $("result-type").hidden = false;
    $("result-name").textContent = filename;
    $("result-details").textContent = formatBytes(blob.size);
    return mediaUrl;
}

function reportGrid(entries, heading) {
    if (heading) {
        const title = document.createElement("h3");
        title.textContent = heading;
        result.append(title);
    }
    const grid = document.createElement("dl");
    grid.className = "data-grid";
    for (const [label, value] of entries) {
        const item = document.createElement("div");
        const key = document.createElement("dt");
        const detail = document.createElement("dd");
        key.textContent = label;
        detail.textContent = value ?? "Unavailable";
        item.append(key, detail);
        grid.append(item);
    }
    result.append(grid);
}

async function showJson(blob, filename) {
    const data = JSON.parse(await blob.text());
    enableDownload(blob, filename, "JSON");
    const number = (value, unit, digits = 2) => value == null ? null : value.toFixed(digits) + unit;
    const rate = value => value == null ? null : Math.round(value / 1000).toLocaleString("en-US") + " kb/s";
    if ("pix_fmt" in data) {
        reportGrid([
            ["Codec", data.codec?.toUpperCase()], ["Profile", data.profile],
            ["Resolution", data.width && data.height ? data.width + " \u00d7 " + data.height : null],
            ["Frame rate", number(data.fps, " fps")],
            ["Duration", number(data.duration_seconds, " s")],
            ["Video bitrate", rate(data.bitrate_bps)], ["Total bitrate", rate(data.container_bitrate_bps)],
            ["Pixel format", data.pix_fmt], ["Level (raw)", data.level],
        ]);
    } else if (data.tracks) {
        reportGrid([["Total tracks", data.track_count], ...data.tracks.map(track => [
            "Track " + track.index + " \u00b7 " + (track.type ?? "Unknown"), track.codec?.toUpperCase(),
        ])]);
    } else if (data.frames) {
        const counts = new Map([["I", 0], ["P", 0], ["B", 0]]);
        for (const {type} of data.frames) {
            const key = type === "?" ? "Unknown" : type;
            counts.set(key, (counts.get(key) || 0) + 1);
        }
        const entries = [["Total frames", data.frames.length]];
        for (const [type, count] of counts) entries.push([type + " frames", count]);
        if (data.g != null) entries.push(["Max GOP length", data.g], ["Max B-frames", data.bf]);
        reportGrid(entries);
        const note = document.createElement("small");
        note.textContent = "Download the JSON for the full frame sequence and individual frame sizes.";
        result.append(note);
    } else if (data.jpeg) {
        for (const [name, codec] of [["JPEG", data.jpeg], ["JPEG 2000", data.jpeg2000]]) {
            reportGrid([["Size", formatBytes(codec.size_bytes)], ["Target met", codec.target_met ? "Yes" : "No"],
                ["PSNR", number(codec.psnr_db, " dB")], ["SSIM", number(codec.ssim, "", 4)]],
                name + " \u00b7 Target " + formatBytes(data.target_size_bytes));
        }
    } else if ("size_bytes" in data) {
        reportGrid([["Estimated size", formatBytes(data.size_bytes)], ["PSNR", number(data.psnr_db, " dB")]]);
    } else {
        reportGrid(Object.entries(data).map(([key, value]) => [key.toUpperCase(),
            typeof value === "number" ? Number(value.toFixed(3)) : value]));
    }
}

async function showResponse(response) {
    const filename = resultFilename(response);
    const type = response.headers.get("Content-Type") || "";
    resetResult();
    $("result-subtitle").textContent = "Output from " + tool.title;
    if (type.includes("application/json")) {
        await showJson(await response.blob(), filename);
        return;
    }
    const blob = await response.blob();
    const label = filename.split(".").pop().toUpperCase();
    const url = enableDownload(blob, filename, label);
    if (type.startsWith("image/")) showMedia(url, "img");
    else if (type.startsWith("video/")) showMedia(url, "video");
    else showEmpty("File ready. Download the result to open its contents.");
}

async function showToolRecord(record) {
    resetResult();
    const {blob, name, source: file} = record;
    $("result-subtitle").textContent = "Output from " + record.type;
    if (blob.type.includes("json")) {
        await showJson(blob, name);
        showMedia(localMedia(file), "video");
        return;
    }
    const archive = blob.type.includes("zip");
    const resultUrl = enableDownload(blob, name, archive ? "ZIP" : "MP4");
    const video = archive ? (await bundleVideos(blob)).get("video_20s.mp4") : blob;
    if (!video) {
        showEmpty("Download the archive to inspect the tracks.");
        return;
    }
    showMedia(archive ? localMedia(video) : resultUrl, "video");
    displayed = record;
    $("compare").hidden = !["/video/resolution", "/video/chroma"].includes(record.path);
    showMetrics({...record, blob:video});
}

async function runVideoTool(url, query) {
    const inspection = tool.filename.endsWith(".json") && !(tool.path === "/video/gop" && query.size);
    const mode = inspection ? "inspect" : "tool";
    selectFile(source);
    setBusy(true);
    try {
        const response = await requestVideo(url, source, mode);
        const record = {
            source, id:Date.now(), type:tool.title, path:tool.path, query:query.toString(),
            name:response.disposition.match(/filename="([^"]+)"/)?.[1] || tool.filename,
            blob:response.blob, metrics:response.metrics,
        };
        await showToolRecord(record);
        if ($("remember").checked) remember(record);
        showStatus("Complete", 100);
    } catch (error) {
        const cancelled = error.name === "AbortError";
        showStatus(cancelled ? "Cancelled" : "Request failed", 0);
        if (!cancelled) showError(error.message);
    } finally {
        setBusy(false);
    }
}

async function restoreTool(record) {
    const index = category.tools.findIndex(item => item.path === record.path);
    if (index < 0) return;
    source = record.source;
    selectTool(index);
    for (const [name,value] of new URLSearchParams(record.query)) {
        const field = form.elements.namedItem(name);
        if (field) field.value = value;
    }
    await showToolRecord(record);
    showStatus("Saved result", 100);
}

form.addEventListener("submit", async (event) => {
    event.preventDefault();
    if (busy) return;
    const query = new URLSearchParams();
    const json = {};
    for (const field of tool.fields || []) {
        const control = form.elements.namedItem(field.name);
        const value = field.type === "checkbox" ? control.checked : control.value;
        if (tool.jsonBody) json[field.name] = Number(value);
        else if (value !== "") query.set(field.name, String(value));
    }
    const url = tool.path + (query.size ? "?" + query.toString() : "");
    if (tool.upload === "video") {
        await runVideoTool(url, query);
        return;
    }
    const data = new FormData();
    if (source) data.append(tool.upload, source, source.name);
    setBusy(true);
    showError();
    resetResult();
    showEmpty("Waiting for the API response.");
    $("elapsed").textContent = "00:00";
    showStatus("Processing request", null);
    const start = performance.now();
    const timer = setInterval(() => {
        const seconds = Math.floor((performance.now() - start) / 1000);
        $("elapsed").textContent = String(Math.floor(seconds / 60)).padStart(2, "0") + ":" + String(seconds % 60).padStart(2, "0");
    }, 250);
    try {
        const response = await fetch(url, {
            method: "POST",
            ...(tool.jsonBody ? { headers: { "Content-Type": "application/json" }, body: JSON.stringify(json) } : { body: data }),
        });
        if (!response.ok) {
            let detail = "HTTP " + response.status;
            try {
                const error = await response.json();
                if (typeof error.detail === "string") detail = error.detail;
                else if (Array.isArray(error.detail)) detail = error.detail.map(item => item.msg).join("; ");
            } catch {
                // Keep the HTTP status when the server does not return JSON.
            }
            throw new Error(detail);
        }
        await showResponse(response);
        showStatus("Complete", 100);
    } catch (error) {
        showStatus("Request failed", 0);
        showError(error.message);
    } finally {
        clearInterval(timer);
        setBusy(false);
    }
});

input.addEventListener("change", () => selectFile(input.files[0]));
$("remove-file").addEventListener("click", () => {
    input.value = "";
    selectFile(null);
});
const dropZone = $("drop-zone");
dropZone.addEventListener("dragover", event => {
    event.preventDefault();
    if (!busy) dropZone.classList.add("dragging");
});
dropZone.addEventListener("dragleave", () => dropZone.classList.remove("dragging"));
dropZone.addEventListener("drop", event => {
    event.preventDefault();
    dropZone.classList.remove("dragging");
    if (busy || !event.dataTransfer.files.length) return;
    const transfer = new DataTransfer();
    transfer.items.add(event.dataTransfer.files[0]);
    input.files = transfer.files;
    selectFile(input.files[0]);
});

$("category-title").textContent = category.title;
$("breadcrumb-category").textContent = category.title;
$("category-description").textContent = category.description;
document.title = "Monster API | " + category.title;
category.tools.forEach((operation, index) => {
    const button = document.createElement("button");
    button.type = "button";
    const title = document.createElement("strong");
    title.textContent = operation.title;
    const exercise = document.createElement("small");
    exercise.textContent = operation.exercise;
    button.append(title, exercise);
    button.addEventListener("click", () => selectTool(index));
    toolList.append(button);
});
document.addEventListener("DOMContentLoaded", () => selectTool(0));

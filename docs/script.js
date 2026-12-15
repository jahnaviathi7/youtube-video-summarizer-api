
const API_URL = "https://youtube-video-summarizer-api-vzya.onrender.com";

let latestSummaryData = null;


// INITIALIZE PAGE
document.addEventListener("DOMContentLoaded", function () {
    toggleTranscriptMode();
});


// SHOW OR HIDE ONLY MANUAL TEXTAREA
// LANGUAGE DROPDOWN ALWAYS REMAINS VISIBLE
function toggleTranscriptMode() {

    const mode = document.getElementById("transcriptMode").value;
    const manualBox = document.getElementById("manualTranscriptBox");

    if (mode === "manual") {
        manualBox.classList.remove("hidden");
    } else {
        manualBox.classList.add("hidden");
    }
}


// CREATE REQUEST DATA
function getRequestData() {

    const videoUrl = document.getElementById("videoUrl").value.trim();
    const mode = document.getElementById("transcriptMode").value;

    if (!videoUrl) {
        throw new Error("Please enter a YouTube URL.");
    }

    const requestData = {
        url: videoUrl
    };

    if (mode === "manual") {

        const transcript = document.getElementById("manualTranscript").value.trim();
        const languageCode = document.getElementById("languageCode").value;

        if (!transcript) {
            throw new Error("Please paste your YouTube transcript.");
        }

        if (transcript.length < 20) {
            throw new Error("Transcript is too short. Please paste more text.");
        }

        requestData.transcript = transcript;
        requestData.language_code = languageCode;
    }

    return requestData;
}


// SUMMARIZE VIDEO
async function summarizeVideo() {

    const button = document.getElementById("summarizeBtn");
    const status = document.getElementById("statusMessage");
    const results = document.getElementById("resultSection");
    const loader = document.getElementById("loader");

    let requestData;

    try {
        requestData = getRequestData();
    } catch (error) {
        status.textContent = error.message;
        status.style.color = "red";
        return;
    }

    button.disabled = true;
    button.textContent = "Summarizing...";

    status.textContent = "";
    results.classList.add("hidden");
    loader.classList.remove("hidden");

    latestSummaryData = null;

    try {

        const response = await fetch(`${API_URL}/summarize`, {
            method: "POST",
            headers: {
                "Content-Type": "application/json"
            },
            body: JSON.stringify(requestData)
        });

        const data = await response.json();

        if (!response.ok) {

            const detail = Array.isArray(data.detail)
                ? data.detail.map(item => item.msg).join(", ")
                : data.detail;

            throw new Error(detail || "Unable to summarize video.");
        }

        if (!data.success) {
            throw new Error("Summarization failed.");
        }

        latestSummaryData = data;

        const videoDetails = data.video_details || {};
        const statistics = data.transcript_statistics || {};
        const summary = data.summary || {};

        document.getElementById("videoTitle").textContent =
            videoDetails.title || "YouTube Video";

        document.getElementById("channelName").textContent =
            "Channel: " + (videoDetails.channel_name || "Unknown");

        const thumbnail = document.getElementById("thumbnail");

        thumbnail.src = videoDetails.thumbnail_url || "";
        thumbnail.style.display =
            videoDetails.thumbnail_url ? "block" : "none";

        document.getElementById("videoLanguage").textContent =
            "Original language: " +
            (statistics.original_language || "Unknown") +
            " | Words: " +
            (statistics.word_count || 0) +
            " | Source: " +
            (statistics.source || "automatic");

        document.getElementById("shortSummary").textContent =
            summary.short_summary || "No short summary available.";

        document.getElementById("detailedSummary").textContent =
            summary.detailed_summary || "No detailed summary available.";

        const keyPoints = document.getElementById("keyPoints");

        keyPoints.replaceChildren();

        (summary.key_points || []).forEach(point => {

            const li = document.createElement("li");

            li.textContent = point;

            keyPoints.appendChild(li);
        });

        results.classList.remove("hidden");

        status.textContent = "Summary generated successfully!";
        status.style.color = "green";

    } catch (error) {

        status.textContent = error.message;
        status.style.color = "red";

    } finally {

        loader.classList.add("hidden");

        button.disabled = false;
        button.textContent = "Summarize";
    }
}


// COPY CONTENT
async function copyContent(text) {

    try {

        await navigator.clipboard.writeText(text);

        alert("Copied successfully!");

    } catch (error) {

        const textarea = document.createElement("textarea");

        textarea.value = text;

        document.body.appendChild(textarea);

        textarea.select();

        const copied = document.execCommand("copy");

        textarea.remove();

        alert(copied ? "Copied successfully!" : "Unable to copy text.");
    }
}


// COPY SHORT OR DETAILED SUMMARY
function copyText(elementId) {

    const text = document.getElementById(elementId).textContent;

    if (!text.trim()) {
        alert("No summary available.");
        return;
    }

    copyContent(text);
}


// COPY KEY POINTS
function copyKeyPoints() {

    if (!latestSummaryData) {
        alert("No key points available.");
        return;
    }

    const points = latestSummaryData.summary.key_points || [];

    if (!points.length) {
        alert("No key points available.");
        return;
    }

    copyContent(
        points.map((point, index) =>
            `${index + 1}. ${point}`
        ).join("\n")
    );
}


// DOWNLOAD TRANSCRIPT
async function downloadTranscript() {

    const button = document.getElementById("downloadBtn");

    let requestData;

    try {
        requestData = getRequestData();
    } catch (error) {
        alert(error.message);
        return;
    }

    button.disabled = true;
    button.textContent = "Downloading...";

    try {

        const response = await fetch(`${API_URL}/download-transcript`, {
            method: "POST",
            headers: {
                "Content-Type": "application/json"
            },
            body: JSON.stringify(requestData)
        });

        if (!response.ok) {

            const error = await response.json();

            const detail = Array.isArray(error.detail)
                ? error.detail.map(item => item.msg).join(", ")
                : error.detail;

            throw new Error(detail || "Transcript download failed.");
        }

        const blob = await response.blob();

        downloadFile(blob, "youtube_transcript.txt");

    } catch (error) {

        alert(error.message);

    } finally {

        button.disabled = false;
        button.textContent = "Download Transcript";
    }
}


// DOWNLOAD SUMMARY
function downloadSummary() {

    if (!latestSummaryData) {
        alert("Generate a summary first.");
        return;
    }

    const data = latestSummaryData;

    const content = `
TUBESCRIBE - YOUTUBE VIDEO SUMMARY

Video Title:
${data.video_details.title || "Unknown"}

Channel:
${data.video_details.channel_name || "Unknown"}

Video URL:
${data.video_url}

Original Language:
${data.transcript_statistics.original_language}

Transcript Source:
${data.transcript_statistics.source || "automatic"}

SHORT SUMMARY
${data.summary.short_summary}

DETAILED SUMMARY
${data.summary.detailed_summary}

KEY POINTS
${(data.summary.key_points || []).map(
    (point, index) => `${index + 1}. ${point}`
).join("\n")}

Generated using TubeScribe AI.
`;

    const blob = new Blob(
        [content],
        { type: "text/plain;charset=utf-8" }
    );

    downloadFile(blob, "youtube_summary.txt");
}


// COMMON DOWNLOAD FUNCTION
function downloadFile(blob, filename) {

    const url = window.URL.createObjectURL(blob);

    const link = document.createElement("a");

    link.href = url;
    link.download = filename;

    document.body.appendChild(link);

    link.click();

    link.remove();

    setTimeout(() => {
        window.URL.revokeObjectURL(url);
    }, 1000);
}


// CLEAR RESULTS
function clearResults() {

    document.getElementById("videoUrl").value = "";

    document.getElementById("manualTranscript").value = "";

    document.getElementById("transcriptMode").value = "automatic";

    document.getElementById("languageCode").value = "en";

    toggleTranscriptMode();

    document.getElementById("videoTitle").textContent = "";
    document.getElementById("channelName").textContent = "";
    document.getElementById("videoLanguage").textContent = "";

    const thumbnail = document.getElementById("thumbnail");

    thumbnail.src = "";
    thumbnail.style.display = "none";

    document.getElementById("shortSummary").textContent = "";
    document.getElementById("detailedSummary").textContent = "";

    document.getElementById("keyPoints").replaceChildren();

    document.getElementById("resultSection").classList.add("hidden");

    document.getElementById("loader").classList.add("hidden");

    document.getElementById("statusMessage").textContent = "";

    latestSummaryData = null;
}

const storyText = document.getElementById("story-text");
const wordCount = document.getElementById("word-count");
const btnSave = document.getElementById("btn-save");
const btnLoad = document.getElementById("btn-load");
const modeBtns = document.querySelectorAll(".mode-btn");
const modeDescription = document.getElementById("mode-description");
const btnApply = document.getElementById("btn-apply");
const editSpinner = document.getElementById("edit-spinner");
const diffView = document.getElementById("diff-view");
const diffOriginal = document.getElementById("diff-original");
const diffEdited = document.getElementById("diff-edited");
const btnAccept = document.getElementById("btn-accept");
const btnReject = document.getElementById("btn-reject");
const selectedPassage = document.getElementById("selected-passage");
const btnGenerate = document.getElementById("btn-generate");
const imgSpinner = document.getElementById("img-spinner");
const generatedImageContainer = document.getElementById("generated-image-container");
const generatedImage = document.getElementById("generated-image");
const btnDownload = document.getElementById("btn-download");
const gallery = document.getElementById("gallery");

let currentMode = "light";
let currentSelection = { text: "", start: 0, end: 0 };
let editResult = null;

const MODE_DESCRIPTIONS = {
    light: "Fix grammar, spelling, and minor phrasing.",
    heavy: "Deeper rewriting for style, flow, and prose quality.",
    extend: "Continue the story from where it left off.",
};

// --- Word Count ---
function updateWordCount() {
    const text = storyText.value.trim();
    const count = text ? text.split(/\s+/).length : 0;
    wordCount.textContent = `${count} word${count !== 1 ? "s" : ""}`;
}
storyText.addEventListener("input", updateWordCount);

const saveFormat = document.getElementById("save-format");
const fileInput = document.getElementById("file-input");

// --- Save (download file) ---
btnSave.addEventListener("click", async () => {
    const text = storyText.value;
    if (!text.trim()) return;

    const format = saveFormat.value;
    try {
        const res = await fetch("/api/save", {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({ text, format, filename: "story" }),
        });
        if (!res.ok) throw new Error("Save failed");

        const blob = await res.blob();
        const url = URL.createObjectURL(blob);
        const a = document.createElement("a");
        a.href = url;
        a.download = `story.${format}`;
        a.click();
        URL.revokeObjectURL(url);
    } catch (e) {
        alert("Error: " + e.message);
    }
});

// --- Load (upload file) ---
btnLoad.addEventListener("click", () => fileInput.click());

fileInput.addEventListener("change", async () => {
    const file = fileInput.files[0];
    if (!file) return;

    const formData = new FormData();
    formData.append("file", file);

    try {
        const res = await fetch("/api/upload", {
            method: "POST",
            body: formData,
        });
        if (!res.ok) {
            const err = await res.json();
            throw new Error(err.detail || "Upload failed");
        }
        const data = await res.json();
        storyText.value = data.text;
        updateWordCount();
    } catch (e) {
        alert("Error: " + e.message);
    }

    fileInput.value = "";
});

// Auto-load gallery on start
window.addEventListener("DOMContentLoaded", () => {
    loadGallery();
});

// --- Tab Switching ---
const tabBtns = document.querySelectorAll(".tab-btn");
const tabPanels = document.querySelectorAll(".tab-panel");

tabBtns.forEach((btn) => {
    btn.addEventListener("click", () => {
        tabBtns.forEach((b) => b.classList.remove("active"));
        tabPanels.forEach((p) => p.classList.remove("active"));
        btn.classList.add("active");
        document.getElementById(btn.dataset.tab).classList.add("active");
    });
});

// --- Mode Toggles ---
modeBtns.forEach((btn) => {
    btn.addEventListener("click", () => {
        modeBtns.forEach((b) => b.classList.remove("active"));
        btn.classList.add("active");
        currentMode = btn.dataset.mode;
        modeDescription.textContent = MODE_DESCRIPTIONS[currentMode];
    });
});

// --- Text Selection ---
storyText.addEventListener("mouseup", captureSelection);
storyText.addEventListener("keyup", captureSelection);

function captureSelection() {
    const start = storyText.selectionStart;
    const end = storyText.selectionEnd;
    if (start !== end) {
        currentSelection = {
            text: storyText.value.substring(start, end),
            start,
            end,
        };
        selectedPassage.innerHTML = "";
        selectedPassage.textContent = currentSelection.text;
        btnGenerate.disabled = false;
    }
}

// --- AI Editing ---
btnApply.addEventListener("click", async () => {
    const text =
        currentSelection.text && currentMode !== "extend"
            ? currentSelection.text
            : storyText.value;

    if (!text.trim()) return;

    diffView.classList.add("hidden");
    editSpinner.classList.remove("hidden");
    btnApply.disabled = true;

    try {
        const res = await fetch("/api/edit", {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({ text, mode: currentMode, style: document.getElementById("writing-style").value }),
        });

        if (!res.ok) {
            const err = await res.json();
            throw new Error(err.detail || "Edit failed");
        }

        const data = await res.json();
        editResult = {
            original: text,
            edited: data.edited_text,
            wasSelection: !!(currentSelection.text && currentMode !== "extend"),
        };

        diffOriginal.textContent = editResult.original;
        diffEdited.textContent = editResult.edited;
        diffView.classList.remove("hidden");
    } catch (e) {
        alert("Error: " + e.message);
    } finally {
        editSpinner.classList.add("hidden");
        btnApply.disabled = false;
    }
});

btnAccept.addEventListener("click", () => {
    if (!editResult) return;

    if (currentMode === "extend") {
        storyText.value = storyText.value + "\n\n" + editResult.edited;
    } else if (editResult.wasSelection) {
        const before = storyText.value.substring(0, currentSelection.start);
        const after = storyText.value.substring(currentSelection.end);
        storyText.value = before + editResult.edited + after;
    } else {
        storyText.value = editResult.edited;
    }

    updateWordCount();
    diffView.classList.add("hidden");
    editResult = null;
    currentSelection = { text: "", start: 0, end: 0 };
});

btnReject.addEventListener("click", () => {
    diffView.classList.add("hidden");
    editResult = null;
});

// --- Image Generation ---
btnGenerate.addEventListener("click", async () => {
    if (!currentSelection.text.trim()) return;

    imgSpinner.classList.remove("hidden");
    generatedImageContainer.classList.add("hidden");
    btnGenerate.disabled = true;

    try {
        const res = await fetch("/api/generate-image", {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({ text: currentSelection.text }),
        });

        if (!res.ok) {
            const err = await res.json();
            throw new Error(err.detail || "Image generation failed");
        }

        const data = await res.json();
        generatedImage.src = data.image_url;
        btnDownload.href = data.image_url;
        generatedImageContainer.classList.remove("hidden");
        loadGallery();
    } catch (e) {
        alert("Error: " + e.message);
    } finally {
        imgSpinner.classList.add("hidden");
        btnGenerate.disabled = false;
    }
});

// --- Gallery ---
async function loadGallery() {
    try {
        const res = await fetch("/api/images");
        const data = await res.json();
        gallery.innerHTML = "";
        data.images.forEach((url) => {
            const wrapper = document.createElement("div");
            wrapper.className = "gallery-item";

            const img = document.createElement("img");
            img.src = url;
            img.alt = "Generated image";
            img.addEventListener("click", () => {
                generatedImage.src = url;
                btnDownload.href = url;
                generatedImageContainer.classList.remove("hidden");
            });

            const deleteBtn = document.createElement("button");
            deleteBtn.className = "gallery-delete";
            deleteBtn.textContent = "\u00d7";
            deleteBtn.title = "Delete image";
            deleteBtn.addEventListener("click", async (e) => {
                e.stopPropagation();
                const filename = url.split("/").pop();
                const res = await fetch(`/api/images/${filename}`, { method: "DELETE" });
                if (res.ok) loadGallery();
            });

            wrapper.appendChild(img);
            wrapper.appendChild(deleteBtn);
            gallery.appendChild(wrapper);
        });
    } catch (e) {
        // Gallery load is non-critical
    }
}

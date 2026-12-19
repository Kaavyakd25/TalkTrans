const recordBtn = document.getElementById("recordBtn");
const stopBtn = document.getElementById("stopBtn");
const micOrbBtn = document.getElementById("micOrbBtn");
const liveWaveform = document.getElementById("liveWaveform");
const audioUpload = document.getElementById("audioUpload");
const uploadDropzone = document.getElementById("uploadDropzone");
const audioPreviewWrap = document.getElementById("audioPreviewWrap");
const fileName = document.getElementById("fileName");
const fileError = document.getElementById("fileError");
const audioPreview = document.getElementById("audioPreview");
const processBtn = document.getElementById("processBtn");

const recordStatus = document.getElementById("recordStatus");
const processingStatus = document.getElementById("processingStatus");

const resultsEmpty = document.getElementById("resultsEmpty");
const resultsSection = document.getElementById("resultsSection");
const codemixResult = document.getElementById("codemixResult");
const englishResult = document.getElementById("englishResult");
const editCodemixBtn = document.getElementById("editCodemixBtn");
const editEnglishBtn = document.getElementById("editEnglishBtn");
const codemixEditorWrap = document.getElementById("codemixEditorWrap");
const englishEditorWrap = document.getElementById("englishEditorWrap");
const codemixEditor = document.getElementById("codemixEditor");
const englishEditor = document.getElementById("englishEditor");
const codemixEditError = document.getElementById("codemixEditError");
const englishEditError = document.getElementById("englishEditError");
const saveCodemixBtn = document.getElementById("saveCodemixBtn");
const saveEnglishBtn = document.getElementById("saveEnglishBtn");
const cancelCodemixBtn = document.getElementById("cancelCodemixBtn");
const cancelEnglishBtn = document.getElementById("cancelEnglishBtn");
const restoreCodemixBtn = document.getElementById("restoreCodemixBtn");
const restoreEnglishBtn = document.getElementById("restoreEnglishBtn");
const restoreCodemixEditBtn = document.getElementById("restoreCodemixEditBtn");
const restoreEnglishEditBtn = document.getElementById("restoreEnglishEditBtn");
const codemixCardFooter = document.getElementById("codemixCardFooter");
const englishCardFooter = document.getElementById("englishCardFooter");
const codemixEditedBadge = document.getElementById("codemixEditedBadge");
const englishEditedBadge = document.getElementById("englishEditedBadge");
const codemixUnsavedBadge = document.getElementById("codemixUnsavedBadge");
const englishUnsavedBadge = document.getElementById("englishUnsavedBadge");
const responseTime = document.getElementById("responseTime");
const recordingDurationMeta = document.getElementById("recordingDurationMeta");
const resultStatusBadge = document.getElementById("resultStatusBadge");
const clearResultsBtn = document.getElementById("clearResultsBtn");
const exportDocsBtn = document.getElementById("exportDocsBtn");
const exportDocsLabel = document.getElementById("exportDocsLabel");
const exportDropdown = document.getElementById("exportDropdown");
const exportPdfBtn = document.getElementById("exportPdfBtn");
const exportDocxBtn = document.getElementById("exportDocxBtn");
const exportStatus = document.getElementById("exportStatus");

const viewingHistoryBanner = document.getElementById("viewingHistoryBanner");
const viewingHistoryTitle = document.getElementById("viewingHistoryTitle");
const viewingHistoryDate = document.getElementById("viewingHistoryDate");
const backToNewBtn = document.getElementById("backToNewBtn");

const historySidebar = document.getElementById("historySidebar");
const sidebarBackdrop = document.getElementById("sidebarBackdrop");
const openSidebarBtn = document.getElementById("openSidebarBtn");
const closeSidebarBtn = document.getElementById("closeSidebarBtn");
const newRecordingBtn = document.getElementById("newRecordingBtn");
const mobileNewBtn = document.getElementById("mobileNewBtn");
const historySearchInput = document.getElementById("historySearchInput");
const clearSearchBtn = document.getElementById("clearSearchBtn");
const historyLoading = document.getElementById("historyLoading");
const historyEmpty = document.getElementById("historyEmpty");
const historyEmptyTitle = document.getElementById("historyEmptyTitle");
const historyEmptySubtitle = document.getElementById("historyEmptySubtitle");
const historyList = document.getElementById("historyList");

const renameModal = document.getElementById("renameModal");
const renameForm = document.getElementById("renameForm");
const renameInput = document.getElementById("renameInput");
const renameError = document.getElementById("renameError");
const cancelRenameBtn = document.getElementById("cancelRenameBtn");

const deleteModal = document.getElementById("deleteModal");
const deleteModalMessage = document.getElementById("deleteModalMessage");
const cancelDeleteBtn = document.getElementById("cancelDeleteBtn");
const confirmDeleteBtn = document.getElementById("confirmDeleteBtn");
const restoreModal = document.getElementById("restoreModal");
const restoreModalTitle = document.getElementById("restoreModalTitle");
const restoreModalMessage = document.getElementById("restoreModalMessage");
const cancelRestoreBtn = document.getElementById("cancelRestoreBtn");
const confirmRestoreBtn = document.getElementById("confirmRestoreBtn");
const restoreAllBtn = document.getElementById("restoreAllBtn");
const englishSyncBanner = document.getElementById("englishSyncBanner");
const englishSyncErrorWrap = document.getElementById("englishSyncErrorWrap");
const englishSyncErrorMsg = document.getElementById("englishSyncErrorMsg");
const retrySyncBtn = document.getElementById("retrySyncBtn");
const sidebarAuthBtn = document.getElementById("sidebarAuthBtn");
const accountBox = document.getElementById("accountBox");
const accountSignedInView = document.getElementById("accountSignedInView");
const accountSignedOutView = document.getElementById("accountSignedOutView");
const accountEmailText = document.getElementById("accountEmailText");
const logoutBtn = document.getElementById("logoutBtn");
const openAuthBtn = document.getElementById("openAuthBtn");
const mobileAuthBtn = document.getElementById("mobileAuthBtn");

const authModal = document.getElementById("authModal");
const closeAuthModalBtn = document.getElementById("closeAuthModalBtn");
const authModalTitle = document.getElementById("authModalTitle");
const authModalSubtitle = document.getElementById("authModalSubtitle");
const authTabs = document.getElementById("authTabs");
const tabSignIn = document.getElementById("tabSignIn");
const tabSignUp = document.getElementById("tabSignUp");
const authForm = document.getElementById("authForm");
const authEmailGroup = document.getElementById("authEmailGroup");
const authEmail = document.getElementById("authEmail");
const authPasswordGroup = document.getElementById("authPasswordGroup");
const authPassword = document.getElementById("authPassword");
const authConfirmPasswordGroup = document.getElementById("authConfirmPasswordGroup");
const authConfirmPassword = document.getElementById("authConfirmPassword");
const authHelpersRow = document.getElementById("authHelpersRow");
const forgotPasswordLink = document.getElementById("forgotPasswordLink");
const resendConfirmLink = document.getElementById("resendConfirmLink");
const authError = document.getElementById("authError");
const authSuccess = document.getElementById("authSuccess");
const backToSignInBtn = document.getElementById("backToSignInBtn");
const authSubmitBtn = document.getElementById("authSubmitBtn");

const toast = document.getElementById("toast");

const TALKTRANS_CONFIG = window.TALKTRANS_CONFIG || {
    authEnabled: false,
    supabaseUrl: "",
    supabasePublishableKey: "",
    configError: null,
};
const AUTH_ENABLED = Boolean(
    TALKTRANS_CONFIG.authEnabled &&
    TALKTRANS_CONFIG.supabaseUrl &&
    TALKTRANS_CONFIG.supabasePublishableKey &&
    window.supabase
);
const supabaseClient = AUTH_ENABLED
    ? window.supabase.createClient(
        TALKTRANS_CONFIG.supabaseUrl,
        TALKTRANS_CONFIG.supabasePublishableKey,
        {
            auth: {
                persistSession: true,
                autoRefreshToken: true,
                detectSessionInUrl: true,
            },
        }
    )
    : null;

const SECTION_UI = {
    codemix: {
        label: "Tamil-English transcript",
        fallback: "Codemix transcript unavailable.",
        displayEl: codemixResult,
        editBtn: editCodemixBtn,
        editorWrap: codemixEditorWrap,
        editorEl: codemixEditor,
        errorEl: codemixEditError,
        saveBtn: saveCodemixBtn,
        cancelBtn: cancelCodemixBtn,
        restoreBtn: restoreCodemixBtn,
        restoreEditBtn: restoreCodemixEditBtn,
        footerEl: codemixCardFooter,
        editedBadge: codemixEditedBadge,
        unsavedBadge: codemixUnsavedBadge,
        editedFlagKey: "is_codemix_edited",
    },
    english: {
        label: "English translation",
        fallback: "English translation unavailable.",
        displayEl: englishResult,
        editBtn: editEnglishBtn,
        editorWrap: englishEditorWrap,
        editorEl: englishEditor,
        errorEl: englishEditError,
        saveBtn: saveEnglishBtn,
        cancelBtn: cancelEnglishBtn,
        restoreBtn: restoreEnglishBtn,
        restoreEditBtn: restoreEnglishEditBtn,
        footerEl: englishCardFooter,
        editedBadge: englishEditedBadge,
        unsavedBadge: englishUnsavedBadge,
        editedFlagKey: "is_english_edited",
    },
};

const MAX_RECORDING_SECONDS = 30;
const MAX_FILE_SIZE_BYTES = 15 * 1024 * 1024;
const ALLOWED_EXTENSIONS = /\.(wav|mp3|m4a|webm|ogg|flac)$/i;

let mediaRecorder = null;
let audioChunks = [];
let selectedAudio = null;
let selectedDurationSeconds = null;
let currentObjectUrl = null;
let recordingTimer = null;
let recordingSeconds = 0;
let recordingStartMs = 0;

let recordingsCache = [];
let activeRecordingId = null;
let activeRecording = null;
let openDropdownId = null;
let renameTargetId = null;
let deleteTargetId = null;
let restoreTargetSection = null;
let searchDebounceTimer = null;
let toastTimer = null;
let isExporting = false;
let currentSession = null;
let authMode = "signin"; // 'signin' | 'signup' | 'forgot' | 'recovery'
let lastSignupEmail = "";

function clearAuthMessages() {
    authError.textContent = "";
    authError.hidden = true;
    authSuccess.textContent = "";
    authSuccess.hidden = true;
}

function showAuthError(message) {
    authSuccess.hidden = true;
    authError.textContent = message;
    authError.hidden = false;
}

function showAuthSuccess(message) {
    authError.hidden = true;
    authSuccess.textContent = message;
    authSuccess.hidden = false;
}

function setAuthMode(mode, prefillEmail = "") {
    authMode = mode;
    clearAuthMessages();

    if (prefillEmail) {
        authEmail.value = prefillEmail;
    }

    tabSignIn.classList.toggle("active", mode === "signin");
    tabSignUp.classList.toggle("active", mode === "signup");
    tabSignIn.setAttribute("aria-selected", String(mode === "signin"));
    tabSignUp.setAttribute("aria-selected", String(mode === "signup"));

    const showTabs = mode === "signin" || mode === "signup";
    authTabs.hidden = !showTabs;

    authEmailGroup.hidden = mode === "recovery";
    authEmail.required = mode !== "recovery";

    authPasswordGroup.hidden = mode === "forgot";
    authPassword.required = mode !== "forgot";
    authPassword.autocomplete = mode === "signin" ? "current-password" : "new-password";

    const showConfirm = mode === "signup" || mode === "recovery";
    authConfirmPasswordGroup.hidden = !showConfirm;
    authConfirmPassword.required = showConfirm;

    authHelpersRow.hidden = mode !== "signin";
    forgotPasswordLink.hidden = mode !== "signin";
    resendConfirmLink.hidden = true;
    backToSignInBtn.hidden = mode !== "forgot";

    if (mode === "signin") {
        authModalTitle.textContent = "Sign In to TalkTrans";
        authModalSubtitle.textContent =
            "Access your saved voice recordings, transcripts, and exports from any device.";
        authSubmitBtn.textContent = "Sign In";
    } else if (mode === "signup") {
        authModalTitle.textContent = "Create Your TalkTrans Account";
        authModalSubtitle.textContent =
            "Sign up free to store your recordings, transcripts, and translations permanently.";
        authSubmitBtn.textContent = "Create Account";
    } else if (mode === "forgot") {
        authModalTitle.textContent = "Reset Your Password";
        authModalSubtitle.textContent =
            "Enter your account email and we will send a password reset link.";
        authSubmitBtn.textContent = "Send Reset Link";
    } else if (mode === "recovery") {
        authModalTitle.textContent = "Set New Password";
        authModalSubtitle.textContent =
            "Enter and confirm your new password to complete recovery.";
        authSubmitBtn.textContent = "Update Password";
        authPassword.value = "";
        authConfirmPassword.value = "";
    }
}

function openAuthModal(mode = "signin", notice = "") {
    if (!AUTH_ENABLED) return;
    setAuthMode(mode);
    if (notice) {
        showAuthError(notice);
    }
    authModal.hidden = false;
    setTimeout(() => {
        if (!authEmailGroup.hidden && !authEmail.value) {
            authEmail.focus();
        } else if (!authPasswordGroup.hidden) {
            authPassword.focus();
        }
    }, 30);
}

function closeAuthModal() {
    authModal.hidden = true;
    clearAuthMessages();
}

function updateAuthUI() {
    if (!AUTH_ENABLED) {
        accountBox.hidden = true;
        mobileAuthBtn.hidden = true;
        sidebarAuthBtn.hidden = true;
        return;
    }

    accountBox.hidden = false;
    mobileAuthBtn.hidden = false;

    const userEmail = currentSession?.user?.email || "";
    if (currentSession && userEmail) {
        accountSignedInView.hidden = false;
        accountSignedOutView.hidden = true;
        accountEmailText.textContent = userEmail;
        accountEmailText.title = userEmail;
        sidebarAuthBtn.hidden = true;
        mobileAuthBtn.textContent = "Log Out";
    } else {
        accountSignedInView.hidden = true;
        accountSignedOutView.hidden = false;
        accountEmailText.textContent = "";
        sidebarAuthBtn.hidden = false;
        mobileAuthBtn.textContent = "Sign In";
    }
}

async function getAccessToken() {
    if (!AUTH_ENABLED || !supabaseClient) return null;
    const { data, error } = await supabaseClient.auth.getSession();
    if (error) return null;
    currentSession = data?.session || null;
    return currentSession?.access_token || null;
}

async function apiFetch(url, options = {}) {
    const headers = new Headers(options.headers || {});
    if (AUTH_ENABLED) {
        const token = await getAccessToken();
        if (!token) {
            openAuthModal("signin", "Please sign in to continue.");
            throw new Error("Please sign in to continue.");
        }
        headers.set("Authorization", `Bearer ${token}`);
    }

    const response = await fetch(url, { ...options, headers });
    if (AUTH_ENABLED && response.status === 401) {
        currentSession = null;
        updateAuthUI();
        openAuthModal("signin", "Your session expired. Please sign in again.");
    }
    return response;
}

function showToast(message, isError = false) {
    clearTimeout(toastTimer);
    toast.textContent = message;
    toast.classList.toggle("is-error", isError);
    toast.hidden = false;
    toastTimer = setTimeout(() => {
        toast.hidden = true;
    }, 3200);
}

function setStatusMessage(el, message, tone = "neutral") {
    el.textContent = message;
    el.classList.remove("is-error", "is-success");
    if (tone === "error") {
        el.classList.add("is-error");
    } else if (tone === "success") {
        el.classList.add("is-success");
    }
}

function revokePreviewObjectUrl() {
    if (currentObjectUrl) {
        URL.revokeObjectURL(currentObjectUrl);
        currentObjectUrl = null;
    }
}

function clearFileError() {
    fileError.textContent = "";
    fileError.hidden = true;
}

function showFileError(message) {
    fileError.textContent = message;
    fileError.hidden = false;
}

function formatDuration(seconds) {
    if (seconds === null || seconds === undefined || Number.isNaN(Number(seconds))) {
        return "—";
    }
    const val = Number(seconds);
    return `${val.toFixed(val >= 10 ? 1 : 2).replace(/\.00$/, "")}s`;
}

function formatProcessingTime(seconds) {
    if (seconds === null || seconds === undefined || Number.isNaN(Number(seconds))) {
        return "—";
    }
    return `${Number(seconds).toFixed(2)}s`;
}

function parseIsoDate(isoString) {
    const parsed = new Date(isoString);
    return Number.isNaN(parsed.getTime()) ? new Date() : parsed;
}

function getDateGroupLabel(date) {
    const now = new Date();
    const startOfToday = new Date(now.getFullYear(), now.getMonth(), now.getDate());
    const startOfTarget = new Date(date.getFullYear(), date.getMonth(), date.getDate());
    const diffDays = Math.round((startOfToday - startOfTarget) / (1000 * 60 * 60 * 24));

    if (diffDays <= 0) return "Today";
    if (diffDays === 1) return "Yesterday";
    if (diffDays <= 7) return "Previous 7 Days";
    return "Older";
}

function formatSidebarDate(date, groupLabel) {
    const timeStr = date.toLocaleTimeString([], { hour: "numeric", minute: "2-digit" });
    if (groupLabel === "Today") return timeStr;
    if (groupLabel === "Yesterday") return `Yesterday · ${timeStr}`;
    if (groupLabel === "Previous 7 Days") {
        const dayStr = date.toLocaleDateString([], { weekday: "short" });
        return `${dayStr} · ${timeStr}`;
    }
    return date.toLocaleDateString([], { month: "short", day: "numeric", year: "numeric" });
}

function formatFullDateTime(isoString) {
    const date = parseIsoDate(isoString);
    return date.toLocaleString([], {
        month: "short",
        day: "numeric",
        year: "numeric",
        hour: "numeric",
        minute: "2-digit",
    });
}

function setRecordingVisualState(isRecording) {
    recordBtn.disabled = isRecording;
    stopBtn.disabled = !isRecording;
    micOrbBtn.classList.toggle("recording", isRecording);
    micOrbBtn.title = isRecording ? "Click to stop recording" : "Click to start recording";
    liveWaveform.classList.toggle("active", isRecording);
}

function setSelectedAudio(file, measuredDuration = null) {
    clearFileError();
    revokePreviewObjectUrl();

    selectedAudio = file;
    selectedDurationSeconds = measuredDuration;
    activeRecordingId = null;
    viewingHistoryBanner.hidden = true;
    updateUrlRecordingParam(null);
    highlightActiveSidebarItem();

    currentObjectUrl = URL.createObjectURL(file);
    audioPreview.src = currentObjectUrl;
    audioPreview.hidden = false;
    audioPreviewWrap.hidden = false;

    if (measuredDuration === null) {
        audioPreview.onloadedmetadata = () => {
            if (Number.isFinite(audioPreview.duration) && audioPreview.duration > 0) {
                selectedDurationSeconds = Number(audioPreview.duration.toFixed(2));
            }
        };
    } else {
        audioPreview.onloadedmetadata = null;
    }

    fileName.textContent = file.name;
    processBtn.disabled = false;

    resultsSection.hidden = true;
    resultsEmpty.hidden = false;
    setStatusMessage(processingStatus, "");
}

function resetToNewRecording() {
    if (mediaRecorder && mediaRecorder.state === "recording") {
        mediaRecorder.stop();
    }
    clearInterval(recordingTimer);
    setRecordingVisualState(false);

    revokePreviewObjectUrl();
    selectedAudio = null;
    selectedDurationSeconds = null;
    activeRecordingId = null;
    audioUpload.value = "";

    audioPreview.removeAttribute("src");
    audioPreview.load();
    audioPreview.hidden = true;
    audioPreviewWrap.hidden = true;
    fileName.textContent = "No file selected";
    clearFileError();

    processBtn.disabled = true;
    setStatusMessage(recordStatus, "Ready to record");
    setStatusMessage(processingStatus, "");

    viewingHistoryBanner.hidden = true;
    resultsSection.hidden = true;
    resultsEmpty.hidden = false;
    activeRecording = null;
    resetAllEditors();
    codemixResult.textContent = "";
    englishResult.textContent = "";
    closeExportDropdown();
    clearExportStatus();

    updateUrlRecordingParam(null);
    highlightActiveSidebarItem();
    closeMobileSidebar();
}

function closeExportDropdown() {
    exportDropdown.hidden = true;
    exportDocsBtn.setAttribute("aria-expanded", "false");
}

function clearExportStatus() {
    exportStatus.textContent = "";
    exportStatus.classList.remove("is-error", "is-success");
    exportStatus.hidden = true;
}

function setExportStatus(message, tone = "neutral") {
    exportStatus.textContent = message;
    exportStatus.classList.remove("is-error", "is-success");
    if (tone === "error") {
        exportStatus.classList.add("is-error");
    } else if (tone === "success") {
        exportStatus.classList.add("is-success");
    }
    exportStatus.hidden = false;
}

function extractFilenameFromHeader(disposition, fallbackName) {
    if (!disposition) return fallbackName;
    const utfMatch = disposition.match(/filename\*=UTF-8''([^;]+)/i);
    if (utfMatch && utfMatch[1]) {
        try {
            return decodeURIComponent(utfMatch[1]);
        } catch {
            return utfMatch[1];
        }
    }
    const basicMatch = disposition.match(/filename="?([^";]+)"?/i);
    return basicMatch && basicMatch[1] ? basicMatch[1] : fallbackName;
}

async function exportCurrentRecording(format) {
    if (isExporting) return;
    if (!activeRecordingId) {
        const msg = "Please select or translate a recording before exporting.";
        setExportStatus(msg, "error");
        showToast(msg, true);
        return;
    }

    isExporting = true;
    closeExportDropdown();

    const formatUpper = format.toUpperCase();
    exportDocsBtn.disabled = true;
    exportPdfBtn.disabled = true;
    exportDocxBtn.disabled = true;
    exportDocsBtn.classList.add("is-loading");
    exportDocsLabel.textContent = `Generating ${formatUpper}...`;
    setExportStatus(`Preparing ${formatUpper} document...`);

    try {
        const response = await apiFetch(`/export/${format}`, {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({ recording_id: activeRecordingId }),
        });

        if (!response.ok) {
            let errorMessage = `Failed to export ${formatUpper} document.`;
            try {
                const errPayload = await response.json();
                if (errPayload.error) errorMessage = errPayload.error;
            } catch {
                // Ignore non-JSON error body
            }
            throw new Error(errorMessage);
        }

        const blob = await response.blob();
        const disposition = response.headers.get("Content-Disposition");
        const downloadName = extractFilenameFromHeader(
            disposition,
            `TalkTrans_Report.${format}`
        );

        const downloadUrl = URL.createObjectURL(blob);
        const link = document.createElement("a");
        link.href = downloadUrl;
        link.download = downloadName;
        document.body.appendChild(link);
        link.click();
        link.remove();
        setTimeout(() => URL.revokeObjectURL(downloadUrl), 1000);

        setExportStatus(`${formatUpper} downloaded: ${downloadName}`, "success");
        showToast(`${formatUpper} report downloaded.`);
    } catch (error) {
        const msg = error.message || `Could not export ${formatUpper}.`;
        setExportStatus(msg, "error");
        showToast(msg, true);
    } finally {
        isExporting = false;
        exportDocsBtn.disabled = false;
        exportPdfBtn.disabled = false;
        exportDocxBtn.disabled = false;
        exportDocsBtn.classList.remove("is-loading");
        exportDocsLabel.textContent = "Export Documents";
    }
}

function closeEditor(section) {
    const cfg = SECTION_UI[section];
    if (!cfg) return;
    cfg.editorWrap.hidden = true;
    cfg.displayEl.hidden = false;
    cfg.editBtn.classList.remove("is-editing");
    cfg.unsavedBadge.hidden = true;
    cfg.errorEl.textContent = "";
    cfg.errorEl.hidden = true;
}

function resetAllEditors() {
    closeEditor("codemix");
    closeEditor("english");
    englishSyncBanner.hidden = true;
    englishSyncErrorWrap.hidden = true;
    restoreAllBtn.hidden = true;
    editCodemixBtn.disabled = false;
    editEnglishBtn.disabled = false;
    Object.values(SECTION_UI).forEach((cfg) => {
        cfg.editedBadge.hidden = true;
        cfg.footerEl.hidden = true;
        cfg.restoreEditBtn.hidden = true;
    });
}

function openEditor(section) {
    const cfg = SECTION_UI[section];
    if (!cfg || !activeRecordingId) return;

    const currentSavedText = activeRecording?.[section] ?? "";
    cfg.editorEl.value = currentSavedText;
    cfg.errorEl.textContent = "";
    cfg.errorEl.hidden = true;
    cfg.unsavedBadge.hidden = true;

    const isEdited = Boolean(activeRecording?.[cfg.editedFlagKey]);
    cfg.restoreEditBtn.hidden = !isEdited;

    cfg.displayEl.hidden = true;
    cfg.editorWrap.hidden = false;
    cfg.editBtn.classList.add("is-editing");
    cfg.editorEl.focus();
}

function updateUnsavedIndicator(section) {
    const cfg = SECTION_UI[section];
    if (!cfg) return;
    const savedText = activeRecording?.[section] ?? "";
    cfg.unsavedBadge.hidden = cfg.editorEl.value === savedText;
}

async function saveSectionEdit(section) {
    const cfg = SECTION_UI[section];
    if (!cfg || !activeRecordingId) return;

    const newText = cfg.editorEl.value.trim();
    if (!newText) {
        cfg.errorEl.textContent = `The ${cfg.label} cannot be empty.`;
        cfg.errorEl.hidden = false;
        return;
    }

    const isTranscriptSync = section === "codemix";
    cfg.saveBtn.disabled = true;
    cfg.cancelBtn.disabled = true;
    cfg.errorEl.hidden = true;

    if (isTranscriptSync) {
        closeEditor("english");
        editEnglishBtn.disabled = true;
        englishSyncErrorWrap.hidden = true;
        englishSyncBanner.hidden = false;
    }

    try {
        const response = await apiFetch(
            `/api/recordings/${encodeURIComponent(activeRecordingId)}/transcript`,
            {
                method: "PATCH",
                headers: { "Content-Type": "application/json" },
                body: JSON.stringify({ section, text: cfg.editorEl.value }),
            }
        );
        const data = await response.json();
        if (!response.ok || !data.recording) {
            throw new Error(data.error || "Failed to save changes.");
        }

        closeEditor(section);
        renderResults(data.recording);
        await fetchRecordings(historySearchInput.value);

        if (isTranscriptSync && data.sync_status === "failed") {
            englishSyncErrorMsg.textContent =
                data.sync_error || "Could not update English translation.";
            englishSyncErrorWrap.hidden = false;
            showToast("Transcript saved, but English translation update failed.", true);
        } else if (isTranscriptSync) {
            showToast("Changes saved and English translation updated!");
        } else {
            showToast("Changes saved successfully!");
        }
    } catch (error) {
        cfg.errorEl.textContent = error.message || "Could not save changes.";
        cfg.errorEl.hidden = false;
        showToast(error.message || "Could not save changes.", true);
    } finally {
        cfg.saveBtn.disabled = false;
        cfg.cancelBtn.disabled = false;
        if (isTranscriptSync) {
            englishSyncBanner.hidden = true;
            editEnglishBtn.disabled = false;
        }
    }
}

async function retryTranslationSync() {
    if (!activeRecordingId) return;

    retrySyncBtn.disabled = true;
    editEnglishBtn.disabled = true;
    englishSyncErrorWrap.hidden = true;
    englishSyncBanner.hidden = false;

    try {
        const response = await apiFetch(
            `/api/recordings/${encodeURIComponent(activeRecordingId)}/sync-translation`,
            { method: "POST" }
        );
        const data = await response.json();
        if (!response.ok || !data.recording) {
            throw new Error(data.error || "Could not update English translation.");
        }

        renderResults(data.recording);
        await fetchRecordings(historySearchInput.value);
        showToast("English translation updated!");
    } catch (error) {
        englishSyncErrorMsg.textContent =
            error.message || "Translation service failed. Previous English translation was kept.";
        englishSyncErrorWrap.hidden = false;
        showToast(error.message || "Translation sync failed.", true);
    } finally {
        englishSyncBanner.hidden = true;
        retrySyncBtn.disabled = false;
        editEnglishBtn.disabled = false;
    }
}

function openRestoreModal() {
    if (!activeRecordingId) return;
    restoreTargetSection = "all";
    restoreModalTitle.textContent = "Restore Original Transcript & Translation?";
    restoreModalMessage.textContent =
        "This will discard your saved edits and restore both the original Sarvam AI Tamil-English transcript and English translation together.";
    restoreModal.hidden = false;
}

function closeRestoreModal() {
    restoreTargetSection = null;
    restoreModal.hidden = true;
}

function syncSectionCards(payload) {
    const anyEdited = Boolean(payload?.is_codemix_edited || payload?.is_english_edited);
    restoreAllBtn.hidden = !anyEdited;

    Object.entries(SECTION_UI).forEach(([section, cfg]) => {
        const text = payload?.[section];
        cfg.displayEl.textContent = text || cfg.fallback;

        const isEdited = Boolean(payload?.[cfg.editedFlagKey]);
        if (section === "english") {
            const source = payload?.translation_source;
            if (source === "auto_sync") {
                cfg.editedBadge.textContent = "Auto-Updated";
                cfg.editedBadge.classList.remove("edited");
                cfg.editedBadge.classList.add("auto-sync");
                cfg.editedBadge.hidden = false;
            } else if (source === "manual_edit" || isEdited) {
                cfg.editedBadge.textContent = "Manually Edited";
                cfg.editedBadge.classList.remove("auto-sync");
                cfg.editedBadge.classList.add("edited");
                cfg.editedBadge.hidden = false;
            } else {
                cfg.editedBadge.hidden = true;
            }
        } else {
            cfg.editedBadge.textContent = "Edited";
            cfg.editedBadge.hidden = !isEdited;
        }

        cfg.footerEl.hidden = !anyEdited;
        cfg.restoreEditBtn.hidden = !anyEdited;
    });
}

function renderResults(payload) {
    activeRecording = payload;
    syncSectionCards(payload);

    const durationLabel = formatDuration(payload.duration_seconds);
    const processingLabel = formatProcessingTime(payload.response_time);

    recordingDurationMeta.textContent = `Duration: ${durationLabel}`;
    responseTime.textContent = `API processing: ${processingLabel}`;

    const isPartial = Boolean(payload.error) || payload.status === "partial";
    resultStatusBadge.textContent = isPartial ? "Partial Result" : "Completed";
    resultStatusBadge.classList.toggle("status-partial", isPartial);
    resultStatusBadge.classList.toggle("status-success", !isPartial);

    if (payload.error) {
        setStatusMessage(processingStatus, payload.error, "error");
    } else {
        setStatusMessage(processingStatus, "Translation completed successfully!", "success");
    }

    resultsEmpty.hidden = true;
    resultsSection.hidden = false;
}

function updateUrlRecordingParam(recordingId) {
    const url = new URL(window.location.href);
    if (recordingId) {
        url.searchParams.set("recording", recordingId);
    } else {
        url.searchParams.delete("recording");
    }
    window.history.replaceState({}, "", url.toString());
}

function highlightActiveSidebarItem() {
    historyList.querySelectorAll(".history-item").forEach((item) => {
        item.classList.toggle("active", item.dataset.id === activeRecordingId);
    });
}

function closeAllDropdowns() {
    openDropdownId = null;
    historyList.querySelectorAll(".history-dropdown").forEach((menu) => {
        menu.hidden = true;
    });
    historyList.querySelectorAll(".history-item.menu-open").forEach((item) => {
        item.classList.remove("menu-open");
    });
}

function openMobileSidebar() {
    historySidebar.classList.add("open");
    sidebarBackdrop.hidden = false;
}

function closeMobileSidebar() {
    historySidebar.classList.remove("open");
    sidebarBackdrop.hidden = true;
}

function renderHistoryList(recordings) {
    historyList.innerHTML = "";
    openDropdownId = null;

    if (!recordings.length) {
        if (AUTH_ENABLED && !currentSession) {
            historyEmptyTitle.textContent = "Sign in to view history";
            historyEmptySubtitle.textContent =
                "Your recordings, transcripts, and translations are stored privately in your account.";
            sidebarAuthBtn.hidden = false;
            historyEmpty.hidden = false;
            return;
        }
        sidebarAuthBtn.hidden = true;
        const hasSearch = historySearchInput.value.trim().length > 0;
        historyEmptyTitle.textContent = hasSearch ? "No matching recordings" : "No recordings yet";
        historyEmptySubtitle.textContent = hasSearch
            ? "Try a different keyword from the title or transcript."
            : "Translated recordings are saved here automatically.";
        historyEmpty.hidden = false;
        return;
    }

    historyEmpty.hidden = true;

    const groups = {
        Today: [],
        Yesterday: [],
        "Previous 7 Days": [],
        Older: [],
    };

    recordings.forEach((rec) => {
        const dateObj = parseIsoDate(rec.created_at);
        const label = getDateGroupLabel(dateObj);
        groups[label].push({ rec, dateObj, label });
    });

    Object.entries(groups).forEach(([groupName, entries]) => {
        if (!entries.length) return;

        const groupEl = document.createElement("section");
        groupEl.className = "history-group";

        const heading = document.createElement("div");
        heading.className = "history-group-label";
        heading.textContent = groupName;
        groupEl.appendChild(heading);

        entries.forEach(({ rec, dateObj, label }) => {
            const item = document.createElement("div");
            item.className = "history-item";
            item.dataset.id = rec.id;
            if (rec.id === activeRecordingId) {
                item.classList.add("active");
            }

            const selectBtn = document.createElement("button");
            selectBtn.type = "button";
            selectBtn.className = "history-item-btn";
            selectBtn.addEventListener("click", () => loadRecordingById(rec.id));

            const titleSpan = document.createElement("span");
            titleSpan.className = "history-item-title";
            titleSpan.textContent = rec.title || rec.audio_filename || "Untitled Recording";

            const metaSpan = document.createElement("span");
            metaSpan.className = "history-item-meta";
            metaSpan.textContent = formatSidebarDate(dateObj, label);

            selectBtn.appendChild(titleSpan);
            selectBtn.appendChild(metaSpan);

            const menuTrigger = document.createElement("button");
            menuTrigger.type = "button";
            menuTrigger.className = "history-menu-trigger";
            menuTrigger.setAttribute("aria-label", `Actions for ${rec.title}`);
            menuTrigger.innerHTML = `
                <svg width="15" height="15" viewBox="0 0 24 24" fill="currentColor" aria-hidden="true">
                    <circle cx="5" cy="12" r="2"/>
                    <circle cx="12" cy="12" r="2"/>
                    <circle cx="19" cy="12" r="2"/>
                </svg>
            `;

            const dropdown = document.createElement("div");
            dropdown.className = "history-dropdown";
            dropdown.hidden = true;

            const renameBtn = document.createElement("button");
            renameBtn.type = "button";
            renameBtn.textContent = "Rename";
            renameBtn.addEventListener("click", (event) => {
                event.stopPropagation();
                closeAllDropdowns();
                openRenameModal(rec);
            });

            const deleteBtn = document.createElement("button");
            deleteBtn.type = "button";
            deleteBtn.className = "danger-action";
            deleteBtn.textContent = "Delete";
            deleteBtn.addEventListener("click", (event) => {
                event.stopPropagation();
                closeAllDropdowns();
                openDeleteModal(rec);
            });

            dropdown.appendChild(renameBtn);
            dropdown.appendChild(deleteBtn);

            menuTrigger.addEventListener("click", (event) => {
                event.stopPropagation();
                const willOpen = dropdown.hidden;
                closeAllDropdowns();
                if (willOpen) {
                    dropdown.hidden = false;
                    item.classList.add("menu-open");
                    openDropdownId = rec.id;
                }
            });

            item.appendChild(selectBtn);
            item.appendChild(menuTrigger);
            item.appendChild(dropdown);
            groupEl.appendChild(item);
        });

        historyList.appendChild(groupEl);
    });
}

async function fetchRecordings(searchQuery = "") {
    if (AUTH_ENABLED && !currentSession) {
        recordingsCache = [];
        renderHistoryList([]);
        return;
    }
    historyLoading.hidden = false;
    try {
        const params = new URLSearchParams();
        if (searchQuery.trim()) {
            params.set("q", searchQuery.trim());
        }
        const queryString = params.toString();
        const url = queryString ? `/api/recordings?${queryString}` : "/api/recordings";

        const response = await apiFetch(url);
        const data = await response.json();
        if (!response.ok) {
            throw new Error(data.error || "Failed to load recording history.");
        }

        recordingsCache = data.recordings || [];
        renderHistoryList(recordingsCache);
    } catch (error) {
        showToast(error.message || "Could not load history.", true);
    } finally {
        historyLoading.hidden = true;
    }
}

async function loadRecordingById(recordingId) {
    closeAllDropdowns();
    try {
        const response = await apiFetch(`/api/recordings/${encodeURIComponent(recordingId)}`);
        const data = await response.json();
        if (!response.ok || !data.recording) {
            throw new Error(data.error || "Could not load recording.");
        }

        const rec = data.recording;
        activeRecordingId = rec.id;
        selectedAudio = null;
        selectedDurationSeconds = rec.duration_seconds;
        processBtn.disabled = true;
        clearFileError();
        revokePreviewObjectUrl();

        viewingHistoryTitle.textContent = rec.title;
        viewingHistoryDate.textContent = formatFullDateTime(rec.created_at);
        viewingHistoryBanner.hidden = false;

        fileName.textContent = rec.audio_filename;
        audioPreview.onloadedmetadata = null;
        audioPreview.src = rec.audio_url;
        audioPreview.hidden = false;
        audioPreviewWrap.hidden = false;

        setStatusMessage(recordStatus, "Viewing saved recording");
        clearExportStatus();
        closeExportDropdown();
        resetAllEditors();
        renderResults(rec);
        if (!rec.error) {
            setStatusMessage(processingStatus, "Loaded saved translation from history.", "success");
        }

        updateUrlRecordingParam(rec.id);
        highlightActiveSidebarItem();
        closeMobileSidebar();
    } catch (error) {
        showToast(error.message || "Failed to open recording.", true);
    }
}

function openRenameModal(rec) {
    renameTargetId = rec.id;
    renameInput.value = rec.title || "";
    renameError.hidden = true;
    renameError.textContent = "";
    renameModal.hidden = false;
    setTimeout(() => {
        renameInput.focus();
        renameInput.select();
    }, 20);
}

function closeRenameModal() {
    renameTargetId = null;
    renameModal.hidden = true;
}

function openDeleteModal(rec) {
    deleteTargetId = rec.id;
    deleteModalMessage.textContent =
        `Delete "${rec.title}"? This will permanently remove the saved transcript, translation, and audio file.`;
    deleteModal.hidden = false;
}

function closeDeleteModal() {
    deleteTargetId = null;
    deleteModal.hidden = true;
}

async function startRecordingFlow() {
    if (AUTH_ENABLED && !(await getAccessToken())) {
        openAuthModal("signin", "Please sign in to record and save your translation history.");
        return;
    }
    try {
        if (!navigator.mediaDevices || !navigator.mediaDevices.getUserMedia) {
            throw new Error("Microphone recording is not supported here. Use localhost or HTTPS.");
        }

        const stream = await navigator.mediaDevices.getUserMedia({ audio: true });
        audioChunks = [];
        recordingSeconds = 0;
        recordingStartMs = Date.now();

        mediaRecorder = new MediaRecorder(stream);

        mediaRecorder.ondataavailable = (event) => {
            if (event.data.size > 0) {
                audioChunks.push(event.data);
            }
        };

        mediaRecorder.onstop = () => {
            clearInterval(recordingTimer);
            setRecordingVisualState(false);
            stream.getTracks().forEach((track) => track.stop());

            const elapsedSeconds = Number(
                Math.min(MAX_RECORDING_SECONDS, (Date.now() - recordingStartMs) / 1000).toFixed(2)
            );

            const audioBlob = new Blob(audioChunks, {
                type: mediaRecorder.mimeType,
            });

            const extension = audioBlob.type.includes("ogg")
                ? "ogg"
                : audioBlob.type.includes("mp4")
                    ? "m4a"
                    : "webm";

            const audioFile = new File(
                [audioBlob],
                `talktrans_recording.${extension}`,
                { type: audioBlob.type }
            );

            setSelectedAudio(audioFile, elapsedSeconds);
            setStatusMessage(recordStatus, "Recording completed. Ready to translate.", "success");
        };

        mediaRecorder.start();
        setRecordingVisualState(true);
        setStatusMessage(recordStatus, `Recording... 0 / ${MAX_RECORDING_SECONDS} seconds`);

        recordingTimer = setInterval(() => {
            recordingSeconds++;
            setStatusMessage(
                recordStatus,
                `Recording... ${recordingSeconds} / ${MAX_RECORDING_SECONDS} seconds`
            );

            if (recordingSeconds >= MAX_RECORDING_SECONDS) {
                if (mediaRecorder && mediaRecorder.state === "recording") {
                    mediaRecorder.stop();
                }
            }
        }, 1000);
    } catch (error) {
        setRecordingVisualState(false);
        setStatusMessage(recordStatus, error.message || "Could not access microphone.", "error");
    }
}

function stopRecordingFlow() {
    if (mediaRecorder && mediaRecorder.state === "recording") {
        mediaRecorder.stop();
        setRecordingVisualState(false);
    }
}

function handleSelectedFile(file) {
    if (!file) return;

    if (!ALLOWED_EXTENSIONS.test(file.name)) {
        showFileError("Unsupported audio format. Use WAV, MP3, M4A, WEBM, OGG, or FLAC.");
        processBtn.disabled = true;
        return;
    }

    if (file.size > MAX_FILE_SIZE_BYTES) {
        showFileError("File is larger than 15 MB.");
        processBtn.disabled = true;
        return;
    }

    setSelectedAudio(file, null);
    setStatusMessage(recordStatus, "Audio file selected. Ready to translate.");
}

/* Event Bindings */
recordBtn.addEventListener("click", startRecordingFlow);
stopBtn.addEventListener("click", stopRecordingFlow);

micOrbBtn.addEventListener("click", () => {
    if (mediaRecorder && mediaRecorder.state === "recording") {
        stopRecordingFlow();
    } else {
        startRecordingFlow();
    }
});

audioUpload.addEventListener("change", () => {
    handleSelectedFile(audioUpload.files[0]);
});

["dragenter", "dragover"].forEach((evtName) => {
    uploadDropzone.addEventListener(evtName, (event) => {
        event.preventDefault();
        event.stopPropagation();
        uploadDropzone.classList.add("drag-over");
    });
});

["dragleave", "drop"].forEach((evtName) => {
    uploadDropzone.addEventListener(evtName, (event) => {
        event.preventDefault();
        event.stopPropagation();
        uploadDropzone.classList.remove("drag-over");
    });
});

uploadDropzone.addEventListener("drop", (event) => {
    const file = event.dataTransfer?.files?.[0];
    if (file) {
        handleSelectedFile(file);
    }
});

processBtn.addEventListener("click", async () => {
    if (!selectedAudio) return;
    if (AUTH_ENABLED && !(await getAccessToken())) {
        openAuthModal("signin", "Please sign in to translate and save your recording.");
        return;
    }

    const formData = new FormData();
    formData.append("audio", selectedAudio);
    if (selectedDurationSeconds !== null && Number.isFinite(selectedDurationSeconds)) {
        formData.append("duration", String(selectedDurationSeconds));
    }

    processBtn.disabled = true;
    clearExportStatus();
    closeExportDropdown();
    resetAllEditors();
    setStatusMessage(processingStatus, "Processing your audio with Sarvam AI...");
    resultsSection.hidden = true;
    resultsEmpty.hidden = false;

    try {
        const response = await apiFetch("/transcribe", {
            method: "POST",
            body: formData,
        });

        const data = await response.json();
        if (!response.ok) {
            throw new Error(data.error || "Translation failed.");
        }

        const saved = data.recording || null;
        if (saved) {
            activeRecordingId = saved.id;
            updateUrlRecordingParam(saved.id);
            viewingHistoryTitle.textContent = saved.title;
            viewingHistoryDate.textContent = formatFullDateTime(saved.created_at);
            viewingHistoryBanner.hidden = false;
        }

        renderResults(
            saved || {
                codemix: data.codemix,
                english: data.english,
                original_codemix: data.codemix,
                original_english: data.english,
                is_codemix_edited: false,
                is_english_edited: false,
                duration_seconds: selectedDurationSeconds,
                response_time: data.response_time,
                status: data.error ? "partial" : "completed",
                error: data.error,
            }
        );

        await fetchRecordings(historySearchInput.value);
        showToast("Recording translated and saved to history.");
    } catch (error) {
        setStatusMessage(processingStatus, error.message || "Translation failed.", "error");
        showToast(error.message || "Translation failed.", true);
    } finally {
        processBtn.disabled = !selectedAudio;
    }
});

document.querySelectorAll(".copy-btn").forEach((button) => {
    button.addEventListener("click", async () => {
        const target = document.getElementById(button.dataset.target);
        if (!target) return;

        try {
            await navigator.clipboard.writeText(target.textContent);
            const originalText = button.textContent;
            button.textContent = "Copied!";
            setTimeout(() => {
                button.textContent = originalText;
            }, 1500);
        } catch {
            button.textContent = "Copy failed";
        }
    });
});

newRecordingBtn.addEventListener("click", resetToNewRecording);
mobileNewBtn.addEventListener("click", resetToNewRecording);
backToNewBtn.addEventListener("click", resetToNewRecording);
clearResultsBtn.addEventListener("click", resetToNewRecording);

openSidebarBtn.addEventListener("click", openMobileSidebar);
closeSidebarBtn.addEventListener("click", closeMobileSidebar);
sidebarBackdrop.addEventListener("click", closeMobileSidebar);

historySearchInput.addEventListener("input", () => {
    clearSearchBtn.hidden = historySearchInput.value.length === 0;
    clearTimeout(searchDebounceTimer);
    searchDebounceTimer = setTimeout(() => {
        fetchRecordings(historySearchInput.value);
    }, 180);
});

clearSearchBtn.addEventListener("click", () => {
    historySearchInput.value = "";
    clearSearchBtn.hidden = true;
    fetchRecordings("");
    historySearchInput.focus();
});

renameForm.addEventListener("submit", async (event) => {
    event.preventDefault();
    if (!renameTargetId) return;

    const newTitle = renameInput.value.trim();
    if (!newTitle) {
        renameError.textContent = "Please enter a non-empty title.";
        renameError.hidden = false;
        return;
    }

    try {
        const response = await apiFetch(`/api/recordings/${encodeURIComponent(renameTargetId)}`, {
            method: "PATCH",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({ title: newTitle }),
        });
        const data = await response.json();
        if (!response.ok) {
            throw new Error(data.error || "Could not rename recording.");
        }

        if (activeRecordingId === renameTargetId && data.recording) {
            viewingHistoryTitle.textContent = data.recording.title;
        }

        closeRenameModal();
        await fetchRecordings(historySearchInput.value);
        showToast("Recording title updated.");
    } catch (error) {
        renameError.textContent = error.message;
        renameError.hidden = false;
    }
});

cancelRenameBtn.addEventListener("click", closeRenameModal);

confirmDeleteBtn.addEventListener("click", async () => {
    if (!deleteTargetId) return;
    const targetId = deleteTargetId;

    confirmDeleteBtn.disabled = true;
    try {
        const response = await apiFetch(`/api/recordings/${encodeURIComponent(targetId)}`, {
            method: "DELETE",
        });
        const data = await response.json();
        if (!response.ok) {
            throw new Error(data.error || "Could not delete recording.");
        }

        closeDeleteModal();
        if (activeRecordingId === targetId) {
            resetToNewRecording();
        }
        await fetchRecordings(historySearchInput.value);
        showToast("Recording deleted.");
    } catch (error) {
        showToast(error.message || "Delete failed.", true);
    } finally {
        confirmDeleteBtn.disabled = false;
    }
});

cancelDeleteBtn.addEventListener("click", closeDeleteModal);

renameModal.addEventListener("click", (event) => {
    if (event.target === renameModal) closeRenameModal();
});

deleteModal.addEventListener("click", (event) => {
    if (event.target === deleteModal) closeDeleteModal();
});

Object.entries(SECTION_UI).forEach(([section, cfg]) => {
    cfg.editBtn.addEventListener("click", () => {
        if (cfg.editorWrap.hidden) {
            openEditor(section);
        } else {
            closeEditor(section);
        }
    });

    cfg.editorEl.addEventListener("input", () => {
        updateUnsavedIndicator(section);
        if (!cfg.errorEl.hidden && cfg.editorEl.value.trim()) {
            cfg.errorEl.hidden = true;
        }
    });

    cfg.saveBtn.addEventListener("click", () => saveSectionEdit(section));
    cfg.cancelBtn.addEventListener("click", () => closeEditor(section));
    cfg.restoreBtn.addEventListener("click", () => openRestoreModal());
    cfg.restoreEditBtn.addEventListener("click", () => openRestoreModal());
});

restoreAllBtn.addEventListener("click", () => openRestoreModal());
retrySyncBtn.addEventListener("click", retryTranslationSync);

confirmRestoreBtn.addEventListener("click", async () => {
    if (!restoreTargetSection || !activeRecordingId) return;
    const section = restoreTargetSection;

    confirmRestoreBtn.disabled = true;
    try {
        const response = await apiFetch(
            `/api/recordings/${encodeURIComponent(activeRecordingId)}/restore`,
            {
                method: "POST",
                headers: { "Content-Type": "application/json" },
                body: JSON.stringify({ section }),
            }
        );
        const data = await response.json();
        if (!response.ok || !data.recording) {
            throw new Error(data.error || "Could not restore original output.");
        }

        closeRestoreModal();
        resetAllEditors();
        renderResults(data.recording);
        await fetchRecordings(historySearchInput.value);
        showToast("Original transcript and translation restored.");
    } catch (error) {
        showToast(error.message || "Restore failed.", true);
    } finally {
        confirmRestoreBtn.disabled = false;
    }
});

cancelRestoreBtn.addEventListener("click", closeRestoreModal);

restoreModal.addEventListener("click", (event) => {
    if (event.target === restoreModal) closeRestoreModal();
});

exportDocsBtn.addEventListener("click", (event) => {
    event.stopPropagation();
    if (isExporting) return;
    const willOpen = exportDropdown.hidden;
    closeAllDropdowns();
    exportDropdown.hidden = !willOpen;
    exportDocsBtn.setAttribute("aria-expanded", String(willOpen));
});

exportPdfBtn.addEventListener("click", () => exportCurrentRecording("pdf"));
exportDocxBtn.addEventListener("click", () => exportCurrentRecording("docx"));

document.addEventListener("click", (event) => {
    if (openDropdownId && !event.target.closest(".history-item")) {
        closeAllDropdowns();
    }
    if (!exportDropdown.hidden && !event.target.closest(".export-menu-wrapper")) {
        closeExportDropdown();
    }
});

async function handleLogout() {
    if (!supabaseClient) return;
    await supabaseClient.auth.signOut();
    currentSession = null;
    recordingsCache = [];
    resetToNewRecording();
    updateAuthUI();
    renderHistoryList([]);
    showToast("You have been logged out.");
    openAuthModal("signin");
}

tabSignIn.addEventListener("click", () => setAuthMode("signin"));
tabSignUp.addEventListener("click", () => setAuthMode("signup"));
forgotPasswordLink.addEventListener("click", () => setAuthMode("forgot", authEmail.value.trim()));
backToSignInBtn.addEventListener("click", () => setAuthMode("signin", authEmail.value.trim()));
closeAuthModalBtn.addEventListener("click", closeAuthModal);
openAuthBtn.addEventListener("click", () => openAuthModal("signin"));
sidebarAuthBtn.addEventListener("click", () => openAuthModal("signin"));
logoutBtn.addEventListener("click", handleLogout);

mobileAuthBtn.addEventListener("click", () => {
    if (currentSession) {
        handleLogout();
    } else {
        openAuthModal("signin");
    }
});

authModal.addEventListener("click", (event) => {
    if (event.target === authModal && authMode !== "recovery") {
        closeAuthModal();
    }
});

resendConfirmLink.addEventListener("click", async () => {
    if (!supabaseClient) return;
    const email = (authEmail.value || lastSignupEmail || "").trim();
    if (!email) {
        showAuthError("Enter your email address first.");
        return;
    }
    clearAuthMessages();
    const { error } = await supabaseClient.auth.resend({
        type: "signup",
        email,
        options: { emailRedirectTo: window.location.origin },
    });
    if (error) {
        showAuthError(error.message);
        return;
    }
    showAuthSuccess("Confirmation email resent. Please check your inbox.");
});

authForm.addEventListener("submit", async (event) => {
    event.preventDefault();
    if (!supabaseClient) return;

    clearAuthMessages();
    const email = authEmail.value.trim();
    const password = authPassword.value;
    const confirmPass = authConfirmPassword.value;

    if (authMode === "signup" || authMode === "recovery") {
        if (password.length < 6) {
            showAuthError("Password must be at least 6 characters.");
            return;
        }
        if (password !== confirmPass) {
            showAuthError("Passwords do not match.");
            return;
        }
    }

    authSubmitBtn.disabled = true;
    try {
        if (authMode === "signin") {
            const { data, error } = await supabaseClient.auth.signInWithPassword({
                email,
                password,
            });
            if (error) {
                if (error.message && error.message.toLowerCase().includes("confirm")) {
                    lastSignupEmail = email;
                    resendConfirmLink.hidden = false;
                }
                throw error;
            }
            currentSession = data.session;
            updateAuthUI();
            closeAuthModal();
            await fetchRecordings(historySearchInput.value);
            showToast("Signed in successfully!");
        } else if (authMode === "signup") {
            const { data, error } = await supabaseClient.auth.signUp({
                email,
                password,
                options: {
                    emailRedirectTo: window.location.origin,
                },
            });
            if (error) throw error;

            if (data.user && Array.isArray(data.user.identities) && data.user.identities.length === 0) {
                showAuthError("An account with this email already exists. Please sign in instead.");
                return;
            }

            if (data.session) {
                currentSession = data.session;
                updateAuthUI();
                closeAuthModal();
                await fetchRecordings(historySearchInput.value);
                showToast("Account created and signed in!");
            } else {
                lastSignupEmail = email;
                resendConfirmLink.hidden = false;
                showAuthSuccess(
                    "Account created! Check your email inbox and click the confirmation link, then sign in."
                );
            }
        } else if (authMode === "forgot") {
            const { error } = await supabaseClient.auth.resetPasswordForEmail(email, {
                redirectTo: window.location.origin,
            });
            if (error) throw error;
            showAuthSuccess(
                "Password reset link sent! Check your email inbox (or spam folder) and open the link."
            );
        } else if (authMode === "recovery") {
            const { error } = await supabaseClient.auth.updateUser({ password });
            if (error) throw error;
            const cleanUrl = new URL(window.location.href);
            cleanUrl.hash = "";
            cleanUrl.searchParams.delete("code");
            cleanUrl.searchParams.delete("type");
            window.history.replaceState({}, "", cleanUrl.toString());

            const { data } = await supabaseClient.auth.getSession();
            currentSession = data?.session || null;
            updateAuthUI();
            closeAuthModal();
            await fetchRecordings(historySearchInput.value);
            showToast("Password updated successfully!");
        }
    } catch (error) {
        showAuthError(error.message || "Authentication failed. Please try again.");
    } finally {
        authSubmitBtn.disabled = false;
    }
});

document.addEventListener("keydown", (event) => {
    if (event.key === "Escape") {
        closeAllDropdowns();
        closeExportDropdown();
        if (!renameModal.hidden) closeRenameModal();
        if (!deleteModal.hidden) closeDeleteModal();
        if (!restoreModal.hidden) closeRestoreModal();
        if (!authModal.hidden && authMode !== "recovery") closeAuthModal();
        closeMobileSidebar();
    }
});

window.addEventListener("DOMContentLoaded", async () => {
    if (TALKTRANS_CONFIG.configError) {
        showToast(TALKTRANS_CONFIG.configError, true);
        return;
    }

    if (AUTH_ENABLED && supabaseClient) {
        const isRecoveryUrl =
            window.location.hash.includes("type=recovery") ||
            new URLSearchParams(window.location.search).get("type") === "recovery";

        const { data } = await supabaseClient.auth.getSession();
        currentSession = data?.session || null;
        updateAuthUI();

        supabaseClient.auth.onAuthStateChange(async (event, session) => {
            currentSession = session || null;
            updateAuthUI();

            if (event === "PASSWORD_RECOVERY") {
                openAuthModal("recovery");
                return;
            }

            if (event === "SIGNED_IN") {
                if (window.location.hash.includes("access_token") || new URLSearchParams(window.location.search).has("code")) {
                    const cleanUrl = new URL(window.location.href);
                    cleanUrl.hash = "";
                    cleanUrl.searchParams.delete("code");
                    window.history.replaceState({}, "", cleanUrl.toString());
                }
                if (!authModal.hidden && authMode !== "recovery") {
                    closeAuthModal();
                }
                await fetchRecordings(historySearchInput.value);
            } else if (event === "SIGNED_OUT") {
                recordingsCache = [];
                renderHistoryList([]);
            }
        });

        if (isRecoveryUrl) {
            openAuthModal("recovery");
            return;
        }

        if (!currentSession) {
            renderHistoryList([]);
            openAuthModal("signin");
            return;
        }
    }

    await fetchRecordings();
    const initialRecordingId = new URLSearchParams(window.location.search).get("recording");
    if (initialRecordingId) {
        if (recordingsCache.some((item) => item.id === initialRecordingId)) {
            await loadRecordingById(initialRecordingId);
        } else {
            updateUrlRecordingParam(null);
        }
    }
});


import mimetypes
import os
import tempfile
from pathlib import Path

from flask import Flask, jsonify, render_template, request, send_file
from werkzeug.utils import secure_filename

from export_service import (
    build_export_filename,
    generate_docx_bytes,
    generate_pdf_bytes,
)
from sarvam_service import transcribe_audio, translate_codemix_to_english
from storage import (
    delete_recording,
    extract_audio_duration,
    get_recording,
    get_recording_audio,
    init_db,
    list_recordings,
    rename_recording,
    restore_recording_original,
    save_recording,
    update_recording_transcript,
)

app = Flask(
    __name__,
    template_folder="../templates",
    static_folder="../static"
)

app.config["MAX_CONTENT_LENGTH"] = 15 * 1024 * 1024

ALLOWED_EXTENSIONS = {
    "wav", "mp3", "m4a", "webm", "ogg", "flac"
}

AUDIO_MIME_TYPES = {
    ".wav": "audio/wav",
    ".mp3": "audio/mpeg",
    ".m4a": "audio/mp4",
    ".webm": "audio/webm",
    ".ogg": "audio/ogg",
    ".flac": "audio/flac",
}

init_db()


def allowed_file(filename):
    return (
        "." in filename
        and filename.rsplit(".", 1)[1].lower() in ALLOWED_EXTENSIONS
    )


@app.route("/")
def home():
    return render_template("index.html")


@app.route("/transcribe", methods=["POST"])
def transcribe():

    if "audio" not in request.files:
        return jsonify({"error": "No audio file was received."}), 400

    audio = request.files["audio"]

    if not audio.filename:
        return jsonify({"error": "Please select or record an audio file."}), 400

    if not allowed_file(audio.filename):
        return jsonify({"error": "Unsupported audio format."}), 400

    suffix = Path(secure_filename(audio.filename)).suffix.lower()

    if not suffix:
        suffix = ".wav"

    original_filename = secure_filename(audio.filename) or f"recording{suffix}"
    client_duration = request.form.get("duration")
    temp_path = None

    try:
        with tempfile.NamedTemporaryFile(
            delete=False,
            suffix=suffix
        ) as temp_audio:
            temp_path = temp_audio.name
            audio.save(temp_path)

        results = transcribe_audio(temp_path)
        duration_seconds = extract_audio_duration(temp_path, client_duration)

        recording = save_recording(
            source_audio_path=temp_path,
            audio_filename=original_filename,
            suffix=suffix,
            codemix=results.get("codemix"),
            english=results.get("english"),
            duration_seconds=duration_seconds,
            processing_time=results.get("response_time"),
            error_message=results.get("error"),
        )

        return jsonify({
            **results,
            "recording": recording,
        })

    except ValueError as error:
        return jsonify({"error": str(error)}), 500

    except RuntimeError as error:
        return jsonify({"error": str(error)}), 502

    except Exception:
        app.logger.exception("Unexpected transcription error")
        return jsonify({
            "error": "Something went wrong while processing the audio."
        }), 500

    finally:
        if temp_path and os.path.exists(temp_path):
            os.remove(temp_path)


@app.route("/api/recordings", methods=["GET"])
def api_list_recordings():
    query = request.args.get("q", "")
    recordings = list_recordings(search_query=query)
    return jsonify({"recordings": recordings})


@app.route("/api/recordings/<recording_id>", methods=["GET"])
def api_get_recording(recording_id):
    recording = get_recording(recording_id)
    if not recording:
        return jsonify({"error": "Recording not found."}), 404
    return jsonify({"recording": recording})


@app.route("/api/recordings/<recording_id>/audio", methods=["GET"])
def api_get_recording_audio(recording_id):
    audio_path, audio_filename = get_recording_audio(recording_id)
    if not audio_path:
        return jsonify({"error": "Audio file not found."}), 404

    mimetype = AUDIO_MIME_TYPES.get(audio_path.suffix.lower())
    if not mimetype:
        mimetype, _ = mimetypes.guess_type(str(audio_path))

    return send_file(
        audio_path,
        mimetype=mimetype or "application/octet-stream",
        as_attachment=False,
        download_name=audio_filename,
        conditional=True,
    )


@app.route("/api/recordings/<recording_id>", methods=["PATCH"])
def api_rename_recording(recording_id):
    payload = request.get_json(silent=True) or {}
    if "title" not in payload:
        return jsonify({"error": "Title is required."}), 400

    try:
        recording = rename_recording(recording_id, payload.get("title"))
    except ValueError as error:
        return jsonify({"error": str(error)}), 400

    if not recording:
        return jsonify({"error": "Recording not found."}), 404

    return jsonify({"recording": recording})


@app.route("/api/recordings/<recording_id>", methods=["DELETE"])
def api_delete_recording(recording_id):
    deleted = delete_recording(recording_id)
    if not deleted:
        return jsonify({"error": "Recording not found."}), 404
    return jsonify({"deleted": True, "id": recording_id})


@app.route("/api/recordings/<recording_id>/transcript", methods=["PATCH"])
def api_update_recording_transcript(recording_id):
    if not recording_id or len(recording_id) > 64 or not recording_id.isalnum():
        return jsonify({"error": "Valid recording ID is required."}), 400

    payload = request.get_json(silent=True) or {}
    section = str(payload.get("section") or "").strip()
    text = payload.get("text")

    try:
        recording = update_recording_transcript(
            recording_id,
            section,
            text,
            translation_source="manual_edit",
        )
    except ValueError as error:
        return jsonify({"error": str(error)}), 400

    if not recording:
        return jsonify({"error": "Recording not found."}), 404

    if section == "english":
        return jsonify({"recording": recording, "sync_status": "manual"})

    # Automatically regenerate English translation from the complete edited transcript.
    try:
        translated_english = translate_codemix_to_english(recording["codemix"])
        if not translated_english:
            raise RuntimeError("Empty translation returned.")
        synced_recording = update_recording_transcript(
            recording_id,
            "english",
            translated_english,
            translation_source="auto_sync",
        )
        return jsonify({"recording": synced_recording, "sync_status": "synced"})
    except (ValueError, RuntimeError) as error:
        app.logger.warning("Translation sync failed for %s: %s", recording_id, error)
        return jsonify({
            "recording": recording,
            "sync_status": "failed",
            "sync_error": (
                "Could not update English translation automatically. "
                "Your edited transcript was saved—click Retry Translation to try again."
            ),
        })


@app.route("/api/recordings/<recording_id>/sync-translation", methods=["POST"])
def api_sync_recording_translation(recording_id):
    if not recording_id or len(recording_id) > 64 or not recording_id.isalnum():
        return jsonify({"error": "Valid recording ID is required."}), 400

    recording = get_recording(recording_id)
    if not recording:
        return jsonify({"error": "Recording not found."}), 404

    transcript_text = (recording.get("codemix") or "").strip()
    if not transcript_text:
        return jsonify({"error": "Transcript is empty; nothing to translate."}), 400

    try:
        translated_english = translate_codemix_to_english(transcript_text)
        if not translated_english:
            raise RuntimeError("Empty translation returned.")
        synced_recording = update_recording_transcript(
            recording_id,
            "english",
            translated_english,
            translation_source="auto_sync",
        )
        return jsonify({"recording": synced_recording, "sync_status": "synced"})
    except (ValueError, RuntimeError) as error:
        app.logger.warning("Retry translation sync failed for %s: %s", recording_id, error)
        return jsonify({
            "error": "Translation service failed. Previous English translation was kept."
        }), 502


@app.route("/api/recordings/<recording_id>/restore", methods=["POST"])
def api_restore_recording_original(recording_id):
    if not recording_id or len(recording_id) > 64 or not recording_id.isalnum():
        return jsonify({"error": "Valid recording ID is required."}), 400

    payload = request.get_json(silent=True) or {}
    section = str(payload.get("section") or "all").strip()

    try:
        recording = restore_recording_original(recording_id, section)
    except ValueError as error:
        return jsonify({"error": str(error)}), 400

    if not recording:
        return jsonify({"error": "Recording not found."}), 404

    return jsonify({"recording": recording})


def _resolve_export_recording():
    """Extract and validate recording_id from query params or JSON/form body."""
    if request.method == "GET":
        recording_id = request.args.get("recording_id", "")
    else:
        payload = request.get_json(silent=True) or {}
        recording_id = payload.get("recording_id") or request.form.get("recording_id", "")

    recording_id = str(recording_id).strip()
    if not recording_id or len(recording_id) > 64 or not recording_id.isalnum():
        return None, (jsonify({"error": "Valid recording ID is required."}), 400)

    recording = get_recording(recording_id)
    if not recording:
        return None, (jsonify({"error": "Recording not found."}), 404)

    return recording, None


@app.route("/export/pdf", methods=["GET", "POST"])
def export_pdf():
    recording, error_response = _resolve_export_recording()
    if error_response:
        return error_response

    try:
        pdf_buffer = generate_pdf_bytes(recording)
        filename = build_export_filename(recording, "pdf")
        return send_file(
            pdf_buffer,
            mimetype="application/pdf",
            as_attachment=True,
            download_name=filename,
        )
    except Exception:
        app.logger.exception("PDF export failed")
        return jsonify({"error": "Could not generate PDF document."}), 500


@app.route("/export/docx", methods=["GET", "POST"])
def export_docx():
    recording, error_response = _resolve_export_recording()
    if error_response:
        return error_response

    try:
        docx_buffer = generate_docx_bytes(recording)
        filename = build_export_filename(recording, "docx")
        return send_file(
            docx_buffer,
            mimetype=(
                "application/vnd.openxmlformats-officedocument."
                "wordprocessingml.document"
            ),
            as_attachment=True,
            download_name=filename,
        )
    except Exception:
        app.logger.exception("DOCX export failed")
        return jsonify({"error": "Could not generate Word document."}), 500


@app.errorhandler(413)
def file_too_large(error):
    return jsonify({
        "error": "Audio file is too large. Maximum upload size is 15 MB."
    }), 413


if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))
    debug = os.environ.get("FLASK_DEBUG", "").strip().lower() in ("1", "true", "yes")
    app.run(host="0.0.0.0", port=port, debug=debug)

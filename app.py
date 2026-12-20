import os
import uuid
import subprocess
import tempfile
from pathlib import Path

import cv2
import numpy as np
from flask import Flask, render_template, request, send_from_directory, flash, redirect, url_for
from werkzeug.utils import secure_filename

# Library algoritma buatan tim PressVid.
# Modul ini hanya mengolah warna pada setiap frame video.
from pressvid_compressor import PRESETS, compress_frame

BASE_DIR = Path(__file__).resolve().parent
UPLOAD_DIR = BASE_DIR / "uploads"
OUTPUT_DIR = BASE_DIR / "outputs"
ALLOWED_EXTENSIONS = {"mp4"}
MAX_FILE_SIZE = 500 * 1024 * 1024  # 500 MB
ENCODING_TIMEOUT_SECONDS = 60 * 60

UPLOAD_DIR.mkdir(exist_ok=True)
OUTPUT_DIR.mkdir(exist_ok=True)

app = Flask(__name__)
app.secret_key = os.environ.get("PRESSVID_SECRET", "change-this-development-key")
app.config["MAX_CONTENT_LENGTH"] = MAX_FILE_SIZE


def allowed_file(filename):
    return "." in filename and filename.rsplit(".", 1)[1].lower() in ALLOWED_EXTENSIONS


def human_size(size):
    value = float(size)
    for unit in ("B", "KB", "MB", "GB"):
        if value < 1024 or unit == "GB":
            return f"{value:.2f} {unit}"
        value /= 1024
    return f"{value:.2f} GB"


def read_ffmpeg_error(log_file):
    log_file.seek(0)
    message = log_file.read().decode("utf-8", errors="replace").strip()
    return message[-2000:] if message else "FFmpeg tidak memberikan keterangan kesalahan."


def compress_video_with_pressvid_algorithm(input_path, output_path, preset):
    """Jalankan alur video: baca frame -> algoritma PressVid -> encoding MP4.

    Pembagian tugas:
    - OpenCV: membaca/mendekode frame dari video sumber.
    - pressvid_compressor.py: menjalankan algoritma kuantisasi warna buatan tim.
    - FFmpeg: encoding frame hasil algoritma menjadi H.264 dan muxing ke MP4.
      Audio sumber disalin tanpa proses kompresi ulang.
    """
    capture = cv2.VideoCapture(str(input_path))
    if not capture.isOpened():
        capture.release()
        raise ValueError("Video tidak dapat dibaca. Pastikan file MP4 valid.")

    width = int(capture.get(cv2.CAP_PROP_FRAME_WIDTH))
    height = int(capture.get(cv2.CAP_PROP_FRAME_HEIGHT))
    fps = float(capture.get(cv2.CAP_PROP_FPS))

    if width <= 0 or height <= 0:
        capture.release()
        raise ValueError("Resolusi video tidak dapat dibaca.")
    if not np.isfinite(fps) or fps <= 0:
        fps = 30.0

    # H.264 dengan format yuv420p memerlukan ukuran frame genap.
    # Jika ganjil, tambahkan satu baris/kolom di bagian tepi.
    output_width = width + (width % 2)
    output_height = height + (height % 2)
    bits = preset["bits_per_channel"]

    # FFmpeg menerima frame dari stdin, lalu melakukan encoding H.264.
    # Input kedua digunakan untuk mengambil audio asli dan memasukkannya ke MP4.
    ffmpeg_command = [
        "ffmpeg",
        "-hide_banner",
        "-loglevel", "error",
        "-y",
        "-f", "rawvideo",
        "-vcodec", "rawvideo",
        "-pix_fmt", "bgr24",
        "-s:v", f"{output_width}x{output_height}",
        "-r", f"{fps:.6f}",
        "-i", "pipe:0",
        "-i", str(input_path),
        "-map", "0:v:0",
        "-map", "1:a?",
        "-c:v", "libx264",
        "-preset", "medium",
        "-crf", "26",
        "-pix_fmt", "yuv420p",
        "-c:a", "copy",
        "-movflags", "+faststart",
        "-shortest",
        str(output_path),
    ]

    processed_frames = 0
    process = None

    try:
        # Log ditulis ke file sementara agar pesan error FFmpeg tidak memenuhi
        # buffer ketika frame sedang dikirim melalui stdin.
        with tempfile.TemporaryFile(mode="w+b") as log_file:
            process = subprocess.Popen(
                ffmpeg_command,
                stdin=subprocess.PIPE,
                stdout=subprocess.DEVNULL,
                stderr=log_file,
            )

            try:
                while True:
                    has_frame, frame = capture.read()
                    if not has_frame:
                        break

                    # BAGIAN ALGORITMA KOMPRESI BUATAN SENDIRI:
                    # frame diproses oleh fungsi dari pressvid_compressor.py.
                    processed_frame = compress_frame(frame, bits)

                    # Penyesuaian ukuran frame untuk kebutuhan encoder, bukan
                    # algoritma kompresi utama.
                    if output_width != width or output_height != height:
                        processed_frame = np.pad(
                            processed_frame,
                            (
                                (0, output_height - height),
                                (0, output_width - width),
                                (0, 0),
                            ),
                            mode="edge",
                        )

                    process.stdin.write(
                        np.ascontiguousarray(processed_frame).tobytes()
                    )
                    processed_frames += 1

                process.stdin.close()
                return_code = process.wait(timeout=ENCODING_TIMEOUT_SECONDS)

            except (BrokenPipeError, OSError):
                if process.poll() is None:
                    process.kill()
                process.wait()
                raise RuntimeError(read_ffmpeg_error(log_file))
            except subprocess.TimeoutExpired:
                process.kill()
                process.wait()
                raise TimeoutError("Proses encoding melebihi batas waktu satu jam.")
            except Exception:
                if process.poll() is None:
                    process.kill()
                process.wait()
                raise

            if return_code != 0:
                raise RuntimeError(read_ffmpeg_error(log_file))

    finally:
        capture.release()
        if process is not None and process.poll() is None:
            process.kill()
            process.wait()

    if processed_frames == 0:
        raise ValueError("Tidak ada frame video yang berhasil dibaca.")
    if not output_path.is_file() or output_path.stat().st_size == 0:
        raise RuntimeError("FFmpeg tidak menghasilkan file MP4.")

    return processed_frames


@app.route("/", methods=["GET"])
def index():
    return render_template("index.html")


@app.route("/compress", methods=["POST"])
def compress():
    uploaded = request.files.get("video")
    preset_key = request.form.get("preset", "balanced")

    if not uploaded or uploaded.filename == "":
        flash("Pilih file video MP4 terlebih dahulu.", "error")
        return redirect(url_for("index"))

    if not allowed_file(uploaded.filename):
        flash("Format belum didukung. Silakan unggah video MP4.", "error")
        return redirect(url_for("index"))

    if preset_key not in PRESETS:
        preset_key = "balanced"

    original_name = secure_filename(uploaded.filename) or "video.mp4"
    job_id = uuid.uuid4().hex
    input_path = UPLOAD_DIR / f"{job_id}.mp4"
    output_name = f"PressVid_{job_id[:8]}.mp4"
    output_path = OUTPUT_DIR / output_name
    settings = PRESETS[preset_key]

    uploaded.save(input_path)
    original_size = input_path.stat().st_size

    try:
        frame_count = compress_video_with_pressvid_algorithm(
            input_path, output_path, settings
        )
        compressed_size = output_path.stat().st_size
        reduction = (
            (original_size - compressed_size) / original_size * 100
            if original_size else 0
        )

        return render_template(
            "result.html",
            original_name=original_name,
            output_name=output_name,
            original_size=human_size(original_size),
            compressed_size=human_size(compressed_size),
            reduction=f"{reduction:.1f}",
            preset_label=settings["label"],
            algorithm_label=settings["algorithm_label"],
            algorithm_description=settings["description"],
            frame_count=frame_count,
            smaller=compressed_size < original_size,
        )

    except FileNotFoundError:
        output_path.unlink(missing_ok=True)
        flash(
            "FFmpeg belum ditemukan. Instal FFmpeg dan pastikan sudah masuk PATH Windows.",
            "error",
        )
        return redirect(url_for("index"))
    except TimeoutError as error:
        output_path.unlink(missing_ok=True)
        flash(str(error), "error")
        return redirect(url_for("index"))
    except (TypeError, ValueError, RuntimeError) as error:
        output_path.unlink(missing_ok=True)
        app.logger.warning("PressVid compression failed: %s", error)
        flash(f"Kompresi gagal: {error}", "error")
        return redirect(url_for("index"))
    finally:
        input_path.unlink(missing_ok=True)


@app.route("/download/<filename>")
def download(filename):
    # Hanya file hasil kompresi yang berada di folder outputs yang dapat diunduh.
    safe_name = secure_filename(filename)
    if safe_name != filename or not (OUTPUT_DIR / safe_name).is_file():
        flash("File hasil tidak ditemukan. Silakan kompres ulang.", "error")
        return redirect(url_for("index"))
    return send_from_directory(OUTPUT_DIR, safe_name, as_attachment=True)


@app.errorhandler(413)
def too_large(_error):
    flash("Ukuran file terlalu besar. Batas unggahan adalah 500 MB.", "error")
    return redirect(url_for("index"))


if __name__ == "__main__":
    app.run(debug=False)

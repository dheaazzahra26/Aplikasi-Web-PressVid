const input = document.getElementById("videoInput");
const dropZone = document.getElementById("dropZone");
const selectedFile = document.getElementById("selectedFile");
const uploadTitle = document.getElementById("uploadTitle");
const uploadSubtitle = document.getElementById("uploadSubtitle");
const fileName = document.getElementById("fileName");
const fileSize = document.getElementById("fileSize");
const removeFile = document.getElementById("removeFile");
const form = document.getElementById("compressForm");
const submitButton = document.getElementById("submitButton");

function showFile(file) {
  if (!file) return;
  if (!file.name.toLowerCase().endsWith(".mp4")) {
    alert("Format belum didukung. Silakan pilih video MP4.");
    input.value = "";
    return;
  }
  if (file.size > 500 * 1024 * 1024) {
    alert("Ukuran file maksimal 500 MB.");
    input.value = "";
    return;
  }
  fileName.textContent = file.name;
  fileSize.textContent = (file.size / (1024 * 1024)).toFixed(2) + " MB";
  selectedFile.hidden = false;
  uploadTitle.textContent = "Video siap diproses";
  uploadSubtitle.textContent = "File berhasil dipilih.";
}
input.addEventListener("change", () => showFile(input.files[0]));
removeFile.addEventListener("click", () => {
  input.value = "";
  selectedFile.hidden = true;
  uploadTitle.textContent = "Tarik video ke sini";
  uploadSubtitle.textContent = "atau klik untuk memilih file dari perangkat kamu";
});
["dragenter", "dragover"].forEach(eventName => {
  dropZone.addEventListener(eventName, event => {
    event.preventDefault();
    dropZone.classList.add("dragover");
  });
});
["dragleave", "drop"].forEach(eventName => {
  dropZone.addEventListener(eventName, event => {
    event.preventDefault();
    dropZone.classList.remove("dragover");
  });
});
dropZone.addEventListener("drop", event => {
  const file = event.dataTransfer.files[0];
  if (file) {
    const transfer = new DataTransfer();
    transfer.items.add(file);
    input.files = transfer.files;
    showFile(file);
  }
});
document.querySelectorAll(".quality-option input").forEach(radio => {
  radio.addEventListener("change", () => {
    document.querySelectorAll(".quality-option").forEach(option => option.classList.remove("chosen"));
    radio.closest(".quality-option").classList.add("chosen");
  });
});
form.addEventListener("submit", event => {
  if (!input.files.length) {
    event.preventDefault();
    alert("Pilih video MP4 terlebih dahulu.");
    return;
  }
  submitButton.disabled = true;
  submitButton.innerHTML = "Sedang memproses video... <span>⏳</span>";
});

/**
 * Penerima Masukan Soilmatch -> Google Sheets.
 * Cara pakai:
 * 1. Buat Google Sheet baru, buka Extensions > Apps Script, tempel isi file ini.
 * 2. Deploy > New deployment > jenis "Web app"; Execute as: Me; Who has access: Anyone.
 * 3. Salin URL "/exec" ke secret `feedback_webhook` (Azure App Settings: FEEDBACK_WEBHOOK,
 *    atau .streamlit/secrets.toml: feedback_webhook = "https://script.google.com/macros/s/.../exec").
 * Kolom: waktu | nama | rating | pesan (baris judul dibuat otomatis).
 */
function doPost(e) {
  try {
    var d = JSON.parse(e.postData.contents);
    var sh = SpreadsheetApp.getActiveSpreadsheet().getSheets()[0];
    if (sh.getLastRow() === 0) sh.appendRow(["waktu", "nama", "rating", "pesan"]);
    // Awali dengan apostrof bila teks diawali = + - @ agar tidak dibaca sebagai rumus.
    var safe = function (v) { v = String(v == null ? "" : v).slice(0, 1000); return /^[=+\-@]/.test(v) ? "'" + v : v; };
    sh.appendRow([safe(d.waktu), safe(d.nama), Number(d.rating) || "", safe(d.pesan)]);
    return ContentService.createTextOutput(JSON.stringify({ok: true})).setMimeType(ContentService.MimeType.JSON);
  } catch (err) {
    return ContentService.createTextOutput(JSON.stringify({ok: false, error: String(err)})).setMimeType(ContentService.MimeType.JSON);
  }
}

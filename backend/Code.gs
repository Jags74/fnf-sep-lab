/**
 * FNF-SEP LAB · receptor de respuestas de atletas.
 * Pegar en la hoja «FNF-SEP LAB · Respuestas de atletas» → Extensiones → Apps Script.
 * Implementar → Nueva implementación → Aplicación web · Ejecutar como: yo · Acceso: cualquier usuario.
 * El orden de columnas coincide con la hoja: no cambiarlo sin cambiar también la hoja.
 */
function doPost(e) {
  try {
    var d = JSON.parse(e.postData.contents);
    if (d.web) return out_({ ok: true });                       // campo trampa contra bots
    if (!d.atleta || !d.entreno || !d.acepta_servicio) return out_({ ok: false, error: 'Faltan datos obligatorios' });
    var lock = LockService.getScriptLock(); lock.waitLock(10000);
    var sh = SpreadsheetApp.getActiveSpreadsheet().getSheets()[0];
    sh.appendRow([
      new Date(), txt_(d.entreno, 8), txt_(d.titulo, 160), txt_(d.atleta, 80), txt_(d.nivel, 20), txt_(d.completado, 20),
      num_(d.duracion_min), num_(d.rondas), num_(d.kcal), num_(d.metros), num_(d.rpe), num_(d.tecnica),
      txt_(d.limitante, 20), txt_(d.sensacion, 20), txt_(d.cargas, 800), txt_(d.variaciones, 1500), txt_(d.comentario, 3000),
      d.acepta_servicio ? 'Sí' : 'No', d.acepta_investigacion ? 'Sí' : 'No', 'LAB GitHub', ''
    ]);
    lock.releaseLock();
    return out_({ ok: true });
  } catch (err) {
    return out_({ ok: false, error: String(err) });
  }
}
function doGet() { return out_({ ok: true, servicio: 'FNF-SEP LAB' }); }
function txt_(v, max) {
  var s = String(v == null ? '' : v).slice(0, max);
  return /^[=+\-@]/.test(s) ? "'" + s : s;                       // evita que un texto se interprete como fórmula
}
function num_(v) { var n = Number(v); return v === '' || v == null || isNaN(n) ? '' : n; }
function out_(o) { return ContentService.createTextOutput(JSON.stringify(o)).setMimeType(ContentService.MimeType.JSON); }

/**
 * FNF-SEP LAB · receptor de respuestas de atletas · v2 (04/12/2026)
 * Pegar en la hoja «FNF-SEP LAB · Respuestas de atletas» → Extensiones → Apps Script.
 * Primera vez: Implementar → Nueva implementación → Aplicación web · Ejecutar como: yo · Acceso: cualquier usuario.
 * Para actualizar SIN cambiar la URL: Implementar → Gestionar implementaciones → lápiz → Versión: «Nueva versión» → Implementar.
 * El orden de columnas coincide con la hoja: no cambiarlo sin cambiar también la hoja.
 */
var TZ = 'Europe/Madrid';
var OPC = {
  nivel: ['', 'Prefiero no decirlo', 'Iniciación', 'Intermedio', 'Avanzado'],
  completado: ['Completo', 'Modificado', 'No terminado'],
  limitante: ['', 'Ninguno', 'Piernas', 'Empuje', 'Tracción', 'Agarre', 'Cardio', 'Core'],
  sensacion: ['', 'Controlado', 'Dinámico', 'Exigente', 'Muy exigente']
};
var MAX_POR_MINUTO = 30;      // tope global de envíos (protege la hoja de inundaciones)
var DUPLICADO_SEG = 300;      // mismo atleta + mismo entreno en menos de 5 min = doble envío

function doPost(e) {
  var lock = null;
  try {
    var body = (e && e.postData && e.postData.contents) || '';
    if (!body || body.length > 20000) return out_({ ok: false, error: 'Envío no válido' });
    var d = JSON.parse(body);
    if (d.web) return out_({ ok: true });                        // campo trampa contra bots
    var fallo = valida_(d);
    if (fallo) return out_({ ok: false, error: fallo });

    var cache = CacheService.getScriptCache();
    var kMin = 'min' + Math.floor(Date.now() / 60000);
    var n = Number(cache.get(kMin) || 0);
    if (n >= MAX_POR_MINUTO) return out_({ ok: false, error: 'Hay demasiados envíos ahora mismo. Prueba dentro de un minuto.' });
    cache.put(kMin, String(n + 1), 120);
    var kDup = 'dup' + Utilities.base64EncodeWebSafe(Utilities.computeDigest(
      Utilities.DigestAlgorithm.SHA_256, norm_(d.atleta) + '|' + d.entreno, Utilities.Charset.UTF_8));
    if (cache.get(kDup)) return out_({ ok: false, error: 'Ya hemos recibido tu valoración de este entreno hace un momento.' });

    lock = LockService.getScriptLock();
    lock.waitLock(10000);
    var ss = SpreadsheetApp.getActiveSpreadsheet();
    if (ss.getSpreadsheetTimeZone() !== TZ) ss.setSpreadsheetTimeZone(TZ);   // hora de Madrid en la hoja
    var sh = ss.getSheets()[0];
    sh.appendRow([
      new Date(), txt_(d.entreno, 3), txt_(d.titulo, 160), txt_(d.atleta, 80), txt_(d.nivel, 20), txt_(d.completado, 20),
      num_(d.duracion_min), num_(d.rondas), num_(d.kcal), num_(d.metros), num_(d.rpe), num_(d.tecnica),
      txt_(d.limitante, 20), txt_(d.sensacion, 20), txt_(d.cargas, 800), txt_(d.variaciones, 1500), txt_(d.comentario, 3000),
      'Sí', d.acepta_investigacion === true ? 'Sí' : 'No', 'LAB GitHub', ''
    ]);
    sh.getRange(sh.getLastRow(), 1).setNumberFormat('yyyy-mm-dd h:mm:ss');   // mismo formato que las filas migradas
    cache.put(kDup, '1', DUPLICADO_SEG);
    return out_({ ok: true });
  } catch (err) {
    console.error(err);                                          // el detalle queda en el registro de ejecuciones
    return out_({ ok: false, error: 'No se ha podido guardar. Inténtalo de nuevo en unos minutos.' });
  } finally {
    if (lock) lock.releaseLock();
  }
}

function valida_(d) {
  var atleta = String(d.atleta || '').trim();
  if (atleta.length < 3 || atleta.length > 80 || atleta.split(/\s+/).length < 2) return 'Escribe tu nombre y apellido.';
  if (!/^\d{3}$/.test(String(d.entreno || ''))) return 'Entreno no válido.';
  if (d.acepta_servicio !== true) return 'Falta aceptar que se guarde la valoración.';
  if (OPC.completado.indexOf(d.completado) < 0) return 'Indica cómo completaste el entreno.';
  if (OPC.nivel.indexOf(d.nivel || '') < 0 || OPC.limitante.indexOf(d.limitante || '') < 0 || OPC.sensacion.indexOf(d.sensacion || '') < 0) return 'Hay una opción no válida.';
  if (!entero_(d.rpe, 1, 10) || !entero_(d.tecnica, 1, 10)) return 'El esfuerzo y la técnica van de 1 a 10.';
  var rangos = { duracion_min: 300, rondas: 500, kcal: 5000, metros: 100000 };
  for (var k in rangos) {
    var v = d[k];
    if (v !== '' && v != null && (isNaN(Number(v)) || Number(v) < 0 || Number(v) > rangos[k])) return 'Revisa el campo ' + k.replace('_min', '') + '.';
  }
  return '';
}
function doGet() { return out_({ ok: true, servicio: 'FNF-SEP LAB' }); }
function entero_(v, a, b) { var n = Number(v); return Math.floor(n) === n && n >= a && n <= b; }
function norm_(s) { return String(s || '').toLowerCase().normalize('NFD').replace(/[̀-ͯ]/g, '').replace(/\s+/g, ' ').trim(); }
function txt_(v, max) {
  var s = String(v == null ? '' : v).slice(0, max);
  return /^[=+\-@\t\r\n]/.test(s) ? "'" + s : s;                 // evita que un texto se interprete como fórmula
}
function num_(v) { var n = Number(v); return v === '' || v == null || isNaN(n) ? '' : n; }
function out_(o) { return ContentService.createTextOutput(JSON.stringify(o)).setMimeType(ContentService.MimeType.JSON); }

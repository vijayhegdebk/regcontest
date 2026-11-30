/* RegContest final-review story demo -- server access.
 *
 * Every server call in the page goes through ONE function:
 *
 *     RC.api.call(method, path, body)  ->  Promise of the parsed JSON response
 *
 * and rejects with an Error that carries `.status` and the server's `.detail`.
 *
 * Three transports sit behind it:
 *
 *   live    same-origin fetch against the demo server (the default).
 *   record  live, plus every exchange is appended to an in-memory list
 *           {method, path, body, status, response} in call order (?record=1).
 *           RC.api.exportRecording() returns {meta, exchanges}.
 *   replay  no server at all: a call is answered by the FIRST not-yet-consumed
 *           recorded exchange whose method, path and canonical-JSON body equal
 *           the request. GET exchanges are never consumed. Active when
 *           window.RC_REPLAY is defined before the scripts run (the offline
 *           single file embeds it) or with ?replay=1 (GET /demo/recording).
 *           Nothing is computed in replay mode: every value on screen is what
 *           the server returned during the recorded run.
 */
(function () {
  'use strict';
  var RC = window.RC;
  var api = RC.api = {};

  api.mode = 'live';            // 'live' | 'replay'
  api.recording = false;        // true with ?record=1 in live mode
  api.meta = null;              // recording meta in replay mode
  api.down = false;             // live mode: the last call got no answer from the server
  api.onStatus = null;          // called when api.down changes (the top bar shows it)

  var recorded = [];            // record mode: the exchanges so far
  var recordStartedAt = null;
  var lastBootstrap = null;

  var replay = null;            // {exchanges, keys, consumed, storeKey}

  var NOT_RECORDED_MESSAGE = 'That action is not part of the recorded run. To carry on, press R, then Enter, and run the story again with the Right-arrow only.';
  api.NOT_RECORDED_MESSAGE = NOT_RECORDED_MESSAGE;

  // ---------------------------------------------------------------- errors
  /** The server's `detail` as one readable sentence. */
  function detailText(detail) {
    if (detail === null || detail === undefined) return '';
    if (typeof detail === 'string') return detail;
    if (Array.isArray(detail)) {
      return detail.map(function (d) {
        if (d && typeof d === 'object' && d.msg) {
          var loc = Array.isArray(d.loc) ? d.loc.filter(function (x) { return x !== 'body'; }).join('.') : '';
          return (loc ? loc + ': ' : '') + d.msg;
        }
        return typeof d === 'string' ? d : JSON.stringify(d);
      }).join('; ');
    }
    try { return JSON.stringify(detail); } catch (e) { return String(detail); }
  }
  function makeError(message, status, detail, code) {
    var err = new Error(message);
    err.status = status;
    err.detail = detail;
    if (code) err.code = code;
    return err;
  }
  function errorFromResponse(status, data, fallbackText) {
    var detail = (data && typeof data === 'object' && data.detail !== undefined) ? data.detail : (fallbackText || null);
    var text = detailText(detail) || ('The server answered with status ' + status + '.');
    return makeError(text, status, detail);
  }
  api.detailText = detailText;

  // ------------------------------------------------------------------ live
  var probeTimer = null;
  function setDown(down) {
    if (api.down === down) return;
    api.down = down;
    if (probeTimer !== null) { window.clearInterval(probeTimer); probeTimer = null; }
    // While the server does not answer, ask it now and then whether it is back, so the
    // badge does not stay red after start_demo.bat has been started again. This probe
    // is not part of the story and is never recorded.
    if (down) {
      probeTimer = window.setInterval(function () {
        window.fetch('/demo/api/health', { cache: 'no-store' }).then(function (res) { if (res.ok) setDown(false); }, function () { /* still down */ });
      }, 4000);
    }
    if (typeof api.onStatus === 'function') { try { api.onStatus(down); } catch (e) { /* a status listener must never break a call */ } }
  }

  function liveCall(method, path, body) {
    var opts = { method: method, headers: { 'Accept': 'application/json' }, cache: 'no-store', credentials: 'same-origin' };
    if (body !== undefined && body !== null) {
      opts.headers['Content-Type'] = 'application/json';
      opts.body = JSON.stringify(body);
    }
    return window.fetch(path, opts).then(function (res) {
      setDown(false);
      return res.text().then(function (text) {
        var data = null;
        if (text) { try { data = JSON.parse(text); } catch (e) { data = null; } }
        if (api.recording) record(method, path, body, res.status, data);
        if (!res.ok) throw errorFromResponse(res.status, data, text);
        return data;
      });
    }, function () {
      setDown(true);
      throw makeError('The demo server is not answering.', 0, null, 'NETWORK');
    });
  }

  function record(method, path, body, status, response) {
    if (recordStartedAt === null) recordStartedAt = new Date().toISOString();
    recorded.push({
      method: method,
      path: path,
      body: (body === undefined || body === null) ? null : RC.json.clone(body),
      status: status,
      response: RC.json.clone(response === undefined ? null : response)
    });
  }

  // ---------------------------------------------------------------- replay
  function keyOf(method, path, body) {
    return method + ' ' + path + ' ' + RC.json.canon((body === undefined || body === null) ? null : body);
  }
  function loadConsumed(storeKey) {
    try {
      var raw = window.sessionStorage.getItem(storeKey);
      var list = raw ? JSON.parse(raw) : [];
      var set = {};
      for (var i = 0; i < list.length; i++) set[list[i]] = true;
      return set;
    } catch (e) { return {}; }
  }
  function saveConsumed() {
    if (!replay) return;
    try { window.sessionStorage.setItem(replay.storeKey, JSON.stringify(Object.keys(replay.consumed).map(Number))); } catch (e) { /* storage unavailable: replay still works */ }
  }
  function useRecording(rec) {
    var exchanges = (rec && Array.isArray(rec.exchanges)) ? rec.exchanges : [];
    var keys = [];
    for (var i = 0; i < exchanges.length; i++) {
      var ex = exchanges[i];
      keys.push(keyOf(String(ex.method || 'GET').toUpperCase(), ex.path, ex.body));
    }
    var meta = (rec && rec.meta) || {};
    var storeKey = 'rc.final.replay.consumed.' + (meta.recorded_at || 'unknown');
    replay = { exchanges: exchanges, keys: keys, consumed: loadConsumed(storeKey), storeKey: storeKey };
    api.mode = 'replay';
    api.meta = meta;
  }
  function replayDelay(index) {
    return RC.delay(120 + ((index * 53) % 131));       // 120-250 ms, so animations play naturally
  }
  function replayCall(method, path, body) {
    var isGet = method === 'GET';
    var isReset = method === 'POST' && path === '/demo/api/reset';
    if (isReset) { replay.consumed = {}; saveConsumed(); }
    var key = keyOf(method, path, body);
    var found = -1;
    for (var i = 0; i < replay.keys.length; i++) {
      if (replay.keys[i] !== key) continue;
      if (isGet || isReset || !replay.consumed[i]) { found = i; break; }
    }
    if (found < 0) {
      if (isReset) return replayDelay(0).then(function () { return { ok: true }; });
      return replayDelay(1).then(function () { throw makeError(NOT_RECORDED_MESSAGE, 0, null, 'NOT_RECORDED'); });
    }
    if (!isGet && !isReset) { replay.consumed[found] = true; saveConsumed(); }
    var ex = replay.exchanges[found];
    return replayDelay(found).then(function () {
      var data = RC.json.clone(ex.response === undefined ? null : ex.response);
      var status = Number(ex.status) || 200;
      if (status < 200 || status >= 300) throw errorFromResponse(status, data, null);
      return data;
    });
  }
  /** Forget which recorded exchanges were used (the story starts again). */
  api.rewind = function () { if (replay) { replay.consumed = {}; saveConsumed(); } };

  // ------------------------------------------------------------- public API
  api.call = function (method, path, body) {
    method = String(method || 'GET').toUpperCase();
    var promise = (api.mode === 'replay') ? replayCall(method, path, body) : liveCall(method, path, body);
    return promise.then(function (data) {
      if (method === 'GET' && path === '/demo/api/bootstrap' && data) lastBootstrap = data;
      return data;
    });
  };

  /** Decide the transport. Resolves to the mode; rejects when ?replay=1 was asked
   *  for and the server has no recording. */
  api.init = function () {
    if (window.RC_REPLAY && typeof window.RC_REPLAY === 'object') {
      useRecording(window.RC_REPLAY);
      return Promise.resolve(api.mode);
    }
    if (RC.params.replay) {
      return window.fetch('/demo/recording', { cache: 'no-store' }).then(function (res) {
        if (!res.ok) throw makeError('This server has no recorded run (demo/recordings/session.json is missing).', res.status, null, 'NO_RECORDING');
        return res.json();
      }, function () {
        throw makeError('The demo server is not answering.', 0, null, 'NETWORK');
      }).then(function (rec) {
        useRecording(rec);
        return api.mode;
      });
    }
    api.mode = 'live';
    api.recording = !!RC.params.record;
    return Promise.resolve(api.mode);
  };

  /** The recorded run so far (record mode). */
  api.exportRecording = function () {
    var b = lastBootstrap || {};
    return {
      meta: {
        recorded_at: recordStartedAt || new Date().toISOString(),
        commit: (b.build && b.build.commit) || null,
        model_kind: (b.model && b.model.kind) || null,
        signature_scheme: b.signature_scheme || null,
        note: 'Recording of a real run of the RegContest final-review story demo against the live demo server ' +
          '(regcontest-vertical-slice, unmodified). Every response is stored exactly as the server returned it; ' +
          'replay mode serves these responses back and computes nothing.'
      },
      exchanges: RC.json.clone(recorded)
    };
  };
  api.recordedCount = function () { return api.mode === 'replay' ? (replay ? replay.exchanges.length : 0) : recorded.length; };
})();

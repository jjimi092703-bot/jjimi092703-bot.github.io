/* 늑돌이 비서실 — 잠금 · 복호화 (index.html / drafts.html 공통)
 *
 * data.enc.json / drafts.enc.json 을 비밀번호로 풀어서 보여 줍니다.
 *   · PBKDF2-HMAC-SHA256 (encrypt.py 와 같은 반복 횟수) → AES-256-GCM
 *   · 푼 비밀번호는 이 브라우저(같은 origin)의 localStorage 에 저장해
 *     페이지를 옮기거나 다시 열 때 묻지 않습니다.
 */
(function (global) {
  "use strict";

  var PASS_KEY = "neukdori.officePass.v1";
  var ITER_DEFAULT = 300000;

  /* ── base64 → Uint8Array ── */
  function b64ToBytes(b64) {
    var bin = global.atob(String(b64));
    var out = new Uint8Array(bin.length);
    for (var i = 0; i < bin.length; i++) out[i] = bin.charCodeAt(i);
    return out;
  }

  function fail(code, cause) {
    var e = new Error(code);
    e.code = code;
    if (cause) e.cause = cause;
    return e;
  }

  /* ── 복호화 ── */
  function decrypt(env, pass) {
    var c = global.crypto;
    if (!c || !c.subtle) return Promise.reject(fail("nocrypto"));
    var enc = new TextEncoder();
    var iterations = parseInt(env.iterations, 10) || ITER_DEFAULT;

    return c.subtle
      .importKey("raw", enc.encode(pass), { name: "PBKDF2" }, false, ["deriveKey"])
      .then(function (base) {
        return c.subtle.deriveKey(
          { name: "PBKDF2", salt: b64ToBytes(env.salt), iterations: iterations, hash: "SHA-256" },
          base,
          { name: "AES-GCM", length: 256 },
          false,
          ["decrypt"]
        );
      })
      .then(function (key) {
        return c.subtle.decrypt(
          { name: "AES-GCM", iv: b64ToBytes(env.iv), tagLength: 128 },
          key,
          b64ToBytes(env.ciphertext)
        );
      })
      .then(function (buf) {
        return JSON.parse(new TextDecoder().decode(buf));
      })
      .catch(function (err) {
        throw fail("decrypt", err);
      });
  }

  /* ── 파일 받아서 복호화 ── */
  function loadEncrypted(url, pass) {
    var sep = url.indexOf("?") > -1 ? "&" : "?";
    return fetch(url + sep + "t=" + Date.now(), { cache: "no-store" })
      .then(function (res) {
        if (!res.ok) throw fail("network", new Error("HTTP " + res.status));
        return res.json();
      })
      .then(function (env) {
        return decrypt(env, pass);
      })
      .catch(function (err) {
        throw err && err.code ? err : fail("network", err);
      });
  }

  var Office = {
    PASS_KEY: PASS_KEY,

    getPass: function () {
      try { return global.localStorage.getItem(PASS_KEY) || ""; } catch (e) { return ""; }
    },
    setPass: function (pass) {
      try { global.localStorage.setItem(PASS_KEY, pass); } catch (e) {}
    },
    clearPass: function () {
      try { global.localStorage.removeItem(PASS_KEY); } catch (e) {}
    },

    load: loadEncrypted,

    /* 잠금 화면 연결
     * opts = { url, onData(data), onLock() } */
    mount: function (opts) {
      opts = opts || {};
      var url = opts.url || "./data.enc.json";
      var onData = opts.onData || function () {};
      var onLock = opts.onLock || function () {};

      var box = document.getElementById("lock");
      var card = box ? box.querySelector(".lock-card") : null;
      var form = document.getElementById("lock-form");
      var input = document.getElementById("lock-input");
      var btn = document.getElementById("lock-btn");
      var msg = document.getElementById("lock-msg");
      var busy = false;

      function say(text, tone) {
        if (!msg) return;
        msg.textContent = text || "";
        msg.className = "lock-msg" + (tone ? " " + tone : "");
      }

      function shake() {
        if (!card) return;
        card.classList.remove("shake");
        void card.offsetWidth;
        card.classList.add("shake");
      }

      function focusSoon() {
        setTimeout(function () {
          if (input && document.body.classList.contains("is-locked")) input.focus();
        }, 150);
      }

      function showLock(text, tone) {
        document.body.classList.add("is-locked");
        if (input) input.value = "";
        say(text || "비밀번호를 입력해 주세요", tone || "tip");
        focusSoon();
      }

      function open(data) {
        onData(data);
        document.body.classList.remove("is-locked");
        if (input) input.value = "";
        say("");
      }

      function attempt(pass, silent) {
        if (busy) return Promise.resolve(false);
        busy = true;
        if (btn) { btn.disabled = true; btn.textContent = "여는 중…"; }

        return loadEncrypted(url, pass)
          .then(function (data) {
            Office.setPass(pass);
            open(data);
            return true;
          })
          .catch(function (err) {
            var code = (err && err.code) || "decrypt";
            if (code === "network") {
              showLock("불러오지 못했어요. 연결을 확인하고 다시 시도해 주세요.", null);
            } else if (code === "nocrypto") {
              showLock("이 브라우저에서는 암호를 풀 수 없어요. 사파리나 크롬에서 열어 주세요.", null);
            } else {
              Office.clearPass();
              showLock(silent ? "비밀번호를 다시 입력해 주세요" : "비밀번호가 맞지 않아요", null);
              if (!silent) shake();
            }
            return false;
          })
          .then(function (ok) {
            busy = false;
            if (btn) { btn.disabled = false; btn.textContent = "열기"; }
            return ok;
          });
      }

      /* 비밀번호 입력 */
      if (form) {
        form.addEventListener("submit", function (e) {
          e.preventDefault();
          var pass = ((input && input.value) || "").trim();
          if (!pass) { say("비밀번호를 입력해 주세요", "tip"); if (input) input.focus(); return; }
          attempt(pass, false);
        });
      }

      /* 🔒 잠그기 */
      Array.prototype.forEach.call(document.querySelectorAll("[data-lock]"), function (b) {
        b.addEventListener("click", function () {
          Office.clearPass();
          onLock();
          showLock("잠갔어요. 다시 보시려면 비밀번호를 입력해 주세요", "tip");
        });
      });

      /* 새로고침(다시 받아 복호화) */
      var api = {
        reload: function () {
          var pass = Office.getPass();
          if (!pass) return Promise.resolve(false);
          return loadEncrypted(url, pass)
            .then(function (data) { onData(data); return true; })
            .catch(function () { return false; });
        },
        lock: function () {
          Office.clearPass();
          onLock();
          showLock("잠갔어요. 다시 보시려면 비밀번호를 입력해 주세요", "tip");
        },
        unlock: function (pass) { return attempt(pass, false); }
      };

      /* 부팅: 저장된 비밀번호가 있으면 묻지 않고 바로 복호화 */
      var stored = Office.getPass();
      if (stored) attempt(stored, true);
      else showLock("비밀번호를 입력해 주세요", "tip");

      return api;
    }
  };

  global.Office = Office;
})(window);

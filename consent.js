/* Aviso de cookies (LGPD) + LinkedIn Insight Tag, carregado só com consentimento. */
(function () {
  var PARTNER_ID = "__LI_PARTNER_ID__";
  var KEY = "alma_cookies";
  var lang = (document.documentElement.lang || "pt").slice(0, 2);
  var T = {
    pt: {
      msg: "Com a sua permissão, usamos o cookie do LinkedIn (Insight Tag) para ver, em relatórios agregados, de quais empresas e setores vêm as visitas. O LinkedIn trata esses dados conforme a política de privacidade dele.",
      ok: "Aceitar", no: "Recusar", link: "Cookies"
    },
    en: {
      msg: "With your permission, we use the LinkedIn cookie (Insight Tag) to see, in aggregate reports, which companies and industries visit this site. LinkedIn handles this data under its own privacy policy.",
      ok: "Accept", no: "Decline", link: "Cookies"
    },
    es: {
      msg: "Con su permiso, usamos la cookie de LinkedIn (Insight Tag) para ver, en informes agregados, de qué empresas y sectores llegan las visitas. LinkedIn trata estos datos según su propia política de privacidad.",
      ok: "Aceptar", no: "Rechazar", link: "Cookies"
    }
  }[lang] || null;
  if (!T) T = { msg: "", ok: "", no: "", link: "" };

  function get() { try { return localStorage.getItem(KEY); } catch (e) { return null; } }
  function set(v) { try { localStorage.setItem(KEY, v); } catch (e) {} }

  function loadTag() {
    if (window.__almaLi || PARTNER_ID.indexOf("__") === 0) return;
    window.__almaLi = 1;
    window._linkedin_partner_id = PARTNER_ID;
    window._linkedin_data_partner_ids = window._linkedin_data_partner_ids || [];
    window._linkedin_data_partner_ids.push(PARTNER_ID);
    if (!window.lintrk) { window.lintrk = function (a, b) { window.lintrk.q.push([a, b]); }; window.lintrk.q = []; }
    var s = document.createElement("script");
    s.async = true;
    s.src = "https://snap.licdn.com/li.lms-analytics/insight.min.js";
    document.head.appendChild(s);
  }

  var css = "#ck{position:fixed;left:16px;right:16px;bottom:16px;z-index:9999;max-width:720px;margin:0 auto;" +
    "background:#18232d;color:#eef2f5;border:1px solid #263441;border-radius:10px;padding:14px 16px;" +
    "display:flex;gap:14px;align-items:center;font:14px/1.45 system-ui,-apple-system,Segoe UI,Roboto,sans-serif;" +
    "box-shadow:0 8px 28px rgba(0,0,0,.35)}#ck p{margin:0;flex:1;color:#a3b0bd}" +
    "#ck button{font:inherit;border-radius:6px;padding:7px 14px;cursor:pointer;border:1px solid #56761a;white-space:nowrap}" +
    "#ck .y{background:#8bb82a;color:#111a22;border-color:#8bb82a;font-weight:600}#ck .n{background:transparent;color:#eef2f5}" +
    "@media(max-width:600px){#ck{flex-direction:column;align-items:stretch}#ck .b{display:flex;gap:8px}#ck button{flex:1}}" +
    ".cklink{background:none;border:0;color:inherit;font:inherit;padding:0;cursor:pointer;text-decoration:underline;opacity:.8}";

  function banner() {
    if (document.getElementById("ck")) return;
    var d = document.createElement("div");
    d.id = "ck"; d.setAttribute("role", "dialog"); d.setAttribute("aria-live", "polite");
    d.innerHTML = '<p></p><div class="b"><button class="n" type="button"></button> <button class="y" type="button"></button></div>';
    d.querySelector("p").textContent = T.msg;
    var n = d.querySelector(".n"), y = d.querySelector(".y");
    n.textContent = T.no; y.textContent = T.ok;
    n.onclick = function () { set("no"); d.remove(); };
    y.onclick = function () { set("yes"); d.remove(); loadTag(); };
    document.body.appendChild(d);
  }

  function init() {
    var st = document.createElement("style"); st.textContent = css; document.head.appendChild(st);
    var f = document.querySelector("footer .in");
    if (f) {
      var b = document.createElement("button");
      b.className = "cklink"; b.type = "button"; b.textContent = T.link;
      b.onclick = banner;
      var span = document.createElement("span"); span.appendChild(b); f.appendChild(span);
    }
    var c = get();
    if (c === "yes") loadTag();
    else if (c !== "no") banner();
  }
  if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", init); else init();
})();

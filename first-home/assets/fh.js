(function () {
  "use strict";
  var CFG = window.FIRST_HOME_CONFIG || {};
  var UTM_KEYS = ["utm_source", "utm_medium", "utm_campaign", "utm_term", "utm_content"];

  // --- optional analytics (only loaded when an ID is configured) ---
  window.dataLayer = window.dataLayer || [];
  window.gtag = window.gtag || function () { window.dataLayer.push(arguments); };
  if (CFG.gaMeasurementId) {
    var s = document.createElement("script");
    s.async = true;
    s.src = "https://www.googletagmanager.com/gtag/js?id=" + encodeURIComponent(CFG.gaMeasurementId);
    document.head.appendChild(s);
    window.gtag("js", new Date());
    window.gtag("config", CFG.gaMeasurementId);
  }

  // --- UTM capture: first touch in this browser session wins ---
  function store(k, v) { try { sessionStorage.setItem(k, v); } catch (e) {} }
  function load(k) { try { return sessionStorage.getItem(k) || ""; } catch (e) { return ""; } }
  var qs = new URLSearchParams(location.search);
  UTM_KEYS.forEach(function (k) { var v = qs.get(k); if (v && !load("fh_" + k)) store("fh_" + k, v.slice(0, 200)); });
  if (!load("fh_landing")) { store("fh_landing", location.pathname); store("fh_referrer", document.referrer.slice(0, 300)); }

  function fireLead(formType) {
    // Called ONLY after the webhook confirmed success. No personal data in the event.
    window.gtag("event", "generate_lead", { form_type: formType, campaign: "first-home-gta" });
    window.dataLayer.push({ event: "fh_lead", form_type: formType });
  }

  function show(box, kind, text) {
    box.className = "msg " + kind;
    box.textContent = text;
    box.hidden = false;
  }

  function initForm(form) {
    var formType = form.getAttribute("data-form-type") || "consult";
    var box = form.querySelector(".msg");
    var btn = form.querySelector("button[type=submit]");
    var pre = qs.get("project");
    if (pre && form.elements.project) form.elements.project.value = pre.slice(0, 120);

    form.addEventListener("submit", function (e) {
      e.preventDefault();
      box.hidden = true;
      if (!form.checkValidity()) { form.reportValidity(); return; }
      if (form.elements.company_website && form.elements.company_website.value) {
        show(box, "ok", "Thanks, we have your details."); // honeypot: pretend success, send nothing, fire nothing
        return;
      }
      if (!CFG.webhookUrl) {
        show(box, "err", "This form is not connected yet, so nothing was sent. Please call " + CFG.fallbackPhone + " or email " + CFG.fallbackEmail + ".");
        return;
      }
      var f = form.elements;
      var data = {
        form_type: formType,
        name: f.name.value.trim(),
        email: f.email.value.trim(),
        phone: f.phone.value.trim(),
        city: f.city.value,
        budget: f.budget.value,
        property_type: f.property_type.value,
        timeline: f.timeline.value,
        preapproval_status: f.preapproval_status.value,
        project: f.project ? f.project.value : "",
        message: f.message ? f.message.value.trim().slice(0, 1000) : "",
        email_consent: !!f.email_consent.checked,
        sms_consent: !!f.sms_consent.checked,
        consent_text_version: form.getAttribute("data-consent-version") || "draft-1",
        submitted_at: new Date().toISOString(),
        page: location.pathname,
        landing_page: load("fh_landing"),
        referrer: load("fh_referrer")
      };
      UTM_KEYS.forEach(function (k) { data[k] = load("fh_" + k); });

      btn.disabled = true;
      var label = btn.textContent;
      btn.textContent = "Sending…";
      var ctl = typeof AbortController === "function" ? new AbortController() : null;
      var timer = setTimeout(function () { if (ctl) ctl.abort(); }, 15000);

      fetch(CFG.webhookUrl, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(data),
        signal: ctl ? ctl.signal : undefined
      })
        .then(function (res) {
          if (!res.ok) throw new Error("HTTP " + res.status);
          return res.json();
        })
        .then(function (body) {
          if (!body || body.ok !== true) throw new Error("No confirmation");
          form.reset();
          show(box, "ok", "Thank you. Ruchi will be in touch. If you asked for something specific, it will come from her directly.");
          fireLead(formType);
        })
        .catch(function () {
          show(box, "err", "Sorry, that did not go through. Please try again, or call " + CFG.fallbackPhone + " or email " + CFG.fallbackEmail + ".");
        })
        .then(function () { clearTimeout(timer); btn.disabled = false; btn.textContent = label; });
    });
  }
  document.querySelectorAll("form[data-fh-form]").forEach(initForm);

  // --- /first-home/projects ---
  var mount = document.getElementById("fh-projects");
  if (mount) renderProjects(mount);

  function daysSince(iso) {
    var m = /^(\d{4})-(\d{2})-(\d{2})$/.exec(iso || "");
    if (!m) return null;
    var then = Date.UTC(+m[1], +m[2] - 1, +m[3]);
    var now = new Date();
    return Math.floor((Date.UTC(now.getFullYear(), now.getMonth(), now.getDate()) - then) / 86400000);
  }
  function el(tag, cls, text) { var n = document.createElement(tag); if (cls) n.className = cls; if (text != null) n.textContent = text; return n; }
  function fact(dl, k, v) { if (v === null || v === undefined || v === "" ) return; dl.appendChild(el("dt", null, k)); dl.appendChild(el("dd", null, String(v))); }

  function renderProjects(root) {
    var max = typeof CFG.maxVerifiedAgeDays === "number" ? CFG.maxVerifiedAgeDays : 7;
    fetch("/projects.json", { cache: "no-store" })
      .then(function (r) { if (!r.ok) throw new Error(r.status); return r.json(); })
      .then(function (d) {
        var list = (d.projects || []).filter(function (p) {
          if (p.permission_to_advertise !== true) return false;
          var age = daysSince(p.last_verified);
          if (age === null || age < 0 || age > max) return false;
          return p.status !== "sold_out" && p.status !== "event_ended";
        });
        root.textContent = "";
        if (!list.length) {
          document.getElementById("fh-empty").hidden = false;
          return;
        }
        list.forEach(function (p) {
          var c = el("article", "card");
          c.appendChild(el("h3", null, p.name));
          var sub = [p.subtitle, p.builder].filter(Boolean).join(" · ");
          if (sub) c.appendChild(el("p", "note", sub));
          var loc = [p.city, p.region].filter(Boolean).join(", ");
          var dl = el("dl", "facts");
          fact(dl, "Location", loc);
          if (p.price_from) fact(dl, "Prices", p.price_to ? p.price_from + " to " + p.price_to : "From " + p.price_from);
          fact(dl, "Deposit", p.deposit);
          fact(dl, "Occupancy", p.occupancy);
          fact(dl, "Construction", p.construction_status);
          fact(dl, "HST / rebate", p.price_rebate_treatment);
          c.appendChild(dl);
          var foot = [];
          if (p.source) foot.push("Source: " + p.source);
          foot.push("Last verified " + p.last_verified);
          c.appendChild(el("p", "note", foot.join(" · ") + ". Details change often; confirm with Ruchi and the builder before relying on them."));
          var a = el("a", "btn", "Ask Ruchi about this project");
          a.href = "/first-home/book/?project=" + encodeURIComponent(p.slug);
          c.appendChild(a);
          root.appendChild(c);
        });
      })
      .catch(function () {
        root.textContent = "";
        document.getElementById("fh-empty").hidden = false;
      });
  }
})();

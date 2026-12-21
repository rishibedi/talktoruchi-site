(function(){
  var C = window.SITE || {};
  var ROOT = document.documentElement.getAttribute("data-root") || "";
  var $ = function(id){return document.getElementById(id)};

  // photos, with monogram fallback
  document.querySelectorAll(".js-photo").forEach(function(img){
    if(!C.agentPhoto) return;
    img.onload = function(){ img.hidden = false; var m = img.parentNode.querySelector(".monogram"); if(m) m.hidden = true; };
    img.src = ROOT + C.agentPhoto;
  });

  // phone and email
  document.querySelectorAll(".js-phone").forEach(function(a){
    if(!C.phone) return;
    a.href = "tel:+1" + C.phone.replace(/[^0-9]/g,""); a.textContent = a.dataset.label ? a.dataset.label.replace("{p}",C.phone) : C.phone;
    a.classList.remove("hidden");
  });
  document.querySelectorAll(".js-email").forEach(function(a){ if(C.email){ a.href="mailto:"+C.email; a.textContent=C.email; } });

  // sold alerts signup
  var bf = $("bf");
  if(bf){
    var bhood = bf.getAttribute("data-hood") || "mississauga";
    bf.addEventListener("submit", function(e){
      e.preventDefault();
      var n=$("b-name").value.trim(), em=$("b-email").value.trim(), area=$("b-area").value.trim();
      $("e-b-area").textContent = area ? "" : "Enter your neighbourhood or area.";
      $("e-b-name").textContent = n ? "" : "Enter your name.";
      var ok = /^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(em);
      $("e-b-email").textContent = ok ? "" : "Enter a valid email.";
      $("e-b-consent").textContent = $("b-consent").checked ? "" : "Tick the box to get alerts.";
      if(!n || !ok || !area || !$("b-consent").checked) return;
      if($("b-company").value){ bdone(); return; }
      var btn=$("b-send"); btn.disabled=true; btn.textContent="Sending...";
      $("e-b-form").textContent="";
      var p = new URLSearchParams(location.search), u = {};
      ["utm_source","utm_medium","utm_campaign","utm_content"].forEach(function(k){ if(p.get(k)) u[k]=p.get(k); });
      var body = { kind:"buzzer", name:n, email:em, area:area, address:area, timing:"Sold alerts signup",
        source:"mississauga-living-"+bhood, project:"mississauga-living-"+bhood,
        consent:true, consent_version:"js-alerts-v1", page:location.href.split("?")[0], utm:u };
      fetch(C.endpoint,{method:"POST",headers:{"Content-Type":"application/json"},body:JSON.stringify(body)})
        .then(function(r){ if(!r.ok) throw new Error(r.status); bdone(); })
        .catch(function(){ btn.disabled=false; btn.textContent="Turn on sold alerts"; $("e-b-form").textContent="That didn't send. Check your connection and try again."; });
    });
    function bdone(){ bf.classList.add("hidden"); $("b-done").classList.remove("hidden"); $("b-done").focus(); }
  }

  // preparation toggle
  var planNote = "";
  var prepText = {
    prep: "Cleaning, decluttering, small repairs and staging can change how a home shows. Ruchi helps you decide what is worth doing before you spend, and what is not.",
    asis: "Some owners sell as-is for good reasons. Pricing, presentation and timing then do more of the work, and Ruchi helps you set realistic expectations before you list."
  };
  document.querySelectorAll("[data-prep]").forEach(function(b){
    b.addEventListener("click", function(){
      document.querySelectorAll("[data-prep]").forEach(function(x){ var on = x===b; x.classList.toggle("on",on); x.setAttribute("aria-selected", on); });
      $("prep-text").textContent = prepText[b.getAttribute("data-prep")];
    });
  });
  function toForm(){ var f=$("value-form"); if(f) f.scrollIntoView({behavior:"smooth",block:"start"}); }
  if($("prep-go")) $("prep-go").onclick = function(){
    var asis = document.querySelector("[data-prep].on").getAttribute("data-prep")==="asis";
    planNote = "Preparation question: " + (asis ? "selling as-is" : "thoughtful preparation");
    if($("goal")) $("goal").value = "Planning to sell";
    toForm();
  };
  if($("pl-go")) $("pl-go").onclick = function(){
    planNote = "Owns in Sheridan Homelands: " + $("pl-own").value + ". Next move: " + $("pl-move").value + ". Top priority: " + $("pl-pri").value + ".";
    if($("goal")) $("goal").value = "Sell and buy my next home";
    var n = $("plan-note"); if(n){ n.textContent = "Your starting point: " + planNote; n.classList.remove("hidden"); }
    toForm();
  };

  // mobile menu closes after a tap
  document.querySelectorAll("details.menu a").forEach(function(a){ a.addEventListener("click", function(){ var d=a.closest("details"); if(d) d.removeAttribute("open"); }); });

  // optional booking calendar (set calendly in config.js)
  if(C.calendly){
    var co=$("cal-open"); if(co){ co.href=C.calendly; co.classList.remove("hidden"); }
    var ce=$("cal-embed"); if(ce){ var f=document.createElement("iframe"); f.src=C.calendly; f.title="Book a 15-minute call with Ruchi"; f.loading="lazy"; ce.appendChild(f); ce.classList.remove("hidden"); }
  }

  // two-step form
  var vf = $("vf"); if(!vf) return;
  var step1=$("step1"), step2=$("step2"), hood = vf.getAttribute("data-hood") || "mississauga";
  function show(n){
    step1.classList.toggle("hidden", n!==1); step2.classList.toggle("hidden", n!==2);
    $("s2").classList.toggle("on", n===2);
    (n===1?$("address"):$("name")).focus({preventScroll:true});
  }
  $("next").onclick = function(){
    var ok = $("address").value.trim().length > 4;
    $("e-address").textContent = ok ? "" : "Enter your street address.";
    if(ok) show(2);
  };
  $("back").onclick = function(){ show(1); };

  function utm(){
    var p = new URLSearchParams(location.search), o = {};
    ["utm_source","utm_medium","utm_campaign","utm_content"].forEach(function(k){ if(p.get(k)) o[k]=p.get(k); });
    return o;
  }
  vf.addEventListener("submit", function(e){
    e.preventDefault();
    var name=$("name").value.trim(), email=$("email").value.trim();
    $("e-name").textContent = name ? "" : "Enter your name.";
    var emailOk = /^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(email);
    $("e-email").textContent = emailOk ? "" : "Enter a valid email.";
    if(!name || !emailOk) return;
    if($("company").value){ showDone(); return; }
    var btn=$("send"); btn.disabled=true; btn.textContent="Sending...";
    $("e-form").textContent="";
    var body = {
      name:name, email:email, phone:$("phone").value.trim(),
      source:"mississauga-living-"+hood, project:"mississauga-living-"+hood,
      address:$("address").value.trim(), home_type:$("type").value, timing:$("timing").value,
      bedrooms:$("beds")?$("beds").value:"", bathrooms:$("baths")?$("baths").value:"", goal:$("goal")?$("goal").value:"", plan:planNote,
      consent:$("consent").checked, consent_version:C.consentVersion,
      page:location.href.split("?")[0], utm:utm()
    };
    fetch(C.endpoint,{method:"POST",headers:{"Content-Type":"application/json"},body:JSON.stringify(body)})
      .then(function(r){ if(!r.ok) throw new Error(r.status); showDone(); })
      .catch(function(){
        btn.disabled=false; btn.textContent="Request my home evaluation";
        $("e-form").textContent = "That didn't send. Check your connection and try again" + (C.phone ? ", or call or text Ruchi at "+C.phone+"." : ".");
      });
  });
  function showDone(){ vf.classList.add("hidden"); $("done").classList.remove("hidden"); $("done").focus(); }
})();

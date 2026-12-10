/* Page « Créer une vidéo » · Tournio
 * Tout tourne dans le navigateur : crédits, offre et génération sont simulés.
 * Pour brancher un vrai serveur, remplacer startGeneration() par un appel API
 * qui envoie buildPayload().
 */
(function () {
  "use strict";

  const BRAND = "Tournio";
  const MAX_MB = 200;
  const STORE = "tournio:";

  // Offres, de la plus basse à la plus haute.
  const PLANS = ["gratuit", "starter", "createur"];
  const PLAN_INFO = {
    starter: { name: "Starter", price: 9 },
    createur: { name: "Créateur", price: 19 },
  };

  const STYLES = [
    { id: "motion", name: "Motion design", emoji: "🔤", bg: "linear-gradient(135deg,#5b3df5,#22d3ee)", render: "motion" },
    { id: "fruits", name: "Fruits qui parlent", emoji: "🍓", bg: "linear-gradient(135deg,#f43f5e,#fbbf24)", plan: "starter" },
    { id: "cartoon", name: "3D cartoon", emoji: "🧸", bg: "linear-gradient(135deg,#f97316,#fde68a)", plan: "starter" },
    { id: "manga", name: "Manga / anime", emoji: "⚡", bg: "linear-gradient(135deg,#1e1b4b,#ec4899)", plan: "starter" },
    { id: "cinema", name: "Cinéma réaliste", emoji: "🎬", bg: "linear-gradient(135deg,#0f172a,#64748b)", plan: "starter" },
    { id: "diorama", name: "Diorama miniature", emoji: "🏡", bg: "linear-gradient(135deg,#16a34a,#bef264)", plan: "starter" },
    { id: "pate", name: "Pâte à modeler", emoji: "🟠", bg: "linear-gradient(135deg,#a855f7,#fb923c)", plan: "starter" },
  ];

  const VOICES = [
    { id: "camille", name: "Camille", desc: "Femme · chaleureuse", gender: "f", pitch: 1.15 },
    { id: "lea", name: "Léa", desc: "Femme · énergique", gender: "f", pitch: 1.3 },
    { id: "hugo", name: "Hugo", desc: "Homme · posé", gender: "h", pitch: 0.85 },
    { id: "karim", name: "Karim", desc: "Homme · dynamique", gender: "h", pitch: 1.0 },
  ];

  const VERBS = ["tourne", "lance", "monte", "poste", "crée", "balance"];

  // Coût en crédits pour 30 s (motion, images) ou 10 s (vidéo IA).
  const COST = { motion: { per: 30, c: 11 }, images: { per: 30, c: 35 }, video: { per: 10, c: 86 } };
  const QUALITY_FACTOR = { rapide: 0.8, standard: 1, premium: 1.5 };
  const IMPORT_COST = 5;

  const $ = (s) => document.querySelector(s);
  const $$ = (s, root = document) => Array.from(root.querySelectorAll(s));

  const load = (k, d) => { try { const v = localStorage.getItem(STORE + k); return v === null ? d : JSON.parse(v); } catch (e) { return d; } };
  const save = (k, v) => { try { localStorage.setItem(STORE + k, JSON.stringify(v)); } catch (e) {} };

  const state = {
    balance: load("balance", 55),
    plan: load("plan", "gratuit"),
    style: "motion",
    duration: 30,
    tone: "percutant",
    render: "motion",
    quality: "standard",
    format: "9:16",
    pace: "normal",
    speaker: "narrateur",
    voice: "camille",
    file: null,
    ideaForced: false,
  };

  const hasPlan = (p) => !p || PLANS.indexOf(state.plan) >= PLANS.indexOf(p);

  /* ---------- Thème ---------- */
  $("#themeToggle").addEventListener("click", () => {
    const dark = document.documentElement.dataset.theme !== "dark";
    if (dark) document.documentElement.dataset.theme = "dark"; else delete document.documentElement.dataset.theme;
    // Valeur brute (sans JSON) : le script du <head> la lit telle quelle.
    try { localStorage.setItem(STORE + "theme", dark ? "dark" : "light"); } catch (e) {}
  });

  /* ---------- Verbe qui change dans le titre ---------- */
  (function rotateVerb() {
    const el = $("#heroVerb");
    if (matchMedia("(prefers-reduced-motion: reduce)").matches) return;
    let i = 0;
    setInterval(() => {
      el.classList.add("out");
      setTimeout(() => { i = (i + 1) % VERBS.length; el.textContent = VERBS[i]; el.classList.remove("out"); }, 250);
    }, 2600);
  })();

  /* ---------- Notification ---------- */
  let toastTimer;
  function toast(msg) {
    const t = $("#toast");
    t.textContent = msg;
    t.classList.add("show");
    clearTimeout(toastTimer);
    toastTimer = setTimeout(() => t.classList.remove("show"), 2600);
  }

  /* ---------- Groupes de boutons radio ---------- */
  function radioGroup(container, key, onChange) {
    container.addEventListener("click", (e) => {
      const btn = e.target.closest("[role=radio]");
      if (!btn || !container.contains(btn)) return;
      const need = btn.dataset.plan;
      if (need && !hasPlan(need)) {
        askPlan(need, btn.textContent.replace("🔒", "").trim(), () => btn.click());
        return;
      }
      select(container, btn.dataset.v);
      state[key] = isNaN(+btn.dataset.v) ? btn.dataset.v : +btn.dataset.v;
      if (onChange) onChange(state[key]);
      update();
    });
    // Flèches du clavier dans le groupe.
    container.addEventListener("keydown", (e) => {
      if (!["ArrowRight", "ArrowLeft", "ArrowDown", "ArrowUp"].includes(e.key)) return;
      const items = $$("[role=radio]", container);
      const i = items.indexOf(document.activeElement);
      if (i < 0) return;
      e.preventDefault();
      const n = items[(i + (e.key === "ArrowRight" || e.key === "ArrowDown" ? 1 : -1) + items.length) % items.length];
      n.focus();
      n.click();
    });
  }
  function select(container, value) {
    $$("[role=radio]", container).forEach((b) => {
      const on = String(b.dataset.v) === String(value);
      b.setAttribute("aria-checked", on ? "true" : "false");
      b.tabIndex = on ? 0 : -1;
    });
  }

  /* ---------- Offre réservée ---------- */
  function askPlan(plan, feature, then) {
    const info = PLAN_INFO[plan];
    $("#planText").textContent = `« ${feature} » est disponible à partir de l'offre ${info.name} à ${info.price} € par mois, sans engagement.`;
    const dlg = $("#planDialog");
    dlg.returnValue = "";
    dlg.onclose = () => {
      if (dlg.returnValue !== "unlock") return;
      state.plan = plan;
      save("plan", plan);
      refreshLocks();
      toast(`Offre ${info.name} activée (démo)`);
      if (then) then();
    };
    dlg.showModal();
  }
  function refreshLocks() {
    $$("[data-plan]").forEach((el) => {
      if (hasPlan(el.dataset.plan)) {
        el.innerHTML = el.innerHTML.replace(/\s*🔒/g, "");
        const lock = el.querySelector(".lock");
        if (lock) lock.remove();
      }
    });
  }

  /* ---------- Styles ---------- */
  const stylesEl = $("#styles");
  STYLES.forEach((s) => {
    const b = document.createElement("button");
    b.type = "button";
    b.className = "style";
    b.setAttribute("role", "radio");
    b.dataset.v = s.id;
    if (s.plan) b.dataset.plan = s.plan;
    b.innerHTML = `<span class="thumb" style="background:${s.bg}" aria-hidden="true">${s.emoji}</span>` +
      (s.plan ? `<span class="lock" aria-label="Réservé aux abonnés">🔒</span>` : "") +
      `<span class="name">${s.name}</span>`;
    stylesEl.appendChild(b);
  });
  radioGroup(stylesEl, "style", (id) => {
    // Le motion design n'utilise pas d'image IA ; les autres styles, si.
    const want = id === "motion" ? "motion" : state.render === "motion" ? "images" : state.render;
    state.render = want;
    select($("#render"), want);
  });

  radioGroup($("#duration"), "duration");
  radioGroup($("#tone"), "tone");
  radioGroup($("#render"), "render", (r) => {
    if (r === "motion") { state.style = "motion"; select(stylesEl, "motion"); }
    else if (state.style === "motion") {
      // Passe au premier style illustré disponible.
      const first = STYLES.find((s) => s.id !== "motion");
      if (hasPlan(first.plan)) { state.style = first.id; select(stylesEl, first.id); }
    }
  });
  radioGroup($("#quality"), "quality");
  radioGroup($("#format"), "format");
  radioGroup($("#pace"), "pace");
  radioGroup($("#speaker"), "speaker", (v) => { $("#voiceField").hidden = v !== "narrateur"; });

  /* ---------- Voix ---------- */
  const voicesEl = $("#voices");
  VOICES.forEach((v) => {
    const b = document.createElement("div");
    b.className = "voice";
    b.setAttribute("role", "radio");
    b.dataset.v = v.id;
    b.innerHTML = `<button type="button" class="play" aria-label="Écouter un extrait de ${v.name}">▶</button><span><strong>${v.name}</strong><small>${v.desc}</small></span>`;
    voicesEl.appendChild(b);
  });
  radioGroup(voicesEl, "voice");
  voicesEl.addEventListener("click", (e) => {
    const play = e.target.closest(".play");
    if (!play) return;
    e.stopPropagation();
    const v = VOICES.find((x) => x.id === play.closest(".voice").dataset.v);
    preview(v);
  }, true);
  function preview(v) {
    // Extrait de démonstration avec la synthèse vocale du navigateur.
    if (!("speechSynthesis" in window)) { toast("Pas d'extrait disponible sur ce navigateur"); return; }
    speechSynthesis.cancel();
    const u = new SpeechSynthesisUtterance(`Salut, moi c'est ${v.name}. Je peux raconter ta prochaine vidéo.`);
    u.lang = "fr-FR";
    u.pitch = v.pitch;
    const fr = speechSynthesis.getVoices().filter((x) => x.lang && x.lang.startsWith("fr"));
    if (fr.length) u.voice = fr[VOICES.indexOf(v) % fr.length];
    speechSynthesis.speak(u);
  }

  /* ---------- IA ---------- */
  $("#resetAI").addEventListener("click", () => {
    $("#aiScript").value = "rapide";
    $("#aiVisual").value = "auto";
    update();
    toast("Recommandations appliquées");
  });

  /* ---------- Idée : saisie et contrôle ---------- */
  const idea = $("#idea");
  function checkIdea(text) {
    const t = text.trim();
    if (!t) return null;
    const words = t.toLowerCase().match(/[\p{L}\p{N}']+/gu) || [];
    if (t.length < 12 || words.length < 3) return { level: "warn", msg: "Précise ton sujet : de quoi parle la vidéo ?" };
    const uniq = new Set(words);
    if (words.length >= 4 && uniq.size / words.length < 0.5) return { level: "warn", msg: "Ton idée répète les mêmes mots : décris ton sujet en une phrase." };
    if (/lorem|ipsum|azerty|qwerty|asdf/i.test(t)) return { level: "warn", msg: "C'est un texte de remplissage. Décris ton sujet en une phrase." };
    if (!$("#audience").value.trim() && !/pour (les|des|un|une)\b/i.test(t)) return { level: "info", msg: "Astuce : ajoute un public ou un ton pour un meilleur résultat." };
    return { level: "ok", msg: "✓ Parfait" };
  }
  function renderIdeaHint() {
    const r = checkIdea(idea.value);
    const h = $("#ideaHint");
    h.className = "hint" + (r ? " " + r.level : "");
    h.textContent = r ? r.msg : "";
    $("#ideaCount").textContent = idea.value.length;
  }
  idea.addEventListener("input", () => { state.ideaForced = false; renderIdeaHint(); update(); });
  $("#audience").addEventListener("input", () => { renderIdeaHint(); update(); });
  $$("[data-example]").forEach((b) => b.addEventListener("click", () => {
    idea.value = b.dataset.example;
    idea.focus();
    renderIdeaHint();
    update();
  }));

  /* ---------- Import de vidéo ---------- */
  const drop = $("#drop");
  const fileInput = $("#fileInput");
  drop.addEventListener("click", (e) => { if (!e.target.closest("#dropRemove")) fileInput.click(); });
  drop.addEventListener("keydown", (e) => { if (e.key === "Enter" || e.key === " ") { e.preventDefault(); fileInput.click(); } });
  ["dragenter", "dragover"].forEach((ev) => drop.addEventListener(ev, (e) => { e.preventDefault(); drop.classList.add("over"); }));
  ["dragleave", "drop"].forEach((ev) => drop.addEventListener(ev, (e) => { e.preventDefault(); drop.classList.remove("over"); }));
  drop.addEventListener("drop", (e) => { if (e.dataTransfer.files[0]) takeFile(e.dataTransfer.files[0]); });
  fileInput.addEventListener("change", () => { if (fileInput.files[0]) takeFile(fileInput.files[0]); });
  $("#dropRemove").addEventListener("click", (e) => { e.stopPropagation(); clearFile(); });

  function takeFile(f) {
    if (!/^video\/(mp4|quicktime|webm)$/.test(f.type)) { toast("Format non pris en charge : importe une vidéo MP4, MOV ou WebM."); return; }
    const mb = f.size / 1048576;
    if (mb > MAX_MB) { toast(`Fichier trop lourd (${Math.round(mb)} Mo) : ${MAX_MB} Mo maximum.`); return; }
    const url = URL.createObjectURL(f);
    const v = $("#dropPreview");
    v.src = url;
    v.onloadedmetadata = () => {
      const d = Math.round(v.duration || 0);
      state.file = { name: f.name, sizeMb: +mb.toFixed(1), duration: d };
      $("#dropMeta").textContent = `${mb.toFixed(1)} Mo · ${d} s` + (d > 180 ? " · vidéo longue : l'analyse se concentre sur le rythme général" : "");
      v.currentTime = Math.min(1, d / 2);
      update();
    };
    v.onerror = () => { toast("Vidéo illisible dans le navigateur. Essaie un autre fichier MP4."); clearFile(); };
    $("#dropName").textContent = f.name;
    $("#dropMeta").textContent = `${mb.toFixed(1)} Mo · lecture…`;
    $("#dropEmpty").hidden = true;
    $("#dropFile").hidden = false;
  }
  function clearFile() {
    const v = $("#dropPreview");
    if (v.src) URL.revokeObjectURL(v.src);
    v.removeAttribute("src");
    state.file = null;
    fileInput.value = "";
    $("#dropEmpty").hidden = false;
    $("#dropFile").hidden = true;
    update();
  }

  /* ---------- Coût et récapitulatif ---------- */
  function cost() {
    const c = COST[state.render];
    let n = Math.ceil((c.c * state.duration) / c.per);
    n = Math.ceil(n * QUALITY_FACTOR[state.quality]);
    if (state.file) n += IMPORT_COST;
    return n;
  }
  const label = (sel) => { const b = document.querySelector(`${sel} [aria-checked="true"]`); return b ? (b.querySelector("strong") || b).textContent.replace("🔒", "").trim() : ""; };

  function update() {
    const n = cost();
    $("#costValue").textContent = n;
    const short = n > state.balance;
    $("#costNote").textContent = short ? `il t'en manque ${n - state.balance}` : `(tu en as ${state.balance})`;
    $(".cost").classList.toggle("short", short);
    $("#creditsBalance").textContent = state.balance;

    const style = STYLES.find((s) => s.id === state.style);
    const parts = [style.name, `${state.duration} s`, label("#tone").toLowerCase()];
    if (state.pace !== "normal") parts.push("rythme " + label("#pace").toLowerCase());
    if ($("#audience").value.trim()) parts.push("pour " + $("#audience").value.trim());
    if (state.speaker === "aucune") parts.push("sans voix off");
    else if (state.speaker === "narrateur") parts.push("voix : " + VOICES.find((v) => v.id === state.voice).name);
    else parts.push("dialogues");
    if (state.file) parts.push("inspiré de " + state.file.name);
    $("#recap").textContent = parts.join(" · ");

    $("#sumVisual").textContent = `${label("#render")} · ${label("#quality")} · ${state.format}`;
    const sc = +$("#scenes").value;
    $("#sumScript").textContent = [$("#platform").selectedOptions[0].text, sc ? `${sc} scènes` : null, $("#hook").value.trim() ? "accroche choisie" : null].filter(Boolean).join(" · ");
    $("#sumVoice").textContent = state.speaker === "narrateur" ? VOICES.find((v) => v.id === state.voice).name : label("#speaker");
    $("#sumAI").textContent = $("#aiScript").value === "rapide" && $("#aiVisual").value === "auto" ? "conseillées" : "personnalisées";
  }
  $("#scenes").addEventListener("input", (e) => { $("#scenesOut").textContent = +e.target.value || "auto"; update(); });
  ["#platform", "#lang", "#hook", "#aiScript", "#aiVisual", "#notes"].forEach((s) => $(s).addEventListener("input", update));

  /* ---------- Crédits ---------- */
  function openCredits(missing) {
    $("#creditsTitle").textContent = missing ? "Il te manque des crédits" : "Acheter des crédits";
    $("#creditsMissing").textContent = missing
      ? `Cette vidéo coûte ${cost()} crédits et tu en as ${state.balance} : il t'en manque ${missing}.`
      : `Tu as ${state.balance} crédits. Les packs n'expirent jamais.`;
    const dlg = $("#creditsDialog");
    dlg.returnValue = "";
    dlg.onclose = () => {
      const add = parseInt(dlg.returnValue, 10);
      if (!add) return;
      state.balance += add;
      save("balance", state.balance);
      update();
      toast(`C'est bon, ${add} crédits ajoutés !`);
    };
    dlg.showModal();
  }
  $("#creditsPill").addEventListener("click", () => openCredits(0));

  /* ---------- Lancement ---------- */
  function buildPayload() {
    return {
      idea: idea.value.trim(),
      inspiration: state.file,
      style: state.style,
      duration: state.duration,
      tone: state.tone,
      visual: { render: state.render, quality: state.quality, format: state.format },
      script: {
        hook: $("#hook").value.trim() || null,
        platform: $("#platform").value,
        language: $("#lang").value,
        audience: $("#audience").value.trim() || null,
        scenes: +$("#scenes").value || "auto",
        pace: state.pace,
        notes: $("#notes").value.trim() || null,
      },
      voice: {
        speaker: state.speaker,
        voice: state.speaker === "narrateur" ? state.voice : null,
        subtitles: $("#subs").checked,
        music: $("#music").checked,
      },
      ai: { script: $("#aiScript").value, visual: $("#aiVisual").value },
      cost: cost(),
    };
  }

  $("#createForm").addEventListener("submit", (e) => {
    e.preventDefault();
    const text = idea.value.trim();
    if (!text && !state.file) {
      toast("Écris ton idée en une phrase, ou importe une vidéo qui t'inspire.");
      idea.focus();
      return;
    }
    const r = checkIdea(text);
    if (text && r && r.level === "warn" && !state.ideaForced) {
      // Deuxième clic : on lance quand même.
      state.ideaForced = true;
      toast(r.msg + " Si ton idée est correcte, clique encore sur « Clap ! ».");
      idea.focus();
      return;
    }
    const style = STYLES.find((s) => s.id === state.style);
    if (style.plan && !hasPlan(style.plan)) { askPlan(style.plan, style.name); return; }
    const n = cost();
    if (n > state.balance) { openCredits(n - state.balance); return; }
    startGeneration(buildPayload());
  });

  document.addEventListener("keydown", (e) => {
    if ((e.ctrlKey || e.metaKey) && e.key === "Enter" && !document.querySelector("dialog[open]")) {
      e.preventDefault();
      $("#createForm").requestSubmit();
    }
  });

  /* ---------- Génération simulée ---------- */
  function startGeneration(payload) {
    const steps = [];
    if (payload.inspiration) steps.push("Analyse de la vidéo d'inspiration");
    steps.push("Écriture du script", payload.visual.render === "motion" ? "Animation du texte et des graphiques" : "Création des visuels");
    if (payload.voice.speaker !== "aucune") steps.push("Enregistrement de la voix off");
    if (payload.voice.subtitles) steps.push("Sous-titres mot à mot");
    steps.push("Montage et musique");

    const ol = $("#genSteps");
    ol.innerHTML = steps.map((s) => `<li>${s}</li>`).join("");
    $("#genDone").hidden = true;
    $("#genBar").style.width = "0";
    $("#genTitle").textContent = "Ta vidéo est en tournage…";
    const dlg = $("#genDialog");
    dlg.showModal();
    $("#clapBtn").disabled = true;

    state.balance -= payload.cost;
    save("balance", state.balance);
    update();

    const items = $$("li", ol);
    let i = 0;
    (function next() {
      if (i > 0) items[i - 1].className = "done";
      $("#genBar").style.width = `${Math.round((i / items.length) * 100)}%`;
      if (i === items.length) {
        $("#genTitle").textContent = "Coupez ! C'est dans la boîte 🎬";
        $("#genPayload").textContent = JSON.stringify(payload, null, 2);
        $("#genDone").hidden = false;
        $("#clapBtn").disabled = false;
        return;
      }
      items[i].className = "doing";
      i++;
      setTimeout(next, 700 + Math.random() * 500);
    })();
  }
  $("#genClose").addEventListener("click", () => {
    $("#genDialog").close();
    idea.value = "";
    clearFile();
    renderIdeaHint();
    idea.focus();
  });
  // Empêche de fermer la fenêtre avec Échap pendant le tournage.
  $("#genDialog").addEventListener("cancel", (e) => { if ($("#genDone").hidden) e.preventDefault(); });

  /* ---------- Démarrage ---------- */
  select(stylesEl, state.style);
  select(voicesEl, state.voice);
  $$("[role=radiogroup]").forEach((g) => {
    if (!g.querySelector('[aria-checked="true"]')) return;
    $$("[role=radio]", g).forEach((b) => { b.tabIndex = b.getAttribute("aria-checked") === "true" ? 0 : -1; });
  });
  refreshLocks();
  renderIdeaHint();
  update();
  document.title = `Créer une vidéo · ${BRAND}`;
})();

/* ============================================================
   KAHOME Decoración — interacciones de la landing (versión 2: soluciones + cotizador por pasos)
   ============================================================ */

/* ---- CONFIGURACIÓN — edita aquí los datos reales ---- */
// frase según de dónde llegó el visitante (origen.js); si no cargó, «Vi su página»
const FRASE_ORIGEN = (window.KAHOME_ORIGEN && window.KAHOME_ORIGEN.frase) || "Vi su página";

const CONFIG = {
  whatsapp: "5219993929306",
  mensajeDefault: `¡Hola Kahome! ${FRASE_ORIGEN}. Quiero cotizar para mi casa; les mando foto del espacio.`,
};

const waUrl = (texto) =>
  `https://wa.me/${CONFIG.whatsapp}?text=${encodeURIComponent(texto)}`;

// mensaje de un botón: con data-wa-interes dice el producto («Quiero cotizar persianas a la medida»)
const mensajeDe = (el) =>
  el.dataset.waInteres
    ? `¡Hola Kahome! ${FRASE_ORIGEN}. ${el.dataset.waInteres}; les mando foto de ${el.dataset.waFoto || "mi espacio"}.`
    : CONFIG.mensajeDefault;

/* ---- Links directos a WhatsApp (botón flotante, canal de contacto) ---- */
// en el navegador de Facebook/Instagram se abre en la misma pestaña (ver abrirWhatsApp)
const enAppDeMeta = /FBAN|FBAV|FB_IAB|Instagram/i.test(navigator.userAgent);
document.querySelectorAll("[data-wa-link]").forEach((el) => {
  el.href = waUrl(mensajeDe(el));
  if (enAppDeMeta) return;
  el.target = "_blank";
  el.rel = "noopener";
});

/* ---- Saltos suaves solo cuando la página ya cargó (ver v2.css) ---- */
window.addEventListener("load", () => {
  setTimeout(() => document.documentElement.classList.add("is-loaded"), 100);
});

/* ---- Header: transparente sobre el hero, sólido al hacer scroll ---- */
const header = document.getElementById("header");
const onScroll = () => header.classList.toggle("is-solid", window.scrollY > 24);
onScroll();
window.addEventListener("scroll", onScroll, { passive: true });

/* ---- Menú móvil ---- */
const navToggle = document.getElementById("navToggle");
const nav = document.getElementById("nav");

const closeNav = () => {
  nav.classList.remove("is-open");
  navToggle.setAttribute("aria-expanded", "false");
};

navToggle.addEventListener("click", () => {
  const open = nav.classList.toggle("is-open");
  navToggle.setAttribute("aria-expanded", String(open));
});
nav.querySelectorAll("a").forEach((a) => a.addEventListener("click", closeNav));
document.addEventListener("keydown", (e) => {
  if (e.key !== "Escape" || !nav.classList.contains("is-open")) return;
  closeNav();
  navToggle.focus();
});

/* ---- «Cotizar esto» (soluciones) y producto con el que llega el visitante ---- */
const PROBLEMAS = {
  sol: { nombre: "Sol y calor de la tarde", medida: "ventanas" },
  oscuro: { nombre: "Dormir en oscuridad", medida: "ventanas" },
  privacidad: { nombre: "Privacidad sin perder luz", medida: "ventanas" },
  piso: { nombre: "Piso nuevo o con humedad", medida: "piso" },
  muro: { nombre: "Renovar un muro", medida: "muro" },
  tv: { nombre: "Muro de TV", medida: "muro" },
  patio: { nombre: "Pasto o follaje artificial", medida: ["piso", "muro"] },
  otro: { nombre: "Otro acabado", medida: "otro" },
};
// ?producto=… lo mandan las páginas por producto. Cortinas y persianas pueden resolver
// varios problemas: ahí el cliente elige en el paso 1; papel tapiz ya implica el muro.
const PRODUCTOS = {
  persianas: { nombre: "Persianas", prefiere: "Persiana" },
  cortinas: { nombre: "Cortinas", prefiere: "Cortina" },
  "papel-tapiz": { nombre: "Papel tapiz", problema: "muro" },
  "piso-spc": { nombre: "Piso SPC", problema: "piso" },
  "muro-tv": { nombre: "Muro de TV", problema: "tv" },
  "pasto-y-follaje": { nombre: "Pasto y follaje artificial", problema: "patio" },
};
let productoInteres = "";

const form = document.getElementById("contactForm");

const marcar = (name, value, on) => {
  const input = form.querySelector(`input[name="${name}"][value="${value}"]`);
  if (input) input.checked = on;
};

const productoActual = () =>
  Object.values(PRODUCTOS).find((p) => p.nombre === productoInteres) || {};

// clave de PRODUCTOS, o "" para quitarlo; el aviso arriba del paso 1 dice qué se está cotizando
function fijarProducto(clave) {
  const nuevo = PRODUCTOS[clave];
  productoInteres = nuevo ? nuevo.nombre : "";
  document.getElementById("qInteres").hidden = !nuevo;
  document.getElementById("qInteresNombre").textContent = productoInteres;
  if (nuevo?.prefiere) marcar("prefiere", nuevo.prefiere, true);
  if (nuevo?.problema) marcar("problema", nuevo.problema, true);
}

document.getElementById("qInteresQuitar").addEventListener("click", () => {
  // quita también lo que el producto había marcado solo
  const { prefiere, problema } = productoActual();
  if (prefiere) marcar("prefiere", prefiere, false);
  if (problema) marcar("problema", problema, false);
  fijarProducto("");
  showStep(problemasElegidos().length ? step : 0);
});

document.addEventListener("click", (e) => {
  const sol = e.target.closest(".sol-quote");
  if (!sol) return;
  fijarProducto("");
  marcar("problema", sol.dataset.problem, true);
  // con el problema ya elegido se salta al paso 2; el cliente puede regresar
  showStep(1, false);
  form.scrollIntoView({ behavior: "smooth", block: "start" });
});

/* ---- Cotizador por pasos → mensaje de WhatsApp ----
   Sin JS se ven los 4 pasos juntos; con JS se muestra uno a la vez. */
const steps = [...form.querySelectorAll(".q-step")];
const qBack = document.getElementById("qBack");
const qNext = document.getElementById("qNext");
const qSend = document.getElementById("qSend");
const qVentanas = document.getElementById("qVentanas");
const qSinMedidas = document.getElementById("qSinMedidas");
let step = 0;

form.classList.add("is-stepped");
document.getElementById("qAddWin").hidden = false;

const problemasElegidos = () =>
  [...form.querySelectorAll('input[name="problema"]:checked')].map((i) => i.value);
const tiposMedida = () => [...new Set(problemasElegidos().flatMap((p) => PROBLEMAS[p].medida))];
const valorRadio = (name) => form.querySelector(`input[name="${name}"]:checked`)?.value || "";
const valores = (name) => [...form.querySelectorAll(`input[name="${name}"]:checked`)].map((i) => i.value);

// «180» se entiende como centímetros y «1.80» como metros; si ya escribió la unidad, se respeta
const conUnidad = (v) => {
  if (!v) return "?";
  if (/[a-z]/i.test(v)) return v;
  const n = parseFloat(v.replace(",", "."));
  if (Number.isNaN(n)) return v;
  return `${v} ${n > 10 ? "cm" : "m"}`;
};

function updateMedidas() {
  const sin = qSinMedidas.checked;
  const tipos = tiposMedida();
  form.querySelectorAll("[data-medida]").forEach((b) => {
    b.hidden = sin || !tipos.includes(b.dataset.medida);
  });
  document.getElementById("qMedidasVacio").hidden = sin || tipos.length > 0;
  // la pregunta cortina/persiana solo aplica si eligió algo de ventanas
  document.getElementById("qPrefiereWrap").hidden = !tipos.includes("ventanas");
}

function renumerarVentanas() {
  const filas = [...qVentanas.querySelectorAll(".q-win")];
  filas.forEach((fila, i) => {
    fila.querySelector(".q-win-n").textContent = i + 1;
    fila.querySelector(".q-ancho").setAttribute("aria-label", `Ancho de la ventana ${i + 1}`);
    fila.querySelector(".q-alto").setAttribute("aria-label", `Alto de la ventana ${i + 1}`);
    const del = fila.querySelector(".q-del");
    del.setAttribute("aria-label", `Quitar ventana ${i + 1}`);
    del.hidden = filas.length < 2;
  });
}

document.getElementById("qAddWin").addEventListener("click", () => {
  const nueva = qVentanas.querySelector(".q-win").cloneNode(true);
  nueva.querySelectorAll("input").forEach((i) => (i.value = ""));
  qVentanas.appendChild(nueva);
  renumerarVentanas();
  nueva.querySelector(".q-ancho").focus();
  updatePreview();
});
qVentanas.addEventListener("click", (e) => {
  const del = e.target.closest(".q-del");
  if (!del) return;
  del.closest(".q-win").remove();
  renumerarVentanas();
  updatePreview();
});

function buildMessage() {
  const L = [`¡Hola Kahome! ${FRASE_ORIGEN} y quiero una cotización:`, ""];
  if (productoInteres) L.push(`• Me interesa: ${productoInteres}`);
  L.push(`• Quiero resolver: ${problemasElegidos().map((p) => PROBLEMAS[p].nombre).join(", ") || "—"}`);
  const espacios = valores("espacio");
  if (espacios.length) L.push(`• Espacio: ${espacios.join(", ")}`);
  const prefiere = valorRadio("prefiere");
  if (prefiere && tiposMedida().includes("ventanas")) L.push(`• Prefiere: ${prefiere.toLowerCase()}`);

  if (qSinMedidas.checked) {
    L.push("• Medidas: no las tengo, quiero visita para medir");
  } else {
    const tipos = tiposMedida();
    if (tipos.includes("ventanas")) {
      const ventanas = [...qVentanas.querySelectorAll(".q-win")]
        .map((f) => [f.querySelector(".q-ancho").value.trim(), f.querySelector(".q-alto").value.trim()])
        .filter(([a, h]) => a || h);
      if (ventanas.length) {
        L.push(`• Ventanas (${ventanas.length}):`);
        ventanas.forEach(([a, h], i) => L.push(`   ${i + 1}) ${conUnidad(a)} × ${conUnidad(h)}`));
      }
    }
    const piso = document.getElementById("qPiso").value.trim();
    const muro = document.getElementById("qMuro").value.trim();
    const otro = document.getElementById("qOtro").value.trim();
    if (tipos.includes("piso") && piso) L.push(`• Piso: ${piso} m² aprox.`);
    if (tipos.includes("muro") && muro) L.push(`• Muro: ${muro}`);
    if (tipos.includes("otro") && otro) L.push(`• Detalles: ${otro}`);
  }

  const colonia = document.getElementById("qColonia").value.trim();
  const visita = valorRadio("visita");
  if (colonia) L.push(`• Colonia: ${colonia}`);
  if (visita) L.push(`• Visita: ${visita.toLowerCase()}`);
  if (document.getElementById("qFotos").checked) L.push("• Fotos: se las mando en este chat");
  L.push("", `Soy ${form.nombre.value.trim() || "…"}.`);
  return L.join("\n");
}

const updatePreview = () => {
  document.getElementById("qPreview").textContent = buildMessage();
};

function validar(i) {
  if (i === 0) {
    const ok = problemasElegidos().length > 0;
    document.getElementById("qErrProblema").hidden = ok;
    return ok;
  }
  if (i === steps.length - 1) {
    const ok = form.nombre.value.trim() !== "";
    document.getElementById("qErrNombre").hidden = ok;
    form.nombre.classList.toggle("is-invalid", !ok);
    if (!ok) form.nombre.focus();
    return ok;
  }
  return true;
}

function showStep(i, focus = true) {
  step = i;
  steps.forEach((s, n) => (s.hidden = n !== i));
  document.getElementById("qStepLabel").textContent = `Paso ${i + 1} de ${steps.length}`;
  document.getElementById("qStepName").textContent = steps[i].dataset.name;
  document.getElementById("qBar").style.width = `${((i + 1) / steps.length) * 100}%`;
  qBack.hidden = i === 0;
  qNext.hidden = i === steps.length - 1;
  qSend.hidden = i !== steps.length - 1;
  updateMedidas();
  updatePreview();
  document.dispatchEvent(new CustomEvent("kahome:cotizador-paso", { detail: { paso: i + 1 } }));
  if (!focus) return;
  steps[i].querySelector(".q-title").focus({ preventScroll: true });
  if (form.getBoundingClientRect().top < 0) form.scrollIntoView({ behavior: "smooth", block: "start" });
}

qNext.addEventListener("click", () => {
  if (validar(step)) showStep(step + 1);
});
qBack.addEventListener("click", () => showStep(step - 1));

form.addEventListener("change", (e) => {
  if (e.target.name === "problema") document.getElementById("qErrProblema").hidden = true;
  // si cambia de opinión (cortina ↔ persiana) manda lo que eligió, no la página de la que vino
  if (e.target.name === "prefiere" && productoActual().prefiere) fijarProducto("");
  updateMedidas();
  updatePreview();
});
form.addEventListener("input", (e) => {
  if (e.target === form.nombre) {
    form.nombre.classList.remove("is-invalid");
    document.getElementById("qErrNombre").hidden = true;
  }
  updatePreview();
});

form.addEventListener("submit", (e) => {
  e.preventDefault();
  // Enter dentro de un campo avanza de paso en vez de enviar
  if (step < steps.length - 1) {
    if (validar(step)) showStep(step + 1);
    return;
  }
  if (!validar(0)) { showStep(0); return; }
  if (!validar(step)) return;
  document.dispatchEvent(new Event("kahome:whatsapp-form"));
  abrirWhatsApp(waUrl(buildMessage()));
});

// En el navegador interno de Facebook e Instagram (de ahí llega el tráfico de los anuncios)
// las ventanas nuevas pueden no abrir: ahí se navega en la misma pestaña.
function abrirWhatsApp(url) {
  if (enAppDeMeta) {
    location.href = url;
    return;
  }
  const w = window.open(url, "_blank");
  if (w) w.opener = null;
  else location.href = url;
}

const claveProducto = new URLSearchParams(location.search).get("producto");
if (Object.keys(PRODUCTOS).includes(claveProducto)) fijarProducto(claveProducto);
showStep(problemasElegidos().length ? 1 : 0, false);

// la barra de WhatsApp se esconde mientras se llena el cotizador: ahí el envío es el del formulario
new IntersectionObserver(([entry]) =>
  document.body.classList.toggle("en-cotizador", entry.isIntersecting)
).observe(form);

/* ---- Reveal on scroll ---- */
const observer = new IntersectionObserver(
  (entries) => {
    entries.forEach((entry) => {
      if (entry.isIntersecting) {
        entry.target.classList.add("is-visible");
        observer.unobserve(entry.target);
      }
    });
  },
  { threshold: 0.12, rootMargin: "0px 0px -40px 0px" }
);
document.querySelectorAll(".reveal").forEach((el) => observer.observe(el));

/* ---- Menú: marca la sección que se está viendo ---- */
const spyLinks = [...nav.querySelectorAll('a[href^="#"]:not(.nav-cta)')];
const spyItems = spyLinks
  .map((link) => ({ link, section: document.querySelector(link.getAttribute("href")) }))
  .filter((item) => item.section);

const markCurrent = () => {
  const line = header.offsetHeight + window.innerHeight * 0.3;
  const atBottom = window.innerHeight + window.scrollY >= document.documentElement.scrollHeight - 4;
  let current = null;
  spyItems.forEach((item) => {
    if (item.section.getBoundingClientRect().top <= line) current = item;
  });
  if (atBottom && spyItems.length) current = spyItems[spyItems.length - 1];
  spyItems.forEach(({ link }) => {
    const on = current !== null && link === current.link;
    link.classList.toggle("is-current", on);
    if (on) link.setAttribute("aria-current", "location");
    else link.removeAttribute("aria-current");
  });
};

let spyTicking = false;
window.addEventListener("scroll", () => {
  if (spyTicking) return;
  spyTicking = true;
  requestAnimationFrame(() => { markCurrent(); spyTicking = false; });
}, { passive: true });
window.addEventListener("resize", markCurrent);
markCurrent();

/* ---- Año del footer ---- */
document.getElementById("year").textContent = new Date().getFullYear();

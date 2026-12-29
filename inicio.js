/* KAHOME — ventana interactiva del inicio: subir/bajar la persiana y cambiar de tela.
   Sin JS se ve la persiana a media altura con su frase; los botones y el tirador se ocultan. */
(function () {
  const escena = document.getElementById("luz");
  if (!escena) return;
  const tirador = document.getElementById("luzTirador");
  const botones = [...document.querySelectorAll("[data-pone-tela]")];
  const que = document.getElementById("luzQue");
  const TELAS = {
    blackout: ["Oscuridad total y más fresco.", "Ver blackout", "/persianas/#blackout"],
    screen: ["Filtra el sol y conserva la vista.", "Ver screen", "/persianas/#screen"],
    sheer: ["Muévela y las franjas se cruzan.", "Ver sheer elegance", "/persianas/#sheer-elegance"],
  };
  const MIN = 0.12;
  let baja = parseFloat(getComputedStyle(escena).getPropertyValue("--baja")) || 0.72;
  let anim = 0;

  function poner(v) {
    baja = Math.min(1, Math.max(MIN, v));
    escena.style.setProperty("--baja", baja.toFixed(4));
    const pct = Math.round(((baja - MIN) / (1 - MIN)) * 100);
    tirador.setAttribute("aria-valuenow", pct);
    tirador.setAttribute("aria-valuetext", pct === 0 ? "Persiana arriba" : pct === 100 ? "Persiana hasta abajo" : `Persiana ${pct}% abajo`);
  }

  function mover(hasta, ms) {
    cancelAnimationFrame(anim);
    const desde = baja;
    const t0 = performance.now();
    const paso = (t) => {
      const k = Math.min(1, Math.max(0, (t - t0) / ms));
      poner(desde + (hasta - desde) * (1 - Math.pow(1 - k, 3)));
      if (k < 1) anim = requestAnimationFrame(paso);
    };
    anim = requestAnimationFrame(paso);
  }

  // en celular solo se arrastra desde el tirador, para no estorbar al bajar por la página
  const altoVentana = () => document.getElementById("luzLienzo").offsetHeight * 0.72;
  let arrastre = null;
  escena.addEventListener("pointerdown", (e) => {
    const enTirador = tirador.contains(e.target);
    if (e.button !== 0 || (!enTirador && e.pointerType !== "mouse")) return;
    cancelAnimationFrame(anim);
    arrastre = { y: e.clientY, baja };
    escena.setPointerCapture(e.pointerId);
    e.preventDefault();
    tirador.focus({ preventScroll: true });
  });
  escena.addEventListener("pointermove", (e) => {
    if (arrastre) poner(arrastre.baja + (e.clientY - arrastre.y) / altoVentana());
  });
  ["pointerup", "pointercancel"].forEach((n) => escena.addEventListener(n, () => (arrastre = null)));

  tirador.addEventListener("keydown", (e) => {
    const v = { ArrowDown: baja + 0.08, ArrowUp: baja - 0.08, ArrowRight: baja + 0.08, ArrowLeft: baja - 0.08, Home: MIN, End: 1 }[e.key];
    if (v === undefined) return;
    e.preventDefault();
    cancelAnimationFrame(anim);
    poner(v);
  });

  botones.forEach((b) =>
    b.addEventListener("click", () => {
      const tela = b.dataset.poneTela;
      escena.dataset.tela = tela;
      botones.forEach((x) => x.setAttribute("aria-pressed", String(x === b)));
      const [texto, enlace, href] = TELAS[tela];
      const a = document.createElement("a");
      a.href = href;
      a.textContent = enlace;
      que.replaceChildren(`${texto} `, a);
    })
  );

  escena.classList.add("lista");
  const final = baja;
  poner(final);
  // una sola entrada: la persiana baja al abrir la página
  if (!location.hash && window.matchMedia("(prefers-reduced-motion: no-preference)").matches) {
    poner(0.3);
    setTimeout(() => mover(final, 1500), 350);
  }
})();

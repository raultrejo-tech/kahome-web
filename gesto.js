/* KAHOME — la escena que se mueve al inicio de cada página (estilos en gesto.css).
   data-gesto="y": persiana que sube y baja. data-gesto="x": cortina que abre y cierra, o papel que se cuelga.
   data-min: lo más abierto que llega. data-largo: parte del ancho que recorre el tirador (solo "x").
   Sin JS la escena queda quieta, y el tirador y los botones de tela no se ven. */
(function () {
  const escena = document.querySelector("[data-gesto]");
  if (!escena) return;
  const tirador = escena.querySelector(".luz-tirador");
  const botones = [...document.querySelectorAll("[data-pone-tela]")];
  const que = document.querySelector(".luz-que");
  const horizontal = escena.dataset.gesto === "x";
  const MIN = Number(escena.dataset.min);
  let baja = parseFloat(getComputedStyle(escena).getPropertyValue("--baja"));
  let anim = 0;
  let final = baja;
  const seInstala = botones.length > 0 && /^(papel|piso)/.test(botones[0].dataset.poneTela);
  const conMovimiento = window.matchMedia("(prefers-reduced-motion: no-preference)").matches;

  function poner(v) {
    baja = Math.min(1, Math.max(MIN, v));
    escena.style.setProperty("--baja", baja.toFixed(4));
    const pct = Math.round(((baja - MIN) / (1 - MIN)) * 100);
    tirador.setAttribute("aria-valuenow", pct);
    tirador.setAttribute("aria-valuetext", tirador.dataset.valor.replace("{n}", pct));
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
  const recorrido = () =>
    horizontal ? escena.offsetWidth * Number(escena.dataset.largo) : escena.querySelector(".luz-lienzo").offsetHeight * 0.72;
  const punto = (e) => (horizontal ? e.clientX : e.clientY);
  let arrastre = null;
  escena.addEventListener("pointerdown", (e) => {
    const enTirador = tirador.contains(e.target);
    if (e.button !== 0 || (!enTirador && e.pointerType !== "mouse")) return;
    cancelAnimationFrame(anim);
    arrastre = { desde: punto(e), baja };
    escena.setPointerCapture(e.pointerId);
    e.preventDefault();
    tirador.focus({ preventScroll: true });
  });
  escena.addEventListener("pointermove", (e) => {
    if (arrastre) poner(arrastre.baja + (punto(e) - arrastre.desde) / recorrido());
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
      escena.dataset.tela = b.dataset.poneTela;
      botones.forEach((x) => x.setAttribute("aria-pressed", String(x === b)));
      const a = document.createElement("a");
      a.href = b.dataset.href;
      a.textContent = b.dataset.enlace;
      que.replaceChildren(`${b.dataset.texto} `, a);
      // papel o piso: se quita el anterior, se ve lo viejo y se instala el nuevo
      if (seInstala && conMovimiento) {
        poner(0);
        mover(final, 1900);
      }
    })
  );

  escena.classList.add("lista");
  final = baja;
  poner(final);
  // una sola entrada: la tela se cierra (o el papel se cuelga) al abrir la página
  if (!location.hash && conMovimiento) {
    poner(seInstala ? 0 : horizontal ? 0.25 : 0.3);
    setTimeout(() => mover(final, 1500), 350);
  }
})();

/* KAHOME — la escena que se mueve al inicio de cada página (estilos en gesto.css).
   data-gesto="y": persiana que sube y baja. data-gesto="x": cortina que abre y cierra, papel que se cuelga o muro de TV que se arma.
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
  const seInstala = botones.length > 0 && /^(papel|piso|muro)/.test(botones[0].dataset.poneTela);
  const conMovimiento = window.matchMedia("(prefers-reduced-motion: no-preference)").matches;

  const piezas = escena.querySelector(".piezas");

  // Muro de TV: corta el muro terminado en duelas y placas y reparte su turno.
  // El muro mide 30 módulos; cada placa mide 6. Solo cuentan las piezas que se alcanzan a ver.
  function armarMuro() {
    const tipo = escena.dataset.tela;
    const sala = piezas.offsetWidth;
    const orilla = Math.max(0, (sala - escena.offsetWidth) / 2 / sala) * 100;
    const lista = [];
    const pieza = (clase, desde, modulos, acerca) => {
      const x = 50 + ((desde - 15) / 30) * 100 * acerca; // lo que sale del muro se ve un poco más grande
      const w = (modulos / 30) * 100 * acerca;
      lista.push({ clase, x, w, seVe: x + w > orilla && x < 100 - orilla });
    };
    if (tipo !== "muro-placa") {
      for (let i = 0; i < 30; i++) if (tipo === "muro-lambrin" || i < 9 || i > 20) pieza("duela", i, 1, 1.0053);
    }
    if (tipo !== "muro-lambrin") {
      for (let i = tipo === "muro-dos" ? 9 : 6; i < (tipo === "muro-dos" ? 21 : 24); i += 6) pieza("placa", i, 6, 1.0115);
    }
    // turnos: primero el lambrín y luego la placa; cada pieza empieza antes de que acabe la anterior
    const turno = (clase, desde, hasta, encima) => {
      const grupo = lista.filter((p) => p.clase === clase && p.seVe);
      const paso = (hasta - desde) / (grupo.length + encima);
      grupo.forEach((p, i) => { p.s = desde + i * paso; p.d = paso * (1 + encima); });
    };
    turno("duela", 0, tipo === "muro-dos" ? 0.55 : 1, 4);
    turno("placa", tipo === "muro-dos" ? 0.5 : 0, 1, 0.5);
    piezas.replaceChildren(
      ...lista.filter((p) => p.seVe).map((p) => {
        const el = document.createElement("div");
        el.className = `pieza pieza--${p.clase}`;
        for (const k of ["x", "w", "s", "d"]) el.style.setProperty(`--${k}`, p[k].toFixed(4));
        return el;
      })
    );
  }
  if (piezas) {
    armarMuro();
    window.addEventListener("resize", armarMuro);
    // las otras opciones se bajan cuando la página ya cargó, para que al elegirlas no parpadeen
    window.addEventListener("load", () => {
      const chico = window.matchMedia("(max-width: 699.98px)").matches ? "-m" : "";
      botones.forEach((b) => ["", "-luz"].forEach((luz) => {
        new Image().src = `/assets/muro-tv/${b.dataset.poneTela.replace("muro-", "")}${luz}${chico}.webp`;
      }));
    });
  }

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
      if (piezas) armarMuro();
      botones.forEach((x) => x.setAttribute("aria-pressed", String(x === b)));
      const a = document.createElement("a");
      a.href = b.dataset.href;
      a.textContent = b.dataset.enlace;
      que.replaceChildren(`${b.dataset.texto} `, a);
      // papel o piso: se quita el anterior, se ve lo viejo y se instala el nuevo
      if (seInstala && conMovimiento) {
        poner(0);
        mover(final, piezas ? 3200 : 1900);
      }
    })
  );

  escena.classList.add("lista");
  final = baja;
  poner(final);
  // una sola entrada: la tela se cierra (o el papel se cuelga) al abrir la página
  if (!location.hash && conMovimiento) {
    poner(seInstala ? 0 : horizontal ? 0.25 : 0.3);
    setTimeout(() => mover(final, piezas ? 3200 : 1500), 350);
  }
})();

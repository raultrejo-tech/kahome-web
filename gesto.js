/* KAHOME — la escena que se mueve al inicio de cada página (estilos en gesto.css).
   data-gesto="y": persiana que sube y baja. data-gesto="x": cortina que abre y cierra, papel que se cuelga, o muro de TV y patio que se arman.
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
  const seInstala = botones.length > 0 && /^(papel|piso|muro|patio)/.test(botones[0].dataset.poneTela);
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

  // Patio: tres rollos de pasto de 2 m y paneles de follaje de medio metro sobre un muro de 6 m.
  // Las medidas salen del render (ver gesto.css): el muro va del 0 al 63.33 % de alto.
  function armarPatio() {
    const tipo = escena.dataset.tela;
    const orilla = Math.max(0, (piezas.offsetWidth - escena.offsetWidth) / 2 / piezas.offsetWidth) * 100;
    const nuevas = [];
    const poner = (clase, datos) => {
      const el = document.createElement("div");
      el.className = clase;
      for (const k in datos) el.style.setProperty(`--${k}`, datos[k].toFixed(4));
      if (clase === "rollo") el.append(document.createElement("i"));
      nuevas.push(el);
    };
    if (tipo !== "patio-pasto") {
      const acerca = 1.0092; // las hojas salen del muro y se ven un poco más grandes
      const lista = [];
      for (let fila = 0; fila < 4; fila++) {
        for (let col = -1; col < 13; col++) {
          const x = 50 + ((col - 6) / 12) * 100 * acerca;
          const y = 6.67 + (46.66 - fila * 16.667 - 6.67) * acerca;
          const azar = (Math.abs(col * 7 + fila * 13) % 5) / 5; // siempre el mismo, para que no brinque al cambiar de tamaño
          if (x + 8.4 > orilla && x < 100 - orilla) lista.push({ x, y, h: Math.min(16.82, 63.4 - y), gira: azar * 24 - 10, turno: col + fila * 1.6 + azar * 2.4 });
        }
      }
      lista.sort((p, q) => p.turno - q.turno);
      const hasta = tipo === "patio-dos" ? 0.6 : 1;
      const paso = hasta / (lista.length + 9);
      lista.forEach(({ x, y, h, gira }, i) => poner("panel", { x, y, h, gira, s: i * paso, d: paso * 10 }));
    }
    if (tipo !== "patio-follaje") {
      const desde = tipo === "patio-dos" ? 0.36 : 0;
      const largo = 1 - desde;
      const turnos = [0, 1, 2].map((i) => ({ a: -50 + i * 33.333, s: desde + i * largo * 0.17, d: largo * 0.66 }));
      turnos.forEach((t) => poner("tira", t));
      turnos.forEach((t) => poner("rollo", t));
    }
    piezas.replaceChildren(...nuevas);
  }

  const esPatio = escena.dataset.tela.startsWith("patio");
  const armar = esPatio ? armarPatio : armarMuro;
  if (piezas) {
    armar();
    window.addEventListener("resize", armar);
    // las otras opciones se bajan cuando la página ya cargó, para que al elegirlas no parpadeen
    window.addEventListener("load", () => {
      const chico = window.matchMedia("(max-width: 699.98px)").matches ? "-m" : "";
      const carpeta = esPatio ? "pasto-follaje" : "muro-tv";
      botones.forEach((b) => (esPatio ? ["-luz"] : ["", "-luz"]).forEach((luz) => {
        new Image().src = `/assets/${carpeta}/${b.dataset.poneTela.split("-")[1]}${luz}${chico}.webp`;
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

  // al abrir la página, el patio se queda un instante como está, para que se entienda, y arranca despacio
  const suave = piezas && escena.dataset.tela.startsWith("patio");
  let curva = suave ? (k) => (1 - Math.cos(Math.PI * k)) / 2 : (k) => 1 - Math.pow(1 - k, 3);
  const espera = suave ? 250 : 0;
  const dura = suave ? 4200 : 3200;

  // persiana o cortina: dónde quedó (o a dónde va) y la tela que falta poner mientras se abre
  let destino = final;
  let telaPendiente = null;
  function ponerTela() {
    if (telaPendiente) escena.dataset.tela = telaPendiente;
    telaPendiente = null;
  }

  function mover(hasta, ms, pausa = 0, alLlegar = null) {
    cancelAnimationFrame(anim);
    const desde = baja;
    const t0 = performance.now() + pausa;
    const paso = (t) => {
      const k = Math.min(1, Math.max(0, (t - t0) / ms));
      poner(desde + (hasta - desde) * curva(k));
      if (k < 1) anim = requestAnimationFrame(paso);
      else if (alLlegar) alLlegar();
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
    ponerTela();
    arrastre = { desde: punto(e), baja };
    escena.setPointerCapture(e.pointerId);
    e.preventDefault();
    tirador.focus({ preventScroll: true });
  });
  escena.addEventListener("pointermove", (e) => {
    if (!arrastre) return;
    poner(arrastre.baja + (punto(e) - arrastre.desde) / recorrido());
    destino = baja;
  });
  ["pointerup", "pointercancel"].forEach((n) => escena.addEventListener(n, () => (arrastre = null)));

  tirador.addEventListener("keydown", (e) => {
    const v = { ArrowDown: baja + 0.08, ArrowUp: baja - 0.08, ArrowRight: baja + 0.08, ArrowLeft: baja - 0.08, Home: MIN, End: 1 }[e.key];
    if (v === undefined) return;
    e.preventDefault();
    cancelAnimationFrame(anim);
    ponerTela();
    poner(v);
    destino = baja;
  });

  botones.forEach((b) =>
    b.addEventListener("click", () => {
      const otra = (telaPendiente || escena.dataset.tela) !== b.dataset.poneTela;
      telaPendiente = b.dataset.poneTela;
      const abreYCierra = otra && !seInstala && conMovimiento;
      if (!abreYCierra) ponerTela();
      if (piezas) armar();
      botones.forEach((x) => x.setAttribute("aria-pressed", String(x === b)));
      const a = document.createElement("a");
      a.href = b.dataset.href;
      a.textContent = b.dataset.enlace;
      que.replaceChildren(`${b.dataset.texto} `, a);
      // papel o piso: se quita el anterior, se ve lo viejo y se instala el nuevo
      if (seInstala && conMovimiento) {
        if (suave) curva = (k) => Math.sin((Math.PI / 2) * k); // al elegir, el patio responde de inmediato
        poner(0);
        mover(final, piezas ? dura : 1900);
      }
      // persiana o cortina: se abre rápido con la tela anterior y se cierra con la nueva, hasta donde estaba
      if (abreYCierra) {
        const vuelve = destino < 0.4 ? final : destino; // si estaba casi abierta, se cierra para que se vea la tela
        mover(Math.max(MIN, horizontal ? 0.25 : 0.3), 320, 0, () => {
          ponerTela();
          destino = vuelve;
          mover(vuelve, 900);
        });
      }
    })
  );

  escena.classList.add("lista");
  final = baja;
  destino = final;
  poner(final);
  // una sola entrada: la tela se cierra (o el papel se cuelga) al abrir la página
  if (!location.hash && conMovimiento) {
    poner(seInstala ? 0 : horizontal ? 0.25 : 0.3);
    setTimeout(() => mover(final, piezas ? dura : 1500, espera), 350);
  }
})();

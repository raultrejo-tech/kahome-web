/* ============================================================
   KAHOME — páginas por producto (/persianas/, /cortinas/, /papel-tapiz/, /piso-spc/, /muro-tv/, /pasto-y-follaje/)
   No carga script2.js: ese archivo es de la portada (cotizador y tarjetas).
   Orden de carga en la página: tracking.js → origen.js → producto.js
   ============================================================ */
(function () {
  const WHATSAPP = "5219993929306";
  // frase según de dónde llegó el visitante (origen.js); si no cargó, «Vi su página»
  const frase = (window.KAHOME_ORIGEN && window.KAHOME_ORIGEN.frase) || "Vi su página";
  // cada página dice qué le interesa en <body data-wa-interes="Quiero cotizar persianas a la medida">
  const interes = document.body.dataset.waInteres || "Quiero cotizar para mi casa";
  // la foto que se le pide en el mensaje: <body data-wa-foto="mi ventana">
  const foto = document.body.dataset.waFoto || "mi espacio";
  // un botón puede ser más específico con su propio data-wa-interes («Quiero cotizar persianas screen»)
  const waUrl = (que, foto) =>
    `https://wa.me/${WHATSAPP}?text=${encodeURIComponent(`¡Hola Kahome! ${frase}. ${que}; les mando foto de ${foto}.`)}`;

  // en el navegador de Facebook/Instagram se abre en la misma pestaña (igual que en la portada)
  const enAppDeMeta = /FBAN|FBAV|FB_IAB|Instagram/i.test(navigator.userAgent);
  document.querySelectorAll("[data-wa-link]").forEach((el) => {
    el.href = waUrl(el.dataset.waInteres || interes, el.dataset.waFoto || foto);
    if (enAppDeMeta) return;
    el.target = "_blank";
    el.rel = "noopener";
  });

  /* ---- Saltos suaves solo cuando la página ya cargó (ver v2.css) ---- */
  window.addEventListener("load", () => {
    setTimeout(() => document.documentElement.classList.add("is-loaded"), 100);
  });

  /* ---- Header: transparente sobre el inicio, sólido al hacer scroll ---- */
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

  /* ---- Barra de secciones: marca la que se está viendo ---- */
  const sub = document.getElementById("pSub"); // /proyectos/ no la tiene
  if (sub) {
    const subItems = [...sub.querySelectorAll(".p-sub-links a")].map((link) => ({
      link,
      target: document.querySelector(link.getAttribute("href")),
    }));
    const subLinks = sub.querySelector(".p-sub-links");
    let marcada = null;
    const markCurrent = () => {
      const line = sub.getBoundingClientRect().bottom + window.innerHeight * 0.25;
      let current = null;
      subItems.forEach((item) => {
        if (item.target.getBoundingClientRect().top <= line) current = item;
      });
      subItems.forEach((item) => {
        if (item === current) item.link.setAttribute("aria-current", "location");
        else item.link.removeAttribute("aria-current");
      });
      // en celular no caben todas: la sección actual se acerca sola
      if (current !== marcada) subLinks.scrollLeft = current ? current.link.offsetLeft : 0;
      marcada = current;
    };
    markCurrent();
    window.addEventListener("scroll", markCurrent, { passive: true });
    window.addEventListener("resize", markCurrent);
  }

  /* ---- Comparativa en celular: pestañas para ver un tipo a la vez ----
     Sin JS queda la tabla completa, que se desliza a los lados. */
  const compara = document.querySelector(".compare-wrap");
  if (compara) {
    const tabs = document.createElement("div");
    tabs.className = "compare-tabs";
    tabs.setAttribute("role", "group");
    tabs.setAttribute("aria-label", "Elige qué tipo ver");
    const ver = (n) => {
      compara.dataset.ver = n;
      [...tabs.children].forEach((b, i) => b.setAttribute("aria-pressed", String(i + 1 === n)));
    };
    [...compara.querySelectorAll("thead th")].slice(1).forEach((th, i) => {
      const b = document.createElement("button");
      b.type = "button";
      b.textContent = th.dataset.corto || th.textContent;
      b.addEventListener("click", () => ver(i + 1));
      tabs.append(b);
    });
    compara.before(tabs);
    ver(1);
  }

  /* ---- Aparecer al hacer scroll (.reveal empieza oculto en styles.css) ---- */
  if ("IntersectionObserver" in window) {
    const observer = new IntersectionObserver(
      (entries) => {
        entries.forEach((entry) => {
          if (!entry.isIntersecting) return;
          entry.target.classList.add("is-visible");
          observer.unobserve(entry.target);
        });
      },
      { threshold: 0.12, rootMargin: "0px 0px -40px 0px" }
    );
    document.querySelectorAll(".reveal").forEach((el) => observer.observe(el));
  } else {
    document.querySelectorAll(".reveal").forEach((el) => el.classList.add("is-visible"));
  }

  /* ---- Año del footer ---- */
  const year = document.getElementById("year");
  if (year) year.textContent = new Date().getFullYear();
})();

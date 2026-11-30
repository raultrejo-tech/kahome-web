/* ============================================================
   KAHOME — páginas por producto (/persianas/, /cortinas/, /papel-tapiz/)
   No carga script2.js: ese archivo es de la portada (cotizador y tarjetas).
   Orden de carga en la página: tracking.js → origen.js → producto.js
   ============================================================ */
(function () {
  const WHATSAPP = "5219993929306";
  // frase según de dónde llegó el visitante (origen.js); si no cargó, «Vi su página»
  const frase = (window.KAHOME_ORIGEN && window.KAHOME_ORIGEN.frase) || "Vi su página";
  // cada página dice qué le interesa en <body data-wa-interes="Me interesan persianas a la medida">
  const interes = document.body.dataset.waInteres || "Me interesan sus productos";
  const mensaje = `¡Hola Kahome! ${frase}. ${interes} y me gustaría una cotización.`;
  const waUrl = `https://wa.me/${WHATSAPP}?text=${encodeURIComponent(mensaje)}`;

  // en el navegador de Facebook/Instagram se abre en la misma pestaña (igual que en la portada)
  const enAppDeMeta = /FBAN|FBAV|FB_IAB|Instagram/i.test(navigator.userAgent);
  document.querySelectorAll("[data-wa-link]").forEach((el) => {
    el.href = waUrl;
    if (enAppDeMeta) return;
    el.target = "_blank";
    el.rel = "noopener";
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

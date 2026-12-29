/* KAHOME — botón para volver arriba, en todas las páginas (estilos en tema.css). Sale después de bajar una pantalla. */
(function () {
  const boton = document.createElement("button");
  boton.type = "button";
  boton.className = "subir";
  boton.setAttribute("aria-label", "Volver arriba");
  boton.innerHTML =
    '<svg viewBox="0 0 20 20" width="20" height="20" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M10 17V3M4 9l6-6 6 6"/></svg>';
  boton.addEventListener("click", () => {
    window.scrollTo({ top: 0 });
    // quien navega con teclado sigue desde el principio de la página
    document.querySelector(".header-logo").focus({ preventScroll: true });
  });
  document.body.append(boton);
  const revisar = () => boton.classList.toggle("se-ve", window.scrollY > window.innerHeight);
  revisar();
  window.addEventListener("scroll", revisar, { passive: true });
})();

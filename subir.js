/* KAHOME — botón para volver arriba, en todas las páginas (estilos en tema.css). Sale al regresar hacia arriba, después de bajar una pantalla; al bajar se quita para no tapar enlaces. */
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
  let antes = window.scrollY;
  const revisar = () => {
    const y = window.scrollY;
    if (y <= window.innerHeight) boton.classList.remove("se-ve");
    else if (Math.abs(y - antes) < 8) return; // movimientos mínimos del dedo
    else boton.classList.toggle("se-ve", y < antes);
    antes = y;
  };
  revisar();
  window.addEventListener("scroll", revisar, { passive: true });
})();

// iPhone solo muestra el efecto al tocar (:active) si la página escucha toques
document.addEventListener("touchstart", () => {}, { passive: true });

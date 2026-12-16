const contraste = document.querySelector("#contraste");
function cambiarContraste(activo) {
  document.body.classList.toggle("alto", activo);
  contraste.setAttribute("aria-pressed", String(activo));
}
try { cambiarContraste(localStorage.getItem("alto") === "1"); } catch { cambiarContraste(false); }
contraste.addEventListener("click", () => {
  const activo = !document.body.classList.contains("alto");
  cambiarContraste(activo);
  try { localStorage.setItem("alto", activo ? "1" : "0"); } catch { /* Modo temporal. */ }
});

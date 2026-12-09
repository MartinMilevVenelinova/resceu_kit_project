const form = document.querySelector("#alerta");
const estado = document.querySelector("#estado");
async function cargar() {
  const r = await fetch("/api/kits?categoria=" + encodeURIComponent("Médico/Trauma"));
  if (!r.ok) throw new Error("No se pudo consultar el inventario.");
  const kits = await r.json();
  form.elements.kit.replaceChildren(...kits.map(k => new Option(
    k.nombre + (k.bloqueado ? " · reservado" : " · venta habilitada"), k.id)));
}
form.onsubmit = async e => {
  e.preventDefault();
  try {
    const r = await fetch("/api/alerta", {method:"POST",
      headers:{"Content-Type":"application/json","Authorization":"Bearer " + form.elements.clave.value},
      body:JSON.stringify({kit:form.elements.kit.value, activa:form.elements.accion.value === "activar"})});
    const datos = await r.json();
    if (!r.ok) throw new Error(datos.error);
    await cargar();
    estado.textContent = "Inventario actualizado.";
  } catch (error) { estado.textContent = error.message; }
};
cargar().catch(error => { estado.textContent = error.message; });

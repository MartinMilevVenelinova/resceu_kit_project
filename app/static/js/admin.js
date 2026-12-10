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
      body:JSON.stringify({...(form.elements.codigo_postal.value ? {codigo_postal: form.elements.codigo_postal.value} : {kit:form.elements.kit.value}), activa:form.elements.accion.value === "activar"})});
    const datos = await r.json();
    if (!r.ok) throw new Error(datos.error);
    await cargar();
    estado.textContent = "Inventario actualizado.";
  } catch (error) { estado.textContent = error.message; }
};
cargar().catch(error => { estado.textContent = error.message; });

const emision = document.querySelector("#emitir");
emision.onsubmit = async event => {
  event.preventDefault();
  const salida = document.querySelector("#bono-emitido");
  const boton = emision.querySelector("button");
  boton.disabled = true;
  salida.textContent = "";
  try {
    const r = await fetch("/api/bonos/emitir", {method:"POST",
      headers:{"Content-Type":"application/json", Authorization:"Bearer " + emision.elements.clave.value},
      body:JSON.stringify({direccion:emision.elements.direccion.value, revisado:emision.elements.revisado.checked})});
    const datos = await r.json();
    if (!r.ok) throw new Error(datos.error);
    salida.textContent = "Código para el hogar: " + datos.bono;
    emision.reset();
  } catch (error) { salida.textContent = error.message; }
  finally { boton.disabled = false; }
};

import "./contraste.js?v=e2";

const acceso = document.querySelector("#acceso");
const gestion = document.querySelector("#gestion");
const estado = document.querySelector("#estado");
const alerta = document.querySelector("#alerta");
const despacho = document.querySelector("#despacho");
const emitir = document.querySelector("#emitir");
let clave = "";
let solicitud = null;
let reservas = [];

async function enviar(ruta, datos) {
  const respuesta = await fetch("/api/" + ruta, {
    method: "POST",
    headers: {"Content-Type": "application/json", Authorization: "Bearer " + clave},
    body: JSON.stringify(datos)
  });
  const resultado = await respuesta.json();
  if (!respuesta.ok) throw new Error(resultado.error);
  return resultado;
}

function cargarOpciones(select, kits) {
  const anterior = select.value;
  select.replaceChildren(...kits.map(k => new Option(k.nombre, k.id)));
  if (kits.some(k => k.id === anterior)) select.value = anterior;
}

function ajustarLimite() {
  const kit = reservas.find(k => k.id === despacho.elements.kit.value);
  despacho.elements.cantidad.max = String(kit?.stock ?? 0);
  despacho.querySelector("button").disabled = !kit;
  despacho.elements.kit.disabled = !kit;
  if (!kit) despacho.elements.kit.replaceChildren(new Option("Sin kits reservados", ""));
}

async function actualizar() {
  const datos = await enviar("inventario", {});
  const cuerpo = document.querySelector("#existencias");
  cuerpo.replaceChildren();
  for (const kit of datos.kits) {
    const fila = cuerpo.insertRow();
    const nombre = document.createElement("th");
    nombre.scope = "row";
    nombre.textContent = kit.nombre;
    fila.append(nombre);
    fila.insertCell().textContent = kit.bloqueado ? 0 : kit.stock;
    fila.insertCell().textContent = kit.bloqueado ? kit.stock : 0;
    fila.insertCell().textContent = kit.bloqueado ? "Reservado" : kit.stock ? "Disponible" : "Agotado";
  }
  document.querySelector("#zonas").textContent = datos.zonas.length
    ? "Entregas suspendidas en " + datos.zonas.join(", ") : "Todas las zonas admiten entregas.";
  const lista = document.querySelector("#envios");
  lista.replaceChildren();
  for (const envio of datos.despachos) {
    const fila = document.createElement("li");
    fila.textContent = envio.fecha + " UTC · " + envio.nombre + " × " + envio.cantidad + " · CP " + envio.codigo_postal;
    lista.append(fila);
  }
  if (!datos.despachos.length) {
    const vacio = document.createElement("li");
    vacio.textContent = "Todavía no hay envíos.";
    lista.append(vacio);
  }
  cargarOpciones(alerta.elements.kit, datos.kits);
  reservas = datos.kits.filter(k => k.bloqueado && k.stock);
  cargarOpciones(despacho.elements.kit, reservas);
  ajustarLimite();
}

function elegirAmbito() {
  const zona = alerta.elements.ambito.value === "zona";
  document.querySelector("#por-kit").hidden = zona;
  alerta.elements.kit.disabled = zona;
  document.querySelector("#por-zona").hidden = !zona;
  alerta.elements.codigo_postal.disabled = !zona;
  document.querySelector("#detalle-alerta").textContent = zona
    ? "Suspende o restablece todas las entregas civiles en ese código postal."
    : "Reserva todo el stock de este kit o devuelve a la venta las unidades restantes.";
}
elegirAmbito();
alerta.elements.ambito.onchange = elegirAmbito;
despacho.oninput = () => { solicitud = null; };
despacho.elements.kit.onchange = ajustarLimite;

function alEnviar(form, accion) {
  form.onsubmit = async evento => {
    evento.preventDefault();
    const mensaje = form.querySelector('[role="status"]') || estado;
    mensaje.textContent = "Procesando…";
    form.inert = true;
    try {
      mensaje.textContent = await accion();
    } catch (error) {
      mensaje.textContent = error.message;
    } finally {
      form.inert = false;
    }
  };
}

alEnviar(acceso, async () => {
  clave = acceso.elements.clave.value;
  await actualizar();
  acceso.reset();
  acceso.hidden = true;
  gestion.hidden = false;
  document.querySelector("#actualizar").focus();
  return "Inventario actualizado.";
});

document.querySelector("#actualizar").onclick = async () => {
  try {
    await actualizar();
    estado.textContent = "Inventario actualizado.";
  } catch (error) { estado.textContent = error.message; }
};
function cerrarSesion() {
  clave = "";
  gestion.hidden = true;
  acceso.hidden = false;
  acceso.reset();
  document.querySelector("#bono-emitido").textContent = "";
  estado.textContent = "";
}
window.addEventListener("pagehide", cerrarSesion);
document.querySelector("#salir").onclick = () => {
  cerrarSesion();
  location.reload();
};

async function refrescarTrasCambio(texto) {
  try { await actualizar(); }
  catch { return texto + " Actualiza el inventario para ver las existencias."; }
  return texto;
}

alEnviar(alerta, async () => {
  const campos = alerta.elements;
  const destino = campos.ambito.value === "zona"
    ? {codigo_postal: campos.codigo_postal.value} : {kit: campos.kit.value};
  const activa = campos.accion.value === "activar";
  await enviar("alerta", {...destino, activa});
  return refrescarTrasCambio(activa ? "Alerta activada." : "Alerta desactivada.");
});

alEnviar(despacho, async () => {
  const campos = despacho.elements;
  solicitud ||= crypto.randomUUID();
  await enviar("despachos", {
    solicitud, kit: campos.kit.value,
    cantidad: campos.cantidad.valueAsNumber, codigo_postal: campos.codigo_postal.value
  });
  solicitud = null;
  despacho.reset();
  return refrescarTrasCambio("Envío registrado.");
});

alEnviar(emitir, async () => {
  const datos = await enviar("bonos/emitir", {
    usuario: emitir.elements.usuario.value, direccion: emitir.elements.direccion.value, revisado: emitir.elements.revisado.checked
  });
  emitir.reset();
  return "Código para el hogar: " + datos.bono;
});

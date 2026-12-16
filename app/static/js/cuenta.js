// El servidor identifica al usuario mediante una cookie HttpOnly.
const buscar = selector => document.querySelector(selector);
const form = buscar("#identidad");
const campos = form.elements;
const aviso = buscar("#estado-cuenta");
const salir = buscar("#desconectar");
const canal = "BroadcastChannel" in window ? new BroadcastChannel("resceu.cuenta") : null;
let actual = {usuario:null};
let revision = 0;
let registrar = false;
let ocupada = false;

export function sesion() { return actual; }

function mostrarPedidos(pedidos) {
  const historial = buscar("#historial");
  historial.replaceChildren();
  if (!pedidos.length) historial.textContent = "Todavía no has hecho ningún pedido.";
  for (const pedido of pedidos) {
    const fila = document.createElement("div");
    fila.className = "pedido-propio";
    const enlace = document.createElement("a");
    enlace.href = "/pedido/" + pedido.id;
    enlace.textContent = "Pedido " + pedido.id.slice(0,8).toUpperCase() + " · Ver resumen";
    const total = document.createElement("strong");
    total.textContent = (pedido.total / 100).toLocaleString("es-ES", {style:"currency", currency:"EUR"});
    fila.append(enlace, total);
    historial.append(fila);
  }
}

function ocultarClave() {
  buscar("#ver-clave").checked = false;
  campos.clave.type = campos.copia.type = "password";
  campos.clave.value = campos.copia.value = "";
}
buscar("#ver-clave").onchange = e => {
  campos.clave.type = campos.copia.type = e.target.checked ? "text" : "password";
};

export function vistaCuenta(conCarrito) {
  const alta = location.hash === "#/registro";
  if (alta !== registrar || !["#/cuenta","#/registro"].includes(location.hash)) {
    ocultarClave();
    aviso.textContent = "";
  }
  registrar = alta;
  const volver = buscar("#volver-cuenta");
  volver.href = conCarrito ? "#/carrito" : "#catalogo";
  volver.textContent = conCarrito ? "← Volver a tu carrito" : "← Volver a los kits";
  buscar("#motivo").textContent = conCarrito
    ? "Tus kits siguen en el carrito. Al continuar volverás a la entrega y el pago."
    : "Consulta tus pedidos y descarga tus facturas de prueba.";
  buscar("#acceso").hidden = !!actual.usuario;
  buscar("#perfil").hidden = !actual.usuario;
  buscar("#titulo-acceso").textContent = form.querySelector("button").textContent =
    alta ? "Crear cuenta" : "Iniciar sesión";
  campos.clave.autocomplete = alta ? "new-password" : "current-password";
  campos.copia.disabled = !alta;
  for (const id of ["#ayuda-alias","#ayuda-clave","#repetir"]) buscar(id).hidden = !alta;
  buscar(".alternar span").textContent = alta ? "¿Ya tienes cuenta?" : "¿Es tu primera vez?";
  buscar(".alternar a").href = alta ? "#/cuenta" : "#/registro";
  buscar(".alternar a").textContent = alta ? "Iniciar sesión" : "Crear cuenta";
}

function actualizar(datos, cerrar = false) {
  revision++;
  const anterior = actual.usuario;
  actual = datos;
  buscar("#acceso-cuenta span").textContent = datos.usuario ? "Mi cuenta" : "Iniciar sesión";
  buscar("#titular").textContent = datos.usuario || "";
  buscar("#saludo").textContent = datos.usuario ? "Hola, " + datos.usuario : "";
  buscar("#bono-cuenta").hidden = !datos.bono;
  mostrarPedidos(datos.pedidos || []);
  window.dispatchEvent(new CustomEvent("cuenta", {detail:{anterior, cerrar}}));
}

export function caducar() {
  actualizar({usuario:null});
  return "Tu sesión ya no está activa. Inicia sesión para continuar con los kits de tu carrito.";
}

async function enviar(accion, datos) {
  const r = await fetch("/api/" + accion, {
    method:"POST", headers:{"Content-Type":"application/json"}, body:JSON.stringify(datos)
  });
  const resultado = await r.json();
  if (!r.ok) throw new Error(resultado.error);
  return resultado;
}

export async function consultarSesion() {
  if (ocupada) return;
  const version = ++revision;
  try {
    const r = await fetch("/api/sesion", {cache:"no-store"});
    if (!r.ok) throw new Error();
    const datos = await r.json();
    if (version === revision) actualizar(datos);
  } catch {
    if (version === revision) aviso.textContent = "No se pudo consultar la sesión. Vuelve a intentarlo.";
  }
}

export async function desconectar() {
  if (ocupada) return false;
  ocupada = true;
  revision++;
  salir.disabled = true;
  try {
    actualizar(await enviar("salir", {}), true);
    canal?.postMessage("salir");
    aviso.textContent = "Sesión cerrada.";
    return true;
  } catch {
    aviso.textContent = "No se pudo cerrar la sesión. Vuelve a intentarlo.";
    return false;
  } finally { salir.disabled = ocupada = false; }
}

export function iniciarCuenta(tieneCarrito) {
  salir.onclick = desconectar;
  form.onsubmit = async e => {
    e.preventDefault();
    if (ocupada) return;
    if (registrar && campos.clave.value !== campos.copia.value) {
      aviso.textContent = "Las contraseñas no coinciden.";
      campos.copia.focus();
      return;
    }
    ocupada = true;
    revision++;
    form.inert = true;
    aviso.textContent = "Un momento…";
    try {
      const datos = await enviar(registrar ? "registro" : "login", {
        usuario:campos.usuario.value.trim(), clave:campos.clave.value
      });
      form.reset();
      ocultarClave();
      aviso.textContent = "";
      actualizar(datos);
      canal?.postMessage("entrar");
      if (["#/registro","#/cuenta"].includes(location.hash)) {
        location.replace(tieneCarrito() ? "#/carrito" : "#/cuenta");
        if (!tieneCarrito()) salir.focus();
      }
    } catch (error) {
      aviso.textContent = error.message;
    } finally { form.inert = ocupada = false; }
  };
  if (canal) canal.onmessage = e => e.data === "salir" ? actualizar({usuario:null}, true) : consultarSesion();
  window.addEventListener("pageshow", e => { if (e.persisted) consultarSesion(); });
  document.addEventListener("visibilitychange", () => { if (!document.hidden) consultarSesion(); });
  consultarSesion();
}

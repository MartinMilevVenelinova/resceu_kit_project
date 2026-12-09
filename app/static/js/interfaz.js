import {calcularSuministros72h} from "./calculadora.js";

const hogar = document.querySelector("#hogar");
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
function actualizar() {
  const datos = ["adultos","ninos","mayores","dias"].map(n => hogar.elements[n].valueAsNumber);
  const r = calcularSuministros72h(...datos);
  const formato = new Intl.NumberFormat("es-ES", {useGrouping:"always"});
  document.querySelector("#raciones").textContent = r
    ? formato.format(r.agua) + " L de agua · " + formato.format(r.kcal) + " kcal · Botiquines: " + r.botiquines
    : "Introduce números enteros válidos y al menos una persona.";
  document.querySelector("#sugerencia").hidden = !r;
}
hogar.addEventListener("input", actualizar);
hogar.addEventListener("submit", e => e.preventDefault());
actualizar();

const kits = document.querySelector("#kits");
const filtro = document.querySelector("#filtro");
const compra = document.querySelector("#compra");
const estado = document.querySelector("#estado");
const ficha = document.querySelector("#ficha");
const carrito = new Map();
const euros = centimos => (centimos / 100).toLocaleString("es-ES", {style:"currency", currency:"EUR"});
let catalogo = [];
let solicitud = null;
let enviando = false;

function elemento(etiqueta, texto) {
  const nodo = document.createElement(etiqueta);
  nodo.textContent = texto;
  return nodo;
}
function modificar(id, cantidad) {
  const kit = catalogo.find(k => k.id === id);
  if (!Number.isInteger(cantidad) || cantidad < 0 || cantidad > kit.stock) {
    estado.textContent = "Cantidad no disponible. Stock: " + kit.stock;
    return false;
  }
  if (cantidad) carrito.set(id, cantidad);
  else carrito.delete(id);
  solicitud = null;
  estado.textContent = "Carrito actualizado.";
  verCarrito();
  return true;
}
function verCatalogo() {
  kits.replaceChildren();
  for (const k of catalogo.filter(k => !filtro.value || k.categoria === filtro.value)) {
    const card = document.createElement("article");
    card.id = "cat-" + k.id;
    card.tabIndex = -1;
    const boton = elemento("button", k.bloqueado ? "Reservado por Alerta Roja" : "Añadir al carrito");
    boton.type = "button";
    boton.disabled = k.bloqueado || !k.stock;
    boton.setAttribute("aria-label", boton.textContent + ": " + k.nombre);
    boton.onclick = () => modificar(k.id, (carrito.get(k.id) || 0) + 1);
    const detalle = document.createElement("details");
    detalle.append(elemento("summary", "Ficha del kit"), elemento("p", k.categoria + " · " + k.descripcion));
    card.append(elemento("h3", k.nombre), detalle,
      elemento("p", euros(k.precio) + " sin IVA · " + k.stock + " disponibles"), boton);
    kits.append(card);
  }
}
function verCarrito() {
  const lineas = document.querySelector("#lineas");
  lineas.replaceChildren();
  let base = 0;
  if (!carrito.size) lineas.append(elemento("p","El carrito está vacío."));
  for (const [id, cantidad] of carrito) {
    const k = catalogo.find(k => k.id === id);
    const fila = document.createElement("div");
    fila.className = "acciones";
    const etiqueta = elemento("label", k.nombre);
    const input = document.createElement("input");
    Object.assign(input,{type:"number",min:"1",max:String(k.stock),value:String(cantidad)});
    input.id = "cantidad-" + id;
    input.onchange = () => {
      if (modificar(id,input.valueAsNumber)) document.getElementById(input.id)?.focus();
      else input.value = String(cantidad);
    };
    etiqueta.append(input);
    const quitar = elemento("button","Quitar");
    quitar.setAttribute("aria-label","Quitar " + k.nombre);
    quitar.onclick = () => {
      modificar(id,0);
      (lineas.querySelector("input") || document.querySelector("#cat-" + id + " button"))?.focus();
    };
    fila.append(etiqueta,quitar);
    lineas.append(fila);
    base += k.precio * cantidad;
  }
  const descuento = compra.elements.familia.checked ? Math.round(base * 15 / 100) : 0;
  const iva = Math.round((base - descuento) * 21 / 100);
  document.querySelector("#importe").textContent = "Base " + euros(base) + " · Descuento " +
    euros(descuento) + " · IVA " + euros(iva) + " · Total " + euros(base - descuento + iva);
  compra.querySelector("button").disabled = !carrito.size || enviando;
}
async function cargar() {
  const respuesta = await fetch("/api/kits", {cache:"no-store"});
  if (!respuesta.ok) throw new Error("No se pudo cargar el catálogo.");
  catalogo = await respuesta.json();
  if (filtro.options.length === 1) {
    for (const k of catalogo) filtro.add(new Option(k.categoria,k.categoria));
  }
  const familiar = catalogo.find(k => k.id === "familiar");
  document.querySelector("#sugerencia").textContent = "Ver kit familiar · " + euros(familiar.precio) + " sin IVA";
  verCatalogo();
  verCarrito();
}
document.querySelector("#sugerencia").addEventListener("click", () => {
  filtro.value = "";
  verCatalogo();
  document.querySelector("#cat-familiar")?.focus();
});
filtro.onchange = verCatalogo;
compra.oninput = () => { solicitud = null; verCarrito(); };
compra.onsubmit = async e => {
  e.preventDefault();
  if (enviando || !carrito.size) return;
  enviando = true;
  verCarrito();
  const datos = {
    solicitud: solicitud ||= crypto.randomUUID(),
    lineas: Object.fromEntries(carrito),
    familia: compra.elements.familia.checked,
    pago: compra.elements.pago.value,
    direccion: compra.elements.direccion.value.trim()
  };
  document.querySelector("main").inert = true;
  try {
    const r = await fetch("/api/pedidos",{method:"POST",headers:{"Content-Type":"application/json"},body:JSON.stringify(datos)});
    const recibo = await r.json();
    if (!r.ok) throw new Error(recibo.error);
    carrito.clear();
    solicitud = null;
    compra.reset();
    ficha.href = recibo.ficha;
    ficha.download = "ficha-resiliencia.pdf";
    ficha.hidden = false;
    ficha.click();
    estado.textContent = "Pedido confirmado. Total: " + euros(recibo.total) + ".";
  } catch (error) { estado.textContent = error.message || "No se pudo confirmar el pedido."; }
  finally {
    enviando = false;
    document.querySelector("main").inert = false;
    verCarrito();
    try { await cargar(); } catch { estado.textContent += " Catálogo pendiente de actualizar."; }
  }
};
verCarrito();
cargar().catch(error => { estado.textContent = error.message; });

import {sesion, iniciarCuenta, vistaCuenta, caducar, desconectar, consultarSesion} from "./cuenta.js?v=cuentas1";
import {calcularSuministros72h} from "./calculadora.js?v=e2";

const hogar = document.querySelector("#hogar");
import "./contraste.js?v=e2";
const camposHogar = ["adultos", "ninos", "dias", "mayores", "mascotas", "lactantes"];
function leerHogar() {
  const cantidades = camposHogar.map(campo => hogar.elements[campo].valueAsNumber);
  return [...cantidades, hogar.elements.criterio.value === "perfiles"];
}
function actualizar() {
  const datos = leerHogar();
  const r = calcularSuministros72h(...datos);
  document.querySelector("#familia-plan").hidden = !r || datos[1] < 3;
  const formato = new Intl.NumberFormat("es-ES", {useGrouping:"always"});
  const salida = document.querySelector("#raciones");
  if (r) {
    const medidas = [[r.agua, "Litros de agua"], [r.kcal, "Kilocalorías"], [r.botiquines, "Botiquines"]];
    salida.replaceChildren(...medidas.map(([valor, unidad]) => {
      const dato = elemento("div", "");
      dato.append(elemento("strong", formato.format(valor)), elemento("span", unidad));
      return dato;
    }));
  } else {
    salida.textContent = "Revisa las cantidades. Indica al menos una persona y cuenta los lactantes dentro del total de niños.";
  }
  document.querySelector("#sugerencia").hidden = !r;
  const comparativa = document.querySelector("#comparativa");
  comparativa.replaceChildren();
  if (r) {
    const familiar = provisionPorKit("familiar");
    const necesarios = Math.max(Math.ceil(r.agua / familiar.agua), Math.ceil(r.kcal / familiar.kcal));
    const faltanAgua = Math.max(0, r.agua - familiar.agua);
    const faltanKcal = Math.max(0, r.kcal - familiar.kcal);
    comparativa.append(elemento("h3", "¿Cuánto cubre un kit familiar?"),
      elemento("p", "Un kit aporta " + numero(familiar.agua) + " L y " + numero(familiar.kcal) + " kcal."),
      elemento("p", faltanAgua || faltanKcal
        ? "Tras un kit quedarían por cubrir " + numero(faltanAgua) + " L y " + numero(faltanKcal) + " kcal."
        : "Un kit cubre el agua y la energía estimadas."),
      elemento("strong", necesarios + (necesarios === 1 ? " kit familiar" : " kits familiares") + " para cubrir agua y energía desde cero."));
    const enCarrito = carrito.get("familiar") || 0;
    const medicos = carrito.get("medico") || 0;
    const kit = catalogo.find(k => k.id === "familiar");
    const pendientesMedicos = Math.max(0, r.botiquines - medicos);
    comparativa.append(elemento("p", "En tu carrito: " + unidadesDe(enCarrito, "kit familiar", "kits familiares") + " y " +
      unidadesDe(medicos, "botiquín", "botiquines") + ". Pendiente: " +
      numero(Math.max(0, r.agua - enCarrito * familiar.agua)) + " L, " +
      numero(Math.max(0, r.kcal - enCarrito * familiar.kcal)) + " kcal y " +
      unidadesDe(pendientesMedicos, "botiquín", "botiquines") + "."));
    const faltanKits = Math.max(0, necesarios - enCarrito);
    if (kit && faltanKits && necesarios <= kit.stock && !kit.bloqueado) {
      const completar = elemento("button", "Añadir " + faltanKits + (faltanKits === 1 ? " kit familiar" : " kits familiares"));
      completar.type = "button";
      completar.onclick = () => {
        if (modificar("familiar", necesarios)) {
          avisarEnCatalogo(kit, "Carrito actualizado", necesarios + (necesarios === 1 ? " kit familiar en tu carrito" : " kits familiares en tu carrito"));
          document.querySelector("#sugerencia").focus({preventScroll:true});
        }
      };
      comparativa.append(completar);
    }
    if (kit && necesarios > kit.stock) comparativa.append(elemento("p", "Existencias de kit familiar: " + kit.stock + "."));
  }
}

try {
  let guardado = JSON.parse(sessionStorage.getItem("resceu.hogar") || "null");
  if (Array.isArray(guardado) && guardado.length === 4) {
    const [adultos, ninos, mayores, dias] = guardado;
    guardado = [adultos, ninos, dias, mayores, 0, 0];
  }
  if (Array.isArray(guardado) && guardado.length === camposHogar.length) guardado.push(true);
  if (Array.isArray(guardado) && guardado.length === camposHogar.length + 1 && calcularSuministros72h(...guardado)) {
    hogar.elements.criterio.value = guardado.at(-1) ? "perfiles" : "general";
    camposHogar.forEach((campo, i) => { hogar.elements[campo].value = guardado[i]; });
  }
} catch { /* Se mantienen los valores iniciales. */ }
hogar.addEventListener("input", () => {
  const datos = leerHogar();
  try {
    if (calcularSuministros72h(...datos)) sessionStorage.setItem("resceu.hogar", JSON.stringify(datos));
  } catch { /* El plan sigue disponible al navegar. */ }
  actualizar();
});
hogar.addEventListener("submit", e => e.preventDefault());

const kits = document.querySelector("#kits");
const filtro = document.querySelector("#filtro");
const compra = document.querySelector("#compra");
const estado = document.querySelector("#estado");
const carrito = new Map();
const euros = centimos => ((centimos || 0) / 100).toLocaleString("es-ES", {style:"currency", currency:"EUR"});
const contenido = {
  familiar: [["💧", "Agua"], ["🥫", "Alimentos"], ["🔦", "Linterna"]],
  medico: [["✚", "Botiquín"], ["▤", "Gasas"], ["🩹", "Vendas"]],
  blackout: [["🔦", "Luz portátil"], ["📻", "Radio"], ["🔋", "Batería"]],
  mochila: [["🎒", "Mochila"], ["▧", "Manta térmica"], ["♪", "Silbato"]]
};
// Fichas comerciales ficticias del proyecto. Las cantidades corresponden a un kit.
const inventario = {
  familiar: [
    {nombre:"Agua potable", unidades:6, formato:"Botella de 1,5 L", litros:1.5},
    {nombre:"Lentejas guisadas", unidades:3, formato:"Lata abre fácil de 400 g · lentejas, zanahoria y tomate", kcal:360},
    {nombre:"Garbanzos con verduras", unidades:3, formato:"Lata abre fácil de 400 g · garbanzos, patata y espinaca", kcal:480},
    {nombre:"Galletas saladas de trigo", unidades:6, formato:"Paquete de 100 g", kcal:420},
    {nombre:"Barrita de avena y pasas", unidades:6, formato:"Barrita de 40 g", kcal:160},
    {nombre:"Linterna LED", unidades:1, formato:"De mano, con 2 pilas AA incluidas"},
    {nombre:"Mochila de transporte", unidades:1, formato:"25 L de capacidad · compartimento principal y bolsillo frontal"}
  ],
  medico: [
    {nombre:"Estuche de primeros auxilios", unidades:1, formato:"Textil con cremallera y separadores"},
    {nombre:"Gasas estériles", unidades:10, formato:"Sobres individuales · 10 × 10 cm"},
    {nombre:"Vendas elásticas", unidades:2, formato:"Rollos de 5 cm × 4 m"},
    {nombre:"Apósitos adhesivos", unidades:20, formato:"Tiras individuales de 72 × 19 mm"},
    {nombre:"Guantes de nitrilo", unidades:2, formato:"Pares de talla M"},
    {nombre:"Esparadrapo", unidades:1, formato:"Rollo de 2,5 cm × 5 m"},
    {nombre:"Tijeras de punta roma", unidades:1, formato:"Par de tijeras de 14 cm"}
  ],
  blackout: [
    {nombre:"Farol LED portátil", unidades:1, formato:"Con asa · 3 pilas AA incluidas"},
    {nombre:"Radio portátil", unidades:1, formato:"AM/FM · alimentación por manivela"},
    {nombre:"Batería externa", unidades:1, formato:"10.000 mAh · salida USB-A"},
    {nombre:"Cable de carga", unidades:1, formato:"USB-A a USB-C · 50 cm"},
    {nombre:"Bolsa organizadora", unidades:1, formato:"Textil con cierre de cremallera"}
  ],
  mochila: [
    {nombre:"Mochila de evacuación", unidades:1, formato:"20 L de capacidad · tirantes ajustables"},
    {nombre:"Manta térmica", unidades:1, formato:"Aluminizada · 160 × 210 cm desplegada"},
    {nombre:"Silbato de señalización", unidades:1, formato:"De plástico con orificio para cordón"}
  ]
};
function provisionPorKit(id) {
  return inventario[id].reduce((suma, item) => ({
    agua: suma.agua + item.unidades * (item.litros || 0),
    kcal: suma.kcal + item.unidades * (item.kcal || 0)
  }), {agua:0, kcal:0});
}
const formatoNumero = new Intl.NumberFormat("es-ES", {useGrouping:"always"});
const numero = valor => formatoNumero.format(valor);
const urlKit = id => "#/kit/" + id;
let catalogo = [];
let destacado = 0;
function mostrarDestacado() {
  const kit = catalogo[destacado];
  if (!kit) return;
  document.querySelector("#hero-categoria").textContent = kit.categoria;
  document.querySelector("#hero-nombre").textContent = kit.nombre;
  document.querySelector("#hero-desc").textContent = kit.descripcion;
  const foto = document.querySelector("#hero-img");
  foto.src = "/static/" + kit.id + ".jpg";
  foto.alt = kit.nombre + " con " + contenido[kit.id].map(item => item[1]).join(", ");
  document.querySelector("#hero-link").href = urlKit(kit.id);
  document.querySelector("#hero-items").replaceChildren(...contenido[kit.id].map(([icono, texto]) => {
    const item = elemento("li", "");
    const dibujo = elemento("span", icono);
    dibujo.setAttribute("aria-hidden", "true");
    item.append(dibujo, texto);
    return item;
  }));
  document.querySelector("#pagina").textContent = (destacado + 1) + " / " + catalogo.length;
}
function moverDestacado(paso) {
  if (!catalogo.length) return;
  destacado = (destacado + paso + catalogo.length) % catalogo.length;
  mostrarDestacado();
}
const hero = document.querySelector(".hero");
const rotacion = document.querySelector("#rotacion");
const movimiento = window.matchMedia("(prefers-reduced-motion: reduce)");
let pausa = movimiento.matches;
let temporizador;
function programarCarrusel() {
  clearTimeout(temporizador);
  const automatico = !hero.closest("[hidden]") && !pausa && !document.hidden && !hero.matches(":hover");
  document.querySelector("#diapositiva").setAttribute("aria-live", automatico ? "off" : "polite");
  rotacion.textContent = pausa ? "▶" : "Ⅱ";
  rotacion.setAttribute("aria-label", pausa ? "Reproducir carrusel" : "Pausar carrusel");
  if (automatico) temporizador = setTimeout(() => {
    moverDestacado(1);
    programarCarrusel();
  }, 10000);
}
hero.addEventListener("mouseenter", programarCarrusel);
hero.addEventListener("mouseleave", programarCarrusel);
hero.addEventListener("focusin", event => {
  if (event.target !== rotacion) pausa = true;
  programarCarrusel();
});
document.addEventListener("visibilitychange", programarCarrusel);
movimiento.addEventListener("change", () => { pausa = movimiento.matches; programarCarrusel(); });
rotacion.onclick = () => { pausa = !pausa; programarCarrusel(); };
programarCarrusel();
document.querySelector("#anterior").onclick = () => moverDestacado(-1);
document.querySelector("#siguiente").onclick = () => moverDestacado(1);
document.querySelector("#hero-link").onclick = () => {
  filtro.value = "";
  verCatalogo();
};
function mostrarMetodo() {
  const tarjeta = compra.elements.metodo.value === "tarjeta";
  document.querySelector("#apple").hidden = tarjeta;
  document.querySelector("#tarjeta").hidden = !tarjeta;
  document.querySelectorAll("#tarjeta input").forEach(input => { input.disabled = !tarjeta; });
}
compra.querySelectorAll("[name=metodo]").forEach(radio => radio.onchange = mostrarMetodo);
let solicitud = null;
let enviando = false;
let bonoValido = false;
let versionBono = 0;
const avisoBono = document.querySelector("#aviso-bono");
const aplicarBono = document.querySelector("#aplicar-bono");
const quitarBono = document.querySelector("#quitar-bono");
function invalidarBono() {
  versionBono++;
  bonoValido = false;
  solicitud = null;
  avisoBono.textContent = "";
  aplicarBono.disabled = false;
  quitarBono.hidden = !compra.elements.bono.value.trim();
  verCarrito();
}
for (const campo of [compra.elements.bono, compra.elements.direccion]) {
  campo.addEventListener("input", invalidarBono);
}
quitarBono.onclick = () => {
  compra.elements.bono.value = "";
  invalidarBono();
  avisoBono.textContent = "Pedido sin descuento.";
};
aplicarBono.onclick = async () => {
  invalidarBono();
  const version = versionBono;
  aplicarBono.disabled = true;
  avisoBono.textContent = "Comprobando bono…";
  try {
    if (!compra.elements.direccion.reportValidity()) throw new Error("Indica primero la dirección autorizada.");
    if (!compra.elements.bono.value.trim()) throw new Error("Escribe el código del bono.");
    const r = await fetch("/api/bonos/comprobar", {method:"POST",
      headers:{"Content-Type":"application/json"},
      body:JSON.stringify({usuario:sesion().usuario, bono:compra.elements.bono.value, direccion:compra.elements.direccion.value})});
    const datos = await r.json();
    if (version !== versionBono) return;
    if (r.status === 401) { estado.textContent = caducar(); return; }
    if (!r.ok) throw new Error(datos.error);
    bonoValido = true;
    avisoBono.textContent = "Bono válido. Se aplica el 15 % antes del IVA.";
  } catch (error) {
    if (version === versionBono) avisoBono.textContent = error.message;
  } finally {
    if (version === versionBono) { aplicarBono.disabled = bonoValido; verCarrito(); }
  }
};
const situaciones = {familiar:"Preparar el hogar", medico:"Primeros auxilios", blackout:"Corte de luz", mochila:"Evacuación"};
const conIva = precio => euros(precio + Math.round(precio * 21 / 100));

function unidadesDe(cantidad, singular, plural) {
  return numero(cantidad) + " " + (cantidad === 1 ? singular : plural);
}
function elemento(etiqueta, texto) {
  const nodo = document.createElement(etiqueta);
  nodo.textContent = texto;
  return nodo;
}
const cabecera = document.querySelector(".cabecera-tienda");
const accesoCarrito = document.querySelector(".acceso-carrito");
const contador = document.querySelector("#contador");
const avisoCarrito = document.querySelector("#aviso-carrito");
let cierreAviso;
new ResizeObserver(() => {
  document.documentElement.style.setProperty("--altura-cabecera", cabecera.offsetHeight + "px");
}).observe(cabecera);

function ocultarAviso() {
  clearTimeout(cierreAviso);
  avisoCarrito.hidden = true;
}
accesoCarrito.addEventListener("click", ocultarAviso);

function avisarEnCatalogo(kit, titulo, detalle) {
  document.querySelector("#aviso-foto").src = "/static/" + kit.id + ".jpg";
  document.querySelector("#aviso-titulo").textContent = titulo;
  document.querySelector("#aviso-detalle").textContent = detalle;
  document.querySelector("#anuncio").textContent = titulo + ". " + detalle;
  avisoCarrito.hidden = false;
  clearTimeout(cierreAviso);
  cierreAviso = setTimeout(ocultarAviso, 4000);
}

function anadirKit(kit) {
  const cantidad = carrito.get(kit.id) || 0;
  if (cantidad >= kit.stock) {
    avisarEnCatalogo(kit, "Has alcanzado el stock disponible", kit.nombre + " · " + cantidad + " en tu carrito");
    return;
  }
  if (modificar(kit.id, cantidad + 1)) {
    avisarEnCatalogo(kit, "Añadido al carrito", kit.nombre + " · " + (cantidad + 1) + " en tu carrito");
  }
}

function modificar(id, cantidad) {
  const kit = catalogo.find(k => k.id === id);
  if (!Number.isInteger(cantidad) || cantidad < 0 || cantidad > kit.stock) {
    estado.textContent = "Cantidad no disponible. Stock: " + kit.stock;
    return false;
  }
  ocultarAviso();
  if (cantidad) carrito.set(id, cantidad);
  else carrito.delete(id);
  guardarCarrito();
  solicitud = null;
  estado.textContent = "Carrito actualizado.";
  verCarrito();
  return true;
}
function resumenKit(id) {
  const provision = provisionPorKit(id);
  if (provision.agua) return numero(provision.agua) + " L de agua · " + numero(provision.kcal) + " kcal";
  return {medico:"Gasas, vendas y material de cura", blackout:"Luz, radio y batería de 10.000 mAh", mochila:"Mochila de 20 L, manta y silbato"}[id];
}

function fichaProducto(kit) {
  const fichaProducto = document.querySelector("#producto");
  const foto = document.createElement("img");
  Object.assign(foto, {src:"/static/" + kit.id + ".jpg", alt:kit.nombre});
  const intro = elemento("div", "");
  intro.className = "producto-intro";
  const compraKit = elemento("button", kit.bloqueado ? "Reservado por Alerta Roja" : kit.stock ? "Añadir al carrito" : "Agotado");
  compraKit.type = "button";
  compraKit.className = "primario";
  compraKit.disabled = kit.bloqueado || !kit.stock;
  compraKit.onclick = () => anadirKit(kit);
  intro.append(elemento("small", situaciones[kit.id]), elemento("h1", kit.nombre),
    elemento("p", kit.descripcion), elemento("strong", resumenKit(kit.id)),
    elemento("p", conIva(kit.precio) + " IVA incluido · " + kit.stock + " disponibles"), compraKit);
  const cabeceraProducto = elemento("div", "");
  cabeceraProducto.className = "producto-portada";
  cabeceraProducto.append(foto, intro);
  const tabla = document.createElement("table");
  tabla.className = "inventario";
  const columnas = tabla.createTHead().insertRow();
  for (const titulo of ["Artículo", "Unidades", "Formato y especificaciones"]) {
    const th = elemento("th", titulo);
    th.scope = "col";
    columnas.append(th);
  }
  const cuerpo = tabla.createTBody();
  for (const item of inventario[kit.id]) {
    const fila = cuerpo.insertRow();
    const nombre = elemento("th", item.nombre);
    nombre.scope = "row";
    let formato = item.formato;
    if (item.kcal) formato += " · " + numero(item.kcal) + " kcal por unidad · " + numero(item.kcal * item.unidades) + " kcal en total";
    if (item.litros) formato += " · " + numero(item.litros * item.unidades) + " L en total";
    fila.append(nombre, elemento("td", String(item.unidades)), elemento("td", formato));
  }
  const cobertura = elemento("aside", "");
  cobertura.className = "nota-cobertura";
  const aporte = provisionPorKit(kit.id);
  cobertura.append(elemento("h3", "Aporte a tu plan"),
    elemento("p", numero(aporte.agua) + " L de agua · " + numero(aporte.kcal) + " kcal · " +
      (kit.id === "medico" ? "1 botiquín" : "0 botiquines") + " por kit."));
  const plan = elemento("a", "Comparar con las necesidades de mi hogar →");
  plan.href = "#calculadora";
  cobertura.append(plan);
  fichaProducto.replaceChildren(cabeceraProducto, elemento("h2", "Qué incluye una unidad"),
    elemento("p", "Inventario del producto de demostración. La imagen es ilustrativa."), tabla, cobertura);
}

let vistaActiva;
function mostrarVista(enfocar = false) {
  const hash = location.hash;
  const producto = hash.startsWith("#/kit/") ? hash.slice(6) : "";
  vistaActiva = producto ? "producto" : ["#/carrito","#pedido"].includes(hash) ? "carrito"
    : ["#/cuenta","#/registro"].includes(hash) ? "cuenta"
    : hash === "#calculadora" ? "plan" : "tienda";
  for (const bloque of document.querySelectorAll("[data-vista]")) bloque.hidden = bloque.dataset.vista !== vistaActiva;
  const bloque = document.querySelector('[data-vista="' + vistaActiva + '"]');
  let titulo = {tienda:"Kits de emergencia", plan:"Calculadora de provisiones", carrito:"Tu carrito"}[vistaActiva];
  vistaCuenta(carrito.size > 0);
  if (vistaActiva === "cuenta") titulo = sesion().usuario ? "Mi cuenta" : document.querySelector("#titulo-acceso").textContent;
  if (producto) {
    const kit = catalogo.find(k => k.id === producto);
    titulo = kit?.nombre || "Ficha del kit";
    if (kit) fichaProducto(kit);
    else document.querySelector("#producto").textContent = catalogo.length ? "No se ha encontrado ese kit." : "Cargando ficha…";
  }
  document.title = titulo + " · rescEU-Kit";
  document.querySelectorAll(".cabecera-tienda a").forEach(a => {
    const activo = a.hash === hash || (a === accesoCarrito && vistaActiva === "carrito");
    if (activo) a.setAttribute("aria-current", "page");
    else a.removeAttribute("aria-current");
  });
  ocultarAviso();
  programarCarrusel();
  if (enfocar) {
    const destino = (hash === "#catalogo" ? kits.closest("section") : null) || bloque;
    destino.tabIndex = -1;
    destino.focus({preventScroll:true});
    destino.scrollIntoView({block:"start"});
  }
}
document.querySelector(".salto").onclick = event => {
  event.preventDefault();
  document.querySelector("#principal").focus();
};
window.addEventListener("hashchange", () => {
  mostrarVista(true);
  if (["cuenta","carrito"].includes(vistaActiva)) consultarSesion();
});

const claveCarrito = "resceu.carrito.v1";
function guardarCarrito() {
  try { sessionStorage.setItem(claveCarrito, JSON.stringify([...carrito])); } catch { /* Sigue disponible en esta página. */ }
}
document.querySelector("#limpiar").onclick = async () => {
  if (enviando || !confirm("¿Cerrar sesión y vaciar el carrito, el formulario y las preferencias de este navegador?")) return;
  if (!await desconectar()) {
    alert("No se pudo cerrar la sesión. Comprueba tu conexión.");
    return;
  }
  try {
    sessionStorage.removeItem(claveCarrito);
    sessionStorage.removeItem("resceu.hogar");
    localStorage.removeItem("alto");
  } catch { /* En modo privado puede que solo existan datos en memoria. */ }
  compra.reset();
  hogar.reset();
  location.reload();
};
let restaurado = false;
function restaurarCarrito() {
  if (restaurado) return;
  restaurado = true;
  try {
    const filas = JSON.parse(sessionStorage.getItem(claveCarrito) || "[]");
    for (const [id, cantidad] of filas) {
      const kit = catalogo.find(k => k.id === id);
      if (kit && !kit.bloqueado && kit.stock > 0 && Number.isInteger(cantidad) && cantidad > 0) {
        carrito.set(id, Math.min(cantidad, kit.stock));
      }
    }
  } catch { /* Una sesión sin datos válidos empieza con el carrito vacío. */ }
  guardarCarrito();
}
function verCatalogo() {
  kits.replaceChildren();
  for (const k of catalogo.filter(k => !filtro.value || k.categoria === filtro.value)) {
    const card = document.createElement("article");
    card.id = "cat-" + k.id;
    card.tabIndex = -1;
    const boton = elemento("button", k.bloqueado ? "Reservado por Alerta Roja" : !k.stock ? "Agotado" : "Añadir al carrito");
    boton.type = "button";
    boton.disabled = k.bloqueado || !k.stock;
    boton.setAttribute("aria-label", boton.textContent + ": " + k.nombre);
    boton.onclick = () => anadirKit(k);
    const detalle = elemento("a", "Ver contenido y cantidades →");
    detalle.className = "enlace-ficha";
    detalle.href = urlKit(k.id);
    detalle.setAttribute("aria-label", "Ver contenido y cantidades de " + k.nombre);
    const foto = document.createElement("img");
    Object.assign(foto, {src: "/static/" + k.id + ".jpg", alt: k.nombre, loading: "lazy"});
    const categoria = elemento("small", situaciones[k.id]);
    card.append(foto, categoria, elemento("h3", k.nombre), elemento("p", resumenKit(k.id)), detalle,
      elemento("p", conIva(k.precio) + " IVA incluido · " + k.stock + " disponibles"), boton);
    kits.append(card);
  }
}
function verCarrito() {
  const lineas = document.querySelector("#lineas");
  lineas.replaceChildren();
  let base = 0;
  if (!carrito.size) {
    const explorar = elemento("a", "Explorar los kits");
    explorar.href = "#catalogo";
    lineas.append(elemento("p", "El carrito está vacío."), explorar);
  }
  for (const [id, cantidad] of carrito) {
    const k = catalogo.find(k => k.id === id);
    const fila = document.createElement("div");
    fila.className = "acciones";
    const etiqueta = elemento("label", k.nombre);
    const input = document.createElement("input");
    Object.assign(input,{type:"number",min:"1",max:String(k.stock),value:String(cantidad)});
    input.id = "cantidad-" + id;
    input.setAttribute("aria-label", "Unidades de " + k.nombre);
    input.onchange = () => {
      if (modificar(id,input.valueAsNumber)) document.getElementById(input.id)?.focus();
      else input.value = String(cantidad);
    };
    etiqueta.append(input);
    const quitar = elemento("button","Quitar");
    quitar.setAttribute("aria-label","Quitar " + k.nombre);
    quitar.onclick = () => {
      modificar(id,0);
      (lineas.querySelector("input") || lineas.querySelector("a"))?.focus();
    };
    const miniatura = document.createElement("img");
    Object.assign(miniatura, {src: "/static/" + id + ".jpg", alt: ""});
    const verContenido = elemento("a", "Ver contenido");
    verContenido.href = urlKit(k.id);
    verContenido.setAttribute("aria-label", "Ver contenido de " + k.nombre);
    fila.append(miniatura, etiqueta, elemento("strong", conIva(k.precio * cantidad) + " IVA incl."), quitar, verContenido);
    lineas.append(fila);
    base += k.precio * cantidad;
  }
  const descuento = bonoValido ? Math.round(base * 15 / 100) : 0;
  const iva = Math.round((base - descuento) * 21 / 100);
  const importes = [["Subtotal sin IVA",base],["Descuento", -descuento],["IVA (21 %)",iva],["Total",base - descuento + iva]];
  document.querySelector("#importe").replaceChildren(...importes.map(([titulo, valor]) => {
    const fila = elemento("p", "");
    fila.append(elemento("span", titulo), elemento("strong", euros(valor)));
    return fila;
  }));
  const unidades = [...carrito.values()].reduce((suma, cantidad) => suma + cantidad, 0);
  contador.textContent = String(unidades);
  contador.hidden = unidades === 0;
  accesoCarrito.setAttribute("aria-label", unidades
    ? "Carrito " + unidades + (unidades === 1 ? " unidad" : " unidades")
    : "Carrito vacío");
  actualizar();
  compra.hidden = !carrito.size || !sesion().usuario;
  document.querySelector("#continuar").hidden = !carrito.size || !!sesion().usuario;
  mostrarOferta(descuento);
  vistaCuenta(carrito.size > 0);
  compra.querySelector("[type=submit]").disabled = !carrito.size || enviando;
}
function mostrarOferta(descuento) {
  const oferta = document.querySelector("#familia-carrito");
  const boton = document.querySelector("#usar-bono");
  oferta.hidden = !carrito.size && !sesion().bono && document.querySelector("#familia-plan").hidden;
  oferta.classList.toggle("activa", bonoValido);
  document.querySelector("#titular-bono").textContent = bonoValido
    ? "Descuento aplicado · 15 %"
    : sesion().bono ? "Tienes un bono de familia numerosa · 15 %" : "¿Familia numerosa? Ahorra un 15 %";
  document.querySelector("#mensaje-bono").textContent = bonoValido
    ? "Ahorras " + euros(descuento) + " antes del IVA. El bono se usará al confirmar."
    : sesion().bono ? "Usa el código del gestor y la dirección autorizada. El bono dura 24 horas desde su emisión."
    : "Pide el bono al gestor con tu usuario y dirección ficticia. Tras revisar el título de prueba, te dará un código para introducir al pagar.";
  boton.hidden = !carrito.size || !sesion().usuario || bonoValido;
}
document.querySelector("#usar-bono").onclick = () => {
  document.querySelector(".bonificacion").open = true;
  const campo = compra.elements.direccion.validity.valid ? compra.elements.bono : compra.elements.direccion;
  campo.focus();
  campo.scrollIntoView({block:"center"});
};
window.addEventListener("cuenta", ({detail}) => {
  if (detail.anterior !== sesion().usuario) {
    compra.reset();
    mostrarMetodo();
    document.querySelector(".bonificacion").open = false;
    invalidarBono();
    estado.textContent = "";
    if (detail.cerrar || (detail.anterior && sesion().usuario)) {
      carrito.clear();
      guardarCarrito();
      hogar.reset();
      try { sessionStorage.removeItem("resceu.hogar"); } catch { /* sin almacenamiento */ }
    }
  }
  verCarrito();
  if (vistaActiva === "cuenta") mostrarVista();
});
async function cargar() {
  const respuesta = await fetch("/api/kits", {cache:"no-store"});
  if (!respuesta.ok) throw new Error("No se pudo cargar el catálogo.");
  catalogo = await respuesta.json();
  restaurarCarrito();
  if (filtro.options.length === 1) {
    for (const k of catalogo) filtro.add(new Option(situaciones[k.id],k.categoria));
  }
  const familiar = catalogo.find(k => k.id === "familiar");
  document.querySelector("#sugerencia").textContent = "Ver kit familiar · " + conIva(familiar.precio) + " IVA incluido";
  mostrarVista();
  mostrarDestacado();
  verCatalogo();
  verCarrito();
}
filtro.onchange = verCatalogo;
compra.oninput = () => { solicitud = null; verCarrito(); };
compra.onsubmit = async e => {
  e.preventDefault();
  if (enviando || !carrito.size || !sesion().usuario) return;
  if (compra.elements.bono.value.trim() && !bonoValido) {
    document.querySelector(".bonificacion").open = true;
    avisoBono.textContent = "Comprueba el bono o retíralo para continuar sin descuento.";
    aplicarBono.focus();
    return;
  }
  enviando = true;
  verCarrito();
  const datos = {
    usuario: sesion().usuario,
    solicitud: solicitud ||= crypto.randomUUID(),
    lineas: Object.fromEntries(carrito),
    familia: bonoValido,
    bono: compra.elements.bono.value.trim(),
    pago: compra.elements.pago.value,
    codigo_postal: compra.elements.codigo_postal.value,
    direccion: compra.elements.direccion.value.trim()
  };
  document.querySelector("main").inert = true;
  try {
    const r = await fetch("/api/pedidos",{method:"POST",headers:{"Content-Type":"application/json"},body:JSON.stringify(datos)});
    const recibo = await r.json();
    if (r.status === 401) throw new Error(caducar());
    if (!r.ok) {
      if (bonoValido && r.status === 400 && recibo.error.toLowerCase().includes("bono")) {
        invalidarBono();
        document.querySelector(".bonificacion").open = true;
        avisoBono.textContent = recibo.error;
      }
      throw new Error(recibo.error);
    }
    ocultarAviso();
    carrito.clear();
    guardarCarrito();
    location.replace("/pedido/" + encodeURIComponent(recibo.pedido) + "#descargar");
  } catch (error) {
    estado.textContent = error.message || "No se pudo confirmar el pedido.";
    enviando = false;
    document.querySelector("main").inert = false;
    verCarrito();
    try { await cargar(); } catch { estado.textContent += " Catálogo pendiente de actualizar."; }
  }
};
mostrarVista();
verCarrito();
iniciarCuenta(() => carrito.size > 0);
cargar().catch(error => {
  const aviso = document.querySelector("#error-catalogo");
  aviso.hidden = false;
  aviso.textContent = error.message;
});

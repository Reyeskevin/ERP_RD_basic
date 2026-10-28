const API = "http://localhost:8000";

let pedidoSeleccionado = null;
let clienteSeleccionado = null;
let clienteEditandoId = null;
let productoEditandoId = null;
let productosCache = [];
let clientesCache = [];

const LIMITE_MOVIMIENTOS = 300;

async function cargarGraficoProductos() {

    const response =
        await fetch(
            `${API}/analytics/top-productos`
        );

    const data =
        await response.json();

    const nombres =
        data.map(
            p => p.producto
        );

    const cantidades =
        data.map(
            p => p.vendido
        );

    new Chart(
        document.getElementById(
            "graficoProductos"
        ),
        {
            type: "bar",

            data: {

                labels: nombres,

                datasets: [
                    {
                        label: "Unidades vendidas",
                        data: cantidades
                    }
                ]
            }
        }
    );
}

async function cargarKPIs(){

    const ventas = await fetch(
        `${API}/analytics/ventas-mes`
    ).then(r => r.json());

    const inventario = await fetch(
        `${API}/analytics/resumen-inventario`
    ).then(r => r.json());

    document.getElementById(
        "ventas-mes"
    ).innerText =
        `$${ventas.ventas_mes.toLocaleString()}`;

    document.getElementById(
        "productosRegistrados"
    ).innerText =
        inventario.productos;

    document.getElementById(
        "inventarioTotal"
    ).innerText =
        inventario.unidades_totales;

    document.getElementById(
        "productosCriticos"
    ).innerText =
        inventario.productos_criticos;

    const cartera = await fetch(
    `${API}/analytics/cartera`
    ).then(r => r.json());

    document.getElementById(
    "carteraPendiente"
    ).innerText =
    `$${cartera.pendiente_cobro.toLocaleString()}`;
}

async function cargarGraficoClientes(){

    const datos = await fetch(
        `${API}/analytics/top-clientes`
    ).then(r => r.json());

    const nombres =
        datos.map(c => c.cliente);

    const compras =
        datos.map(c => c.total);

    new Chart(
        document.getElementById(
            "graficoClientes"
        ),
        {
            type:"bar",
            data:{
                labels:nombres,
                datasets:[{
                    label:"Compras",
                    data:compras
                }]
            }
        }
    );
}

async function cargarAlertas(){

    const datos = await fetch(
        `${API}/analytics/inventario-critico`
    ).then(r => r.json());

    const contenedor =
        document.getElementById(
            "alertasInventario"
        );

    if(datos.length === 0){

        contenedor.innerHTML =
            "<p>🟢 Sin alertas</p>";

        return;
    }

    contenedor.innerHTML =
        datos.map(p => `
            <p>
            🔴 ${p.producto}
            (${p.stock})
            </p>
        `).join("");
}
let pedidosPorId = {};

// Pedidos aun sin remision: se remisionan, modifican o eliminan.
async function cargarPedidosRecientes(){

    const pedidos = await fetch(
        `${API}/pedidos/pendientes`
    ).then(r => r.json());

    const contenedor =
        document.getElementById(
            "pedidosRecientes"
        );

    pedidosPorId = {};
    pedidos.forEach(p => { pedidosPorId[p.pedido] = p; });

    if(pedidos.length === 0){
        contenedor.innerHTML = "<em>No hay pedidos pendientes por remisionar.</em>";
        return;
    }

    contenedor.innerHTML = pedidos.map(p => `
        <div>
            <strong>Pedido #${p.pedido}</strong> · ${p.fecha}

            <br>

            Cliente: ${p.cliente}

            <br>

            Total:
            $${p.total.toLocaleString()}

            <br><br>

            <button onclick="abrirModalRemision(${p.pedido})">
                Remisionar
            </button>
            <button onclick="abrirModalEditarPedido(${p.pedido})">
                Modificar
            </button>
            <button onclick="eliminarPedido(${p.pedido})" class="boton-peligro">
                Eliminar
            </button>
            <hr>
        </div>
    `).join("");
}

async function eliminarPedido(idPedido){

    if(!confirm(`¿Eliminar el pedido #${idPedido}? Se borrará por completo y se repondrá el stock.`)){
        return;
    }

    try{

        const data = await fetch(
            `${API}/pedidos/${idPedido}`,
            {method: "DELETE"}
        ).then(r => r.json());

        if(data.error){
            alert(data.error);
            return;
        }

        cargarPedidosRecientes();
        cargarProductos();
        cargarMovimientos();
        cargarClientes();
        cargarKPIs();

    }catch(error){

        console.error(error);
        alert("Error eliminando el pedido");
    }
}

async function anularRemision(numero, idPedido){

    if(!confirm(`¿Anular la remisión ${numero} (pedido #${idPedido})? Se repondrá el stock y dejará de contar en cartera y ventas. Esta acción no se puede deshacer.`)){
        return;
    }

    try{

        const respuesta = await fetch(
            `${API}/pedidos/${idPedido}/anular`,
            {
                method: "PUT"
            }
        );

        const data = await respuesta.json();

        if(data.error){
            alert(data.error);
            return;
        }

        cargarRemisiones();
        cargarProductos();
        cargarMovimientos();
        cargarClientes();
        cargarKPIs();

    }catch(error){

        console.error(error);
        alert("Error anulando la remisión");
    }
}

function colorEstado(estado){

    if(estado === "CREADO"){
        return "orange";
    }

    if(estado === "FACTURADO"){
        return "blue";
    }

    if(estado === "ENTREGADO"){
        return "green";
    }

    if(estado === "ANULADO"){
        return "red";
    }

    return "gray";
}

let pedidoRemision = null;

function abrirModalRemision(idPedido){

    const pedido = pedidosPorId[idPedido];

    pedidoRemision = pedido.pedido;

    document.getElementById("tituloRemision").innerText =
        pedido.numero_remision
            ? `Remisión ${pedido.numero_remision}`
            : "Generar Remisión";

    document.getElementById("pedidoRemision").innerText =
        `Pedido #${pedido.pedido} — ${pedido.cliente}`;

    document.getElementById("descuentoRemision").value =
        pedido.descuento || 0;

    document.getElementById("tipoDescuentoRemision").value = "valor";

    document.getElementById("observacionesRemision").value =
        pedido.observaciones || "";

    document.getElementById("modalRemision").style.display = "block";
}

function cerrarModalRemision(){

    document.getElementById("modalRemision").style.display = "none";
}

async function guardarRemision(){

    const descuento =
        Number(document.getElementById("descuentoRemision").value) || 0;

    const tipo_descuento =
        document.getElementById("tipoDescuentoRemision").value;

    const observaciones =
        document.getElementById("observacionesRemision").value;

    try{

        const respuesta = await fetch(
            `${API}/remision/${pedidoRemision}`,
            {
                method: "POST",
                headers: {"Content-Type": "application/json"},
                body: JSON.stringify({descuento, tipo_descuento, observaciones})
            }
        );

        const data = await respuesta.json();

        if(data.error){
            alert(data.error);
            return;
        }

        cerrarModalRemision();

        window.open(
            `${API}/remisiones_pdf/${data.nombre_archivo}`,
            "_blank"
        );

        cargarRemisiones();
        cargarPedidosRecientes();
        cargarClientes();
        cargarKPIs();

    }catch(error){

        console.error(error);

        alert(
            "Error generando la remisión"
        );
    }
}

async function cargarRemisiones(){

    const remisiones = await fetch(
        `${API}/remisiones`
    ).then(r => r.json());

    const contenedor =
        document.getElementById(
            "listaRemisiones"
        );

    contenedor.innerHTML = remisiones.map(r => {

        const activa = r.estado !== "ANULADO" && r.estado !== "PAGADO";
        const cliente = r.cliente.replace(/'/g, "\\'");

        return `
            <div>

                <strong>Remisión ${r.numero}</strong>
                — Pedido #${r.pedido_id}
                · <span style="font-weight:bold; color:${colorEstado(r.estado)};">${r.estado === "ANULADO" ? "ANULADA" : r.estado}</span>

                <br>

                ${r.cliente} · ${r.fecha}
                · $${r.total.toLocaleString()}

                ${activa ? `
                <br>
                Saldo: <span style="color:red;">$${r.saldo.toLocaleString()}</span>
                ${r.abonado ? `(abonado $${r.abonado.toLocaleString()})` : ""}
                ` : ""}

                <br>

                <button
                    onclick="window.open(
                        '${API}/remisiones_pdf/${r.nombre_archivo}',
                        '_blank'
                    )"
                >
                    Ver PDF
                </button>

                ${activa ? `
                <button onclick="abonarPedido(${r.pedido_id}, ${r.cliente_id}, '${cliente}')">
                    Abonar
                </button>
                <button onclick="pagarPedido(${r.pedido_id}, ${r.numero}, ${r.saldo})">
                    Pago completo
                </button>
                ` : ""}

                ${r.estado !== "ANULADO" ? `
                <button onclick="anularRemision(${r.numero}, ${r.pedido_id})" class="boton-peligro">
                    Anular
                </button>
                ` : ""}

                <hr>

            </div>
        `;
    }).join("");
}

async function exportarExcel(){

    try{

        await fetch(
            `${API}/reportes/excel`
        );

        window.open(
            `${API}/reportes_excel/reporte_comercial.xlsx`,
            "_blank"
        );

    }catch(error){

        alert(
            "Error generando Excel"
        );

        console.error(error);
    }
}

async function pagarPedido(idPedido, numero, saldo){

    if(!confirm(`¿Marcar la remisión ${numero} como pagada por completo? Saldo pendiente: $${saldo.toLocaleString()}.`)){
        return;
    }

    try{

        await fetch(
            `${API}/pedidos/${idPedido}/pagar`,
            {
                method:"PUT"
            }
        );

        cargarRemisiones();
        cargarClientes();
        cargarKPIs();

    }catch(error){

        console.error(error);
    }
}

function zonaLabel(zona){
    if(zona === 'fuera') return 'Fuera de Bogotá';
    if(zona === 'especial') return 'Cliente Especial';
    return 'Dentro de Bogotá';
}

async function cargarClientes(){

    const clientes =
        await fetch(
            `${API}/clientes`
        ).then(r => r.json());

    clientesCache = clientes;

    const contenedor =
        document.getElementById(
            "listaClientes"
        );

    contenedor.innerHTML = clientes.map(c => {

        return `
            <tr>
                <td>${c.nombre}</td>
                <td>${c.telefono}</td>
                <td>${c.direccion}</td>
                <td>${c.ciudad || ""}</td>
                <td>${zonaLabel(c.zona)}</td>
                <td>${c.pedidos}</td>
                <td>$${c.compras.toLocaleString()}</td>
                <td style="color:${c.saldo > 0 ? 'red' : 'green'};">
                    $${c.saldo.toLocaleString()}
                </td>
                <td>
                    <button onclick="abrirModalEditarCliente(${c.id})">Editar</button>
                    <button onclick="verEstadoCuenta(${c.id})">Estado Cuenta</button>
                    <button onclick="verHistorialCliente('${c.nombre.replace(/'/g, "\\'")}')">Historial</button>
                    <button onclick="eliminarCliente(${c.id})">Eliminar</button>
                </td>
            </tr>
        `;
    }).join("");

    const opcionesCliente = clientes.map(
        c => `<option value="${c.id}">${c.nombre}</option>`
    ).join("");

    const selectPedido = document.getElementById("clientePedido");

    if(selectPedido) selectPedido.innerHTML = opcionesCliente;
}

function abrirModalEditarCliente(id){

    const cliente = clientesCache.find(
        c => c.id === id
    );

    if(!cliente) return;

    clienteEditandoId = id;

    document.getElementById("nombreEditCliente").value = cliente.nombre;
    document.getElementById("telefonoEditCliente").value = cliente.telefono;
    document.getElementById("direccionEditCliente").value = cliente.direccion;
    document.getElementById("ciudadEditCliente").value = cliente.ciudad || "";
    document.getElementById("zonaEditCliente").value = cliente.zona || "ciudad";

    document.getElementById("modalEditarCliente").style.display = "block";
}

function cerrarModalEditarCliente(){

    document.getElementById("modalEditarCliente").style.display = "none";
}

async function guardarEdicionCliente(){

    const nombre = document.getElementById("nombreEditCliente").value;
    const telefono = document.getElementById("telefonoEditCliente").value;
    const direccion = document.getElementById("direccionEditCliente").value;
    const ciudad = document.getElementById("ciudadEditCliente").value;
    const zona = document.getElementById("zonaEditCliente").value;

    await fetch(
        `${API}/clientes/${clienteEditandoId}`,
        {
            method: "PUT",
            headers: {"Content-Type": "application/json"},
            body: JSON.stringify({nombre, telefono, direccion, ciudad, zona})
        }
    );

    cerrarModalEditarCliente();
    cargarClientes();
}

async function verHistorialCliente(nombre){

    const datos = await fetch(
        `${API}/clientes/historial/${encodeURIComponent(nombre)}`
    ).then(r => r.json());

    if(datos.error){
        alert(datos.error);
        return;
    }

    const filas = datos.historial.map(h => `
        <tr>
            <td>#${h.pedido}</td>
            <td>${h.estado}</td>
            <td>$${h.total.toLocaleString()}</td>
            <td>${h.fecha}</td>
        </tr>
    `).join("");

    document.getElementById("contenidoHistorialCliente").innerHTML = `
        <strong>${datos.cliente}</strong>
        <p>
            Total facturado: $${datos.facturado.toLocaleString()}
            — ${datos.pedidos} pedido(s)
        </p>
        <table>
            <thead>
                <tr><th>Pedido</th><th>Estado</th><th>Total</th><th>Fecha</th></tr>
            </thead>
            <tbody>${filas || "<tr><td colspan='4'>Sin pedidos</td></tr>"}</tbody>
        </table>
    `;

    document.getElementById("modalHistorialCliente").style.display = "block";
}

function cerrarHistorialCliente(){

    document.getElementById("modalHistorialCliente").style.display = "none";
}

async function cargarProductos(){

    const productos = await fetch(
        `${API}/productos`
    ).then(r => r.json());

    productosCache = productos;

    const tabla = document.getElementById("tablaProductos");

    tabla.innerHTML = productos.map(p => {

        const critico = p.stock <= p.stock_minimo;

        return `
            <tr>
                <td>${p.codigo}</td>
                <td>${p.nombre}</td>
                <td style="color:${critico ? 'red' : 'inherit'};">
                    ${p.stock}
                </td>
                <td>${p.stock_minimo}</td>
                <td>$${p.precio_ciudad.toLocaleString()}</td>
                <td>$${p.precio_fuera.toLocaleString()}</td>
                <td>$${p.precio_especial.toLocaleString()}</td>
                <td>
                    <button onclick="abrirModalEditarProducto(${p.id})">Editar</button>
                </td>
            </tr>
        `;
    }).join("");

    const datalistProductos = document.getElementById("listaProductos");

    if(datalistProductos){
        datalistProductos.innerHTML = productos.map(
            p => `<option value="${etiquetaProducto(p)}"></option>`
        ).join("");
    }

    if(document.getElementById("buscarProductoInventario")){
        consultarInventarioProducto();
    }
}

function etiquetaProducto(producto){

    return `${producto.codigo} — ${producto.nombre}`;
}

function buscarProductoPorEtiqueta(texto){

    const textoNormalizado = texto.trim();

    return productosCache.find(
        p => etiquetaProducto(p).trim() === textoNormalizado
    );
}

function consultarInventarioProducto(){

    const texto = document.getElementById("buscarProductoInventario").value;

    const resultado = document.getElementById("resultadoConsultaInventario");

    if(!texto.trim()){
        resultado.innerHTML = "";
        return;
    }

    const producto = buscarProductoPorEtiqueta(texto);

    if(!producto){
        resultado.innerHTML = "<p>Producto no encontrado</p>";
        return;
    }

    const critico = producto.stock <= producto.stock_minimo;

    resultado.innerHTML = `
        <p><strong>${producto.nombre}</strong> (${producto.codigo})</p>
        <p>
            Stock disponible:
            <span style="color:${critico ? 'red' : 'inherit'}; font-weight:bold;">
                ${producto.stock}
            </span>
        </p>
        <p>Stock mínimo: ${producto.stock_minimo}</p>
    `;
}

async function crearProducto(){

    const codigo = document.getElementById("codigoProducto").value;
    const nombre = document.getElementById("nombreProducto").value;
    const stock = Number(document.getElementById("stockProducto").value);
    const stock_minimo = Number(document.getElementById("stockMinimoProducto").value);
    const precio_ciudad = Number(document.getElementById("precioCiudadProducto").value) || 0;
    const precio_fuera = Number(document.getElementById("precioFueraProducto").value) || 0;
    const precio_especial = Number(document.getElementById("precioEspecialProducto").value) || 0;

    if(!codigo || !nombre){
        alert("Código y nombre son obligatorios");
        return;
    }

    await fetch(
        `${API}/productos`,
        {
            method: "POST",
            headers: {"Content-Type": "application/json"},
            body: JSON.stringify({codigo, nombre, stock, stock_minimo, precio_ciudad, precio_fuera, precio_especial})
        }
    );

    document.getElementById("codigoProducto").value = "";
    document.getElementById("nombreProducto").value = "";
    document.getElementById("stockProducto").value = "";
    document.getElementById("stockMinimoProducto").value = "";
    document.getElementById("precioCiudadProducto").value = "";
    document.getElementById("precioFueraProducto").value = "";
    document.getElementById("precioEspecialProducto").value = "";

    cargarProductos();
    cargarKPIs();
}

function abrirModalEditarProducto(id){

    const producto = productosCache.find(
        p => p.id === id
    );

    if(!producto) return;

    productoEditandoId = id;

    document.getElementById("codigoEditProducto").value = producto.codigo;
    document.getElementById("nombreEditProducto").value = producto.nombre;
    document.getElementById("stockMinimoEditProducto").value = producto.stock_minimo;
    document.getElementById("precioCiudadEditProducto").value = producto.precio_ciudad;
    document.getElementById("precioFueraEditProducto").value = producto.precio_fuera;
    document.getElementById("precioEspecialEditProducto").value = producto.precio_especial;

    document.getElementById("modalEditarProducto").style.display = "block";
}

function cerrarModalEditarProducto(){

    document.getElementById("modalEditarProducto").style.display = "none";
}

async function guardarEdicionProducto(){

    const codigo = document.getElementById("codigoEditProducto").value;
    const nombre = document.getElementById("nombreEditProducto").value;
    const stock_minimo = Number(document.getElementById("stockMinimoEditProducto").value) || 0;
    const precio_ciudad = Number(document.getElementById("precioCiudadEditProducto").value) || 0;
    const precio_fuera = Number(document.getElementById("precioFueraEditProducto").value) || 0;
    const precio_especial = Number(document.getElementById("precioEspecialEditProducto").value) || 0;

    if(!codigo || !nombre){
        alert("Código y nombre son obligatorios");
        return;
    }

    await fetch(
        `${API}/productos/${productoEditandoId}`,
        {
            method: "PUT",
            headers: {"Content-Type": "application/json"},
            body: JSON.stringify({codigo, nombre, stock_minimo, precio_ciudad, precio_fuera, precio_especial})
        }
    );

    cerrarModalEditarProducto();
    cargarProductos();
}

async function cargarMovimientos(){

    // Solo los más recientes: pintar miles de filas bloqueaba el navegador.
    const movimientos = await fetch(
        `${API}/movimientos?limite=${LIMITE_MOVIMIENTOS}`
    ).then(r => r.json());

    const productosPorId = new Map(
        productosCache.map(p => [p.id, p])
    );

    const tabla = document.getElementById("tablaMovimientos");

    tabla.innerHTML = movimientos.map(m => {

        const producto = productosPorId.get(m.producto_id);

        const nombreProducto = producto ? producto.nombre : "—";

        return `
            <tr>
                <td>${m.fecha}</td>
                <td>${nombreProducto}</td>
                <td style="color:${m.tipo === 'entrada' ? 'green' : 'red'};">
                    ${m.tipo}
                </td>
                <td>${m.cantidad}</td>
            </tr>
        `;
    }).join("");
}

async function registrarMovimiento(){

    const producto = buscarProductoPorEtiqueta(
        document.getElementById("productoMovimiento").value
    );

    const tipo = document.getElementById("tipoMovimiento").value;

    const cantidad = Number(
        document.getElementById("cantidadMovimiento").value
    );

    if(!producto || !cantidad){
        alert("Busca y selecciona un producto de la lista, e ingresa una cantidad válida");
        return;
    }

    const producto_id = producto.id;

    const respuesta = await fetch(
        `${API}/movimientos`,
        {
            method: "POST",
            headers: {"Content-Type": "application/json"},
            body: JSON.stringify({producto_id, tipo, cantidad})
        }
    );

    const data = await respuesta.json();

    if(data.error){
        alert(data.error);
        return;
    }

    document.getElementById("productoMovimiento").value = "";
    document.getElementById("cantidadMovimiento").value = "";

    cargarMovimientos();
    cargarProductos();
    cargarKPIs();
    cargarAlertas();
}

// null = pedido nuevo; con un id, el modal modifica ese pedido.
let pedidoEditandoId = null;

function abrirModalPedido(){

    pedidoEditandoId = null;

    document.getElementById("tituloModalPedido").innerText = "Nuevo Pedido";
    document.getElementById("botonGuardarPedido").innerText = "Crear Pedido";

    document.getElementById("lineasPedido").innerHTML = "";

    agregarLineaPedido();

    document.getElementById("modalPedido").style.display = "block";
}

async function abrirModalEditarPedido(idPedido){

    const pedido = await fetch(
        `${API}/pedidos/${idPedido}`
    ).then(r => r.json());

    if(pedido.error){
        alert(pedido.error);
        return;
    }

    pedidoEditandoId = idPedido;

    document.getElementById("tituloModalPedido").innerText =
        `Modificar Pedido #${idPedido}`;
    document.getElementById("botonGuardarPedido").innerText = "Guardar Cambios";

    document.getElementById("clientePedido").value = pedido.cliente_id;

    document.getElementById("lineasPedido").innerHTML = "";

    pedido.productos.forEach(linea => {
        agregarLineaPedido(
            `${linea.codigo} — ${linea.nombre}`,
            linea.cantidad
        );
    });

    agregarLineaPedido();

    document.getElementById("modalPedido").style.display = "block";
}

function cerrarModalPedido(){

    document.getElementById("modalPedido").style.display = "none";
}

function agregarLineaPedido(producto = "", cantidad = ""){

    const fila = document.createElement("div");

    fila.className = "linea-pedido";

    fila.innerHTML = `
        <input type="text" class="producto-linea" list="listaProductos" placeholder="Buscar producto por nombre o código" autocomplete="off">
        <input type="number" class="cantidad-linea" placeholder="Cantidad" min="1">
        <button type="button" onclick="this.parentElement.remove()">Quitar</button>
    `;

    // Se asigna por propiedad para no tener que escapar comillas del nombre
    fila.querySelector(".producto-linea").value = producto;
    fila.querySelector(".cantidad-linea").value = cantidad;

    document.getElementById("lineasPedido").appendChild(fila);
}

async function guardarPedido(){

    const cliente_id = Number(
        document.getElementById("clientePedido").value
    );

    if(!cliente_id){
        alert("Selecciona un cliente");
        return;
    }

    const filas = document.querySelectorAll(
        "#lineasPedido .linea-pedido"
    );

    const productos = [];
    const textoSinProducto = [];

    filas.forEach(fila => {

        const textoProducto = fila.querySelector(".producto-linea").value;

        const producto = buscarProductoPorEtiqueta(textoProducto);

        const cantidad = Number(
            fila.querySelector(".cantidad-linea").value
        );

        if(textoProducto.trim() && !producto){
            textoSinProducto.push(textoProducto);
            return;
        }

        if(producto && cantidad > 0){
            productos.push({producto_id: producto.id, cantidad});
        }
    });

    if(textoSinProducto.length > 0){
        alert(
            "Selecciona un producto válido de la lista para: " +
            textoSinProducto.join(", ")
        );
        return;
    }

    if(productos.length === 0){
        alert("Agrega al menos un producto con cantidad válida");
        return;
    }

    if(pedidoEditandoId){

        const data = await fetch(
            `${API}/pedidos/${pedidoEditandoId}`,
            {
                method: "PUT",
                headers: {"Content-Type": "application/json"},
                body: JSON.stringify({cliente_id, productos})
            }
        ).then(r => r.json());

        if(data.error){
            alert(data.error);
            return;
        }

        alert(`${data.mensaje} — total $${data.total.toLocaleString()}`);

        cerrarModalPedido();

        cargarPedidosRecientes();
        cargarClientes();
        cargarKPIs();
        cargarProductos();
        cargarMovimientos();
        return;
    }

    const respuesta = await fetch(
        `${API}/pedidos-multiples`,
        {
            method: "POST",
            headers: {"Content-Type": "application/json"},
            body: JSON.stringify({cliente_id, productos})
        }
    );

    const data = await respuesta.json();

    let mensaje =
        `Pedido #${data.pedido_id} creado — ` +
        `${data.productos} producto(s) agregado(s), ` +
        `total $${data.total.toLocaleString()}`;

    if(data.omitidos && data.omitidos.length > 0){

        mensaje += "\n\nNo se agregaron:\n" + data.omitidos.map(
            o => `- ${o.producto || "producto #" + o.producto_id}: ${o.motivo}`
        ).join("\n");
    }

    alert(mensaje);

    cerrarModalPedido();

    cargarPedidosRecientes();
    cargarKPIs();
    cargarProductos();
    cargarMovimientos();
}

async function crearCliente(){

    const nombre =
        document.getElementById(
            "nombreCliente"
        ).value;

    const telefono =
        document.getElementById(
            "telefonoCliente"
        ).value;

    const direccion =
        document.getElementById(
            "direccionCliente"
        ).value;

    const ciudad =
        document.getElementById(
            "ciudadCliente"
        ).value;

    const zona =
        document.getElementById(
            "zonaCliente"
        ).value;

    await fetch(
        `${API}/clientes`,
        {
            method:"POST",

            headers:{
                "Content-Type":
                "application/json"
            },

            body: JSON.stringify({
                nombre,
                telefono,
                direccion,
                ciudad,
                zona
            })
        }
    );

    cargarClientes();
}

async function eliminarCliente(id){

    await fetch(
        `${API}/clientes/${id}`,
        {
            method:"DELETE"
        }
    );

    cargarClientes();
}
async function cargarTimeline(){

    const eventos = await fetch(
        `${API}/analytics/timeline`
    ).then(r => r.json());

    const contenedor =
        document.getElementById(
            "timelineIA"
        );

    contenedor.innerHTML = eventos.map(e => {

        return `
            <div>

                <strong>
                    Pedido #${e.pedido || "-"}
                </strong>

                <br>

                Cliente:
                ${e.cliente || "-"}

                <br>

                ${e.pregunta}

                <hr>

            </div>
        `;
    }).join("");
}

async function abonarPedido(
    idPedido,
    idCliente, 
    nombreCliente
){

    pedidoSeleccionado = idPedido;

    clienteSeleccionado = idCliente;

    document.getElementById(
        "pedidoAbono"
    ).innerText =
        `Pedido #${idPedido}`;

    document.getElementById(
        "modalAbono"
    ).style.display =
        "block";
    document.getElementById(
        "clienteAbonoNombre"
    ).innerText =
        `Cliente: ${nombreCliente}`;
}

function cerrarModalAbono(){

    document.getElementById(
        "modalAbono"
    ).style.display =
        "none";
}
async function guardarAbono(){


    const valor =
        document.getElementById(
            "valorAbono"
        ).value;

    try{

        const respuesta =
            await fetch(
                `${API}/abonos/${pedidoSeleccionado}/${valor}`,
                {
                    method:"POST"
                }
            );

        const data =
            await respuesta.json();

        alert(
            data.mensaje
        );

        cerrarModalAbono();

        cargarRemisiones();
        cargarClientes();
        cargarKPIs();

    }catch(error){

        console.error(error);

        alert(
            "Error registrando abono"
        );
    }
}

function cerrarEstadoCuenta(){

    document.getElementById(
        "modalEstadoCuenta"
    ).style.display =
        "none";
}
async function verEstadoCuenta(
    clienteId
){

    const datos =
        await fetch(
            `${API}/clientes/estado/${clienteId}`
        ).then(
            r => r.json()
        );

    document.getElementById(
        "contenidoEstadoCuenta"
    ).innerHTML = `

        <strong>
        ${datos.cliente}
        </strong>

        <br><br>

        Tel:
        ${datos.telefono}

        <br>

        Dirección:
        ${datos.direccion}

        <hr>

        Pedidos:
        ${datos.pedidos}

        <br>

        Compras:
        $${datos.total_compras.toLocaleString()}

        <br>

        Abonos:
        $${datos.total_abonos.toLocaleString()}

        <br>

        <strong>

        Saldo:
        $${datos.saldo.toLocaleString()}

        </strong>

    `;

    document.getElementById(
        "modalEstadoCuenta"
    ).style.display =
        "block";
}

async function cargarTopDeudores(){

    const datos = await fetch(
        `${API}/analytics/top-deudores`
    ).then(r => r.json());

    const contenedor =
        document.getElementById(
            "topDeudores"
        );

    contenedor.innerHTML = datos.map(d => {

        return `
            <div>

                <strong>
                    ${d.cliente}
                </strong>

                <br>

                $${d.saldo.toLocaleString()}

                <hr>

            </div>
        `;
    }).join("");
}

async function cargarAlertasNegocio(){

    const datos = await fetch(
        `${API}/analytics/alertas-negocio`
    ).then(r => r.json());

    const contenedor =
        document.getElementById(
            "alertasNegocio"
        );

    contenedor.innerHTML = datos.map(a => {

        return `
            <p>⚠ ${a}</p>
        `;
    }).join("");
}

async function cargarInteligencia(){

    const datos = await fetch(
        `${API}/analytics/inteligencia`
    ).then(r=>r.json());

    document.getElementById(
        "inteligenciaIA"
    ).innerHTML=`

        <h3>${datos.estado}</h3>

        <p>${datos.resumen}</p>

    `;
}

async function preguntarAgente(){

    const pregunta =
        document.getElementById(
            "preguntaAgente"
        ).value;

    const respuesta = await fetch(
        `${API}/agente?pregunta=${encodeURIComponent(pregunta)}`
    );

    const data =
        await respuesta.json();

        document.getElementById(
            "respuestaAgente"
        ).innerHTML =
        `
        <div style="
        padding:10px;
        border:1px solid #ccc;
        border-radius:8px;
        margin-top:10px;
        ">
        ${JSON.stringify(
            data.respuesta,
            null,
            2
        )}
</div>
`;

    const salida =
        typeof data.respuesta === "object"
        ? JSON.stringify(data.respuesta,null,2)
        : data.respuesta;

    document.getElementById(
        "respuestaAgente"
    ).innerHTML = `
    <div class="respuestaIA">
    <pre>${salida}</pre>
    </div>
    `;
    cargarKPIs();
    cargarPedidosRecientes();
    cargarRemisiones();
}

cargarKPIs();
cargarGraficoProductos();
cargarGraficoClientes();
cargarAlertas();
cargarPedidosRecientes();
cargarRemisiones();
cargarTimeline();
cargarTopDeudores();
cargarAlertasNegocio();
cargarInteligencia();

Promise.all([
    cargarProductos(),
    cargarClientes()
]).then(() => {
    cargarMovimientos();
});

// No refrescar con la pestaña oculta ni encimar una ronda sobre otra
// que aún no termina (si el equipo va lento, las peticiones se acumulaban).
let refrescoEnCurso = false;

async function refrescarPanel(){

    if(document.hidden || refrescoEnCurso) return;

    refrescoEnCurso = true;

    try {
        await Promise.allSettled([
            cargarKPIs(),
            cargarAlertas(),
            cargarPedidosRecientes(),
            cargarRemisiones(),
            cargarTimeline(),
            cargarTopDeudores(),
            cargarAlertasNegocio()
        ]);
    } finally {
        refrescoEnCurso = false;
    }
}

setInterval(refrescarPanel, 10000);

document.addEventListener("visibilitychange", refrescarPanel);

// El resumen de IA es costoso (llama al modelo local) y el backend
// lo cachea por 5 minutos, asi que no tiene sentido pedirlo cada 10s.
setInterval(() => {

    cargarInteligencia();

}, 300000);


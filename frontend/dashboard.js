const API = "http://localhost:8000";

let pedidoSeleccionado = null;
let clienteSeleccionado = null;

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
async function cargarPedidosRecientes(){

    const pedidos = await fetch(
        `${API}/analytics/ultimos-pedidos`
    ).then(r => r.json());

    const contenedor =
        document.getElementById(
            "pedidosRecientes"
        );

    contenedor.innerHTML = "";

    pedidos.forEach(p => {

        contenedor.innerHTML += `
        <div>
            <strong>Pedido #${p.pedido}</strong>

            <br>

            Cliente: ${p.cliente}

            <br>

            Estado:
            <strong>${p.estado}</strong>
            Estado:
            <span
            style="
            font-weight:bold;
            color:${colorEstado(p.estado)};
            ">
            ${p.estado}
            </span>
                        <br>

            Total:
            $${p.total.toLocaleString()}

            <br><br>

            <button onclick="facturarPedido(${p.pedido})">
                Facturar
            </button>
            <button onclick="entregarPedido(${p.pedido})">
                Entregar
            </button>

            <button onclick="pagarPedido(${p.pedido})">
                Pagar
            </button>
           <button onclick="
            abonarPedido(
                ${p.pedido},
                ${p.cliente_id},
                '${p.cliente}'
            )
            ">
                Abonar
            </button>
            <hr>
        </div>
        `;
    });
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

    return "gray";
}

async function facturarPedido(idPedido){

    try{

        const respuesta = await fetch(
            `${API}/factura/${idPedido}`
        );

        const data = await respuesta.json();

        const nombreArchivo =
            data.archivo.split("/").pop();

        const urlPdf =
            `${API}/facturas_pdf/${nombreArchivo}`;

        window.open(
            urlPdf,
            "_blank"
        );

    }catch(error){

        console.error(error);

        alert(
            "Error generando factura"
        );
    }
}

async function cargarFacturas(){

    const facturas = await fetch(
        `${API}/facturas`
    ).then(r => r.json());

    const contenedor =
        document.getElementById(
            "listaFacturas"
        );

    contenedor.innerHTML = "";

    facturas.forEach(f => {

        contenedor.innerHTML += `
            <div>

                ${f.nombre}

                <br>

                <button
                    onclick="window.open(
                        '${API}/facturas_pdf/${f.nombre}',
                        '_blank'
                    )"
                >
                    Ver PDF
                </button>

                <hr>

            </div>
        `;
    });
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

async function entregarPedido(idPedido){

    try{

        await fetch(
            `${API}/pedidos/${idPedido}/entregar`,
            {
                method:"PUT"
            }
        );

        cargarPedidosRecientes();

    }catch(error){

        console.error(error);
    }
}

async function pagarPedido(idPedido){

    try{

        await fetch(
            `${API}/pedidos/${idPedido}/pagar`,
            {
                method:"PUT"
            }
        );

        cargarPedidosRecientes();
        cargarKPIs();

    }catch(error){

        console.error(error);
    }
}

async function cargarClientes(){

    const clientes =
        await fetch(
            `${API}/clientes`
        ).then(r => r.json());

    const contenedor =
        document.getElementById(
            "listaClientes"
        );

    contenedor.innerHTML = "";

    clientes.forEach(c => {

        contenedor.innerHTML += `
        <div>

            <strong>
                ${c.nombre}
            </strong>

            <br>

            📞 ${c.telefono}

            <br>

            📍 ${c.direccion}

            <br><br>

            Pedidos:
            <strong>${c.pedidos}</strong>

            <br>

            Compras:
            <strong>
                $${c.compras.toLocaleString()}
            </strong>

            <br>

            Saldo:
            <strong style="
                color:${c.saldo > 0 ? 'red' : 'green'};
            ">
                $${c.saldo.toLocaleString()}
            </strong>

            <br><br>

            <button
                onclick="eliminarCliente(${c.id})"
            >
                Eliminar
            </button>
            <button
                onclick="
                verEstadoCuenta(
                    ${c.id}
                )
                "
            >
                Estado Cuenta
            </button>
            <hr>

        </div>
        `;
    });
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
                direccion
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

    contenedor.innerHTML = "";

    eventos.forEach(e => {

        contenedor.innerHTML += `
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
    });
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
                `${API}/abonos/${pedidoSeleccionado}/${clienteSeleccionado}/${valor}`,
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

    contenedor.innerHTML = "";

    datos.forEach(d => {

        contenedor.innerHTML += `
            <div>

                <strong>
                    ${d.cliente}
                </strong>

                <br>

                $${d.saldo.toLocaleString()}

                <hr>

            </div>
        `;
    });
}

async function cargarAlertasNegocio(){

    const datos = await fetch(
        `${API}/analytics/alertas-negocio`
    ).then(r => r.json());

    const contenedor =
        document.getElementById(
            "alertasNegocio"
        );

    contenedor.innerHTML = "";

    datos.forEach(a => {

        contenedor.innerHTML += `
            <p>⚠ ${a}</p>
        `;
    });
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
    cargarFacturas();
}

cargarKPIs();
cargarGraficoProductos();
cargarGraficoClientes();
cargarAlertas();
cargarPedidosRecientes();
cargarFacturas();
cargarClientes();
cargarTimeline();
cargarTopDeudores();
cargarAlertasNegocio();
cargarInteligencia();

setInterval(() => {

    cargarKPIs();
    cargarAlertas();
    cargarPedidosRecientes();
    cargarFacturas();
    cargarTimeline();
    cargarTopDeudores();
    cargarAlertasNegocio();
    cargarInteligencia();
    



}, 10000);


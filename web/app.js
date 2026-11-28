// ---------- Utilidades ----------
    const fmtSoles = v => "S/ " + (v / 1e6).toLocaleString('es-PE', { maximumFractionDigits: 1 }) + " M";
    const fmtPct   = v => (v === "" || isNaN(v)) ? "—" : v.toFixed(2) + "%";

    // Acorta nombres largos para que entren en los gráficos horizontales
    const corto = t => t.length > 30 ? t.slice(0, 28) + "…" : t;

    // Semáforo de ejecución: verde desde 90 %, naranja desde 80 %, rojo por debajo
    const colorEjec = pct => pct >= 90 ? "#10b981" : pct >= 80 ? "#f59e0b" : "#ef4444";

    // Separa una línea del CSV por comas, respetando los textos entre comillas
    // (ej.: "PLANEAMIENTO, GESTION Y RESERVA DE CONTINGENCIA" es UN solo campo)
    function separarCampos(linea) {
      const campos = [];
      let actual = "";
      let entreComillas = false;
      for (const c of linea) {
        if (c === '"') entreComillas = !entreComillas;
        else if (c === "," && !entreComillas) { campos.push(actual); actual = ""; }
        else actual += c;
      }
      campos.push(actual);
      return campos;
    }

    async function cargarCSV(ruta) {
      const res = await fetch(ruta);
      if (!res.ok) throw new Error(`No se pudo leer ${ruta}`);
      const texto = await res.text();
      const lineas = texto.trim().split(/\r?\n/);
      const headers = separarCampos(lineas[0]);
      return lineas.slice(1).map(l => {
        const vals = separarCampos(l);
        const obj = {};
        headers.forEach((h, i) => {
          const v = vals[i].trim();
          obj[h] = (v === "" || isNaN(v)) ? v : parseFloat(v);
        });
        return obj;
      });
    }

    // ---------- Estado global ----------
    let datos = { anio: [], funcion: [], sector: [], nivel: [] };
    let anioActual = 2023;
    let charts = {};

    // ---------- Render KPIs ----------
    function renderKPIs() {
      const fila = datos.anio.find(d => d.anio === anioActual);
      if (!fila) return;
      document.getElementById("kpi-pim").textContent  = fmtSoles(fila.PIM);
      document.getElementById("kpi-dev").textContent  = fmtSoles(fila.DEVENGADO);
      document.getElementById("kpi-gir").textContent  = fmtSoles(fila.GIRADO);
      // %_ejecucion viene como 89.21
      document.getElementById("kpi-ejec").textContent = fmtPct(fila["%_ejecucion"]);

      // Notas bajo cada valor
      const crec = fila["crecimiento_%_devengado"];
      const notaCrec = document.getElementById("hint-dev");
      if (crec === "") {
        notaCrec.textContent = "Primer año de la serie";
        notaCrec.style.color = "#6b7280";
      } else {
        notaCrec.textContent = (crec >= 0 ? "+" : "") + crec.toFixed(1) + "% vs " + (anioActual - 1);
        notaCrec.style.color = crec >= 0 ? "#10b981" : "#ef4444";
      }
      document.getElementById("hint-pim").textContent  = "Sin ejecutar: " + fmtSoles(fila.diferencia_PIM_DEVENGADO);
      document.getElementById("hint-gir").textContent  = fmtPct(fila["%_girado_sobre_devengado"]) + " de lo devengado";
      document.getElementById("hint-ejec").textContent = "Devengado ÷ PIM";
    }

    // ---------- Gráfico anual (líneas) ----------
    function renderAnual() {
      const ctx = document.getElementById("chart-anual");
      if (charts.anual) charts.anual.destroy();
      charts.anual = new Chart(ctx, {
        type: "line",
        data: {
          labels: datos.anio.map(d => d.anio),
          datasets: [
            { label: "PIM",       data: datos.anio.map(d => d.PIM / 1e6),       borderColor: "#2563eb", backgroundColor: "rgba(37,99,235,.1)",  tension: .3, fill: true },
            { label: "Devengado", data: datos.anio.map(d => d.DEVENGADO / 1e6), borderColor: "#10b981", backgroundColor: "rgba(16,185,129,.1)", tension: .3, fill: true },
            { label: "Girado",    data: datos.anio.map(d => d.GIRADO / 1e6),    borderColor: "#f59e0b", backgroundColor: "rgba(245,158,11,.1)", tension: .3, fill: true },
          ],
        },
        options: {
          responsive: true,
          plugins: { legend: { position: "bottom" } },
          scales: { y: { title: { display: true, text: "Millones de S/" } } },
        },
      });
    }

    // ---------- Gráfico por función (barras horizontales) ----------
    function renderFuncion() {
      const filas = datos.funcion.filter(d => d.anio === anioActual)
        .sort((a, b) => b.DEVENGADO - a.DEVENGADO).slice(0, 10);
      const ctx = document.getElementById("chart-funcion");
      if (charts.funcion) charts.funcion.destroy();
      charts.funcion = new Chart(ctx, {
        type: "bar",
        data: {
          labels: filas.map(d => corto(d.FUNCION_NOMBRE)),
          datasets: [
            { label: "PIM",       data: filas.map(d => d.PIM / 1e6),       backgroundColor: "#93c5fd" },
            { label: "Devengado", data: filas.map(d => d.DEVENGADO / 1e6), backgroundColor: "#2563eb" },
          ],
        },
        options: {
          indexAxis: "y",
          responsive: true,
          plugins: { legend: { position: "bottom" } },
          scales: { x: { title: { display: true, text: "Millones de S/" } } },
        },
      });
    }

    // ---------- Gráfico por nivel (barras verticales agrupadas) ----------
    function renderNivel() {
      const niveles = [...new Set(datos.nivel.map(d => d.NIVEL_GOBIERNO_NOMBRE))];
      const filas = datos.nivel.filter(d => d.anio === anioActual);
      const fila = n => filas.find(f => f.NIVEL_GOBIERNO_NOMBRE === n);
      const ctx = document.getElementById("chart-nivel");
      if (charts.nivel) charts.nivel.destroy();
      charts.nivel = new Chart(ctx, {
        type: "bar",
        data: {
          // Etiqueta en dos líneas: el nombre y debajo su % de ejecución
          labels: niveles.map(n => [n, fmtPct(fila(n)?.["%_ejecucion"] ?? "")]),
          datasets: [
            { label: "PIM",       data: niveles.map(n => (fila(n)?.PIM || 0) / 1e6),       backgroundColor: "#93c5fd" },
            { label: "Devengado", data: niveles.map(n => (fila(n)?.DEVENGADO || 0) / 1e6), backgroundColor: "#2563eb" },
          ],
        },
        options: {
          responsive: true,
          plugins: { legend: { position: "bottom" } },
          scales: { y: { title: { display: true, text: "Millones de S/" } } },
        },
      });
    }

    // ---------- Gráfico de funciones con menor % de ejecución (NUEVO) ----------
    function renderMenorEjecucion() {
      const filas = datos.funcion
        .filter(d => d.anio === anioActual && d["%_ejecucion"] !== "")
        .sort((a, b) => a["%_ejecucion"] - b["%_ejecucion"]).slice(0, 10);
      const ctx = document.getElementById("chart-menor");
      if (charts.menor) charts.menor.destroy();
      charts.menor = new Chart(ctx, {
        type: "bar",
        data: {
          labels: filas.map(d => corto(d.FUNCION_NOMBRE)),
          datasets: [{
            label: "% de ejecución",
            data: filas.map(d => d["%_ejecucion"]),
            backgroundColor: filas.map(d => colorEjec(d["%_ejecucion"])),
          }],
        },
        options: {
          indexAxis: "y",
          responsive: true,
          plugins: { legend: { display: false } },
          scales: { x: { min: 0, max: 100, title: { display: true, text: "% de ejecución" } } },
        },
      });
    }

    // ---------- Gráfico por sector (barras agrupadas) ----------
    function renderSector() {
      const filas = datos.sector.filter(d => d.anio === anioActual)
        .sort((a, b) => b.DEVENGADO - a.DEVENGADO).slice(0, 10);
      const ctx = document.getElementById("chart-sector");
      if (charts.sector) charts.sector.destroy();
      charts.sector = new Chart(ctx, {
        type: "bar",
        data: {
          labels: filas.map(d => nombreSector(d)),
          datasets: [
            { label: "PIM",       data: filas.map(d => d.PIM / 1e6),       backgroundColor: "#93c5fd" },
            { label: "Devengado", data: filas.map(d => d.DEVENGADO / 1e6), backgroundColor: "#2563eb" },
          ],
        },
        options: {
          responsive: true,
          plugins: { legend: { position: "bottom" } },
          scales: { y: { title: { display: true, text: "Millones de S/" } } },
        },
      });
    }

    // Los gobiernos locales vienen sin sector en los datos
    const nombreSector = d => d.SECTOR_NOMBRE || "GOBIERNOS LOCALES";

    // ---------- Tablas de detalle (NUEVO) ----------
    function renderTabla(idDestino, filasOrigen, nombreDe) {
      const filas = filasOrigen.filter(d => d.anio === anioActual)
        .sort((a, b) => b.DEVENGADO - a.DEVENGADO);
      const cuerpo = filas.map(d => {
        const pct = d["%_ejecucion"];
        const ancho = pct === "" ? 0 : Math.min(pct, 100);
        return `<tr>
          <td>${nombreDe(d)}</td>
          <td>${fmtSoles(d.PIM)}</td>
          <td>${fmtSoles(d.DEVENGADO)}</td>
          <td><span class="barra"><span style="width:${ancho}%;background:${colorEjec(pct)}"></span></span>${fmtPct(pct)}</td>
        </tr>`;
      }).join("");
      document.getElementById(idDestino).innerHTML = `
        <table>
          <thead><tr><th>Nombre</th><th>PIM</th><th>Devengado</th><th>% Ejecución</th></tr></thead>
          <tbody>${cuerpo}</tbody>
        </table>`;
    }

    // ---------- Render global ----------
    function renderTodo() {
      renderKPIs();
      renderFuncion();
      renderNivel();
      renderMenorEjecucion();
      renderSector();
      renderTabla("tabla-funcion", datos.funcion, d => d.FUNCION_NOMBRE);
      renderTabla("tabla-sector", datos.sector, nombreSector);
    }

    // ---------- Slicer de año ----------
    document.querySelectorAll(".slicer button").forEach(btn => {
      btn.addEventListener("click", () => {
        document.querySelectorAll(".slicer button").forEach(b => b.classList.remove("active"));
        btn.classList.add("active");
        anioActual = parseInt(btn.dataset.anio);
        renderTodo();
      });
    });

    // ---------- Init ----------
    (async () => {
      try {
        [datos.anio, datos.funcion, datos.sector, datos.nivel] = await Promise.all([
          cargarCSV("../data/processed/gasto_por_anio.csv"),
          cargarCSV("../data/processed/gasto_por_funcion.csv"),
          cargarCSV("../data/processed/gasto_por_sector.csv"),
          cargarCSV("../data/processed/gasto_por_nivel.csv"),
        ]);
        renderAnual();
        renderTodo();
      } catch (err) {
        const box = document.getElementById("error");
        box.style.display = "block";
        box.textContent =  err.message;
        console.error(err);
      }
    })();

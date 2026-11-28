// ---------- Utilidades ----------
    const fmtSoles = v => "S/ " + (v / 1e6).toLocaleString('es-PE', { maximumFractionDigits: 1 }) + " M";
    const fmtPct   = v => v.toFixed(2) + "%";

    async function cargarCSV(ruta) {
      const res = await fetch(ruta);
      if (!res.ok) throw new Error(`No se pudo leer ${ruta}`);
      const texto = await res.text();
      const lineas = texto.trim().split("\n");
      const headers = lineas[0].split(",");
      return lineas.slice(1).map(l => {
        const vals = l.split(",");
        const obj = {};
        headers.forEach((h, i) => {
          const v = vals[i];
          obj[h] = isNaN(v) || v === "" ? v : parseFloat(v);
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
          labels: filas.map(d => d.FUNCION_NOMBRE),
          datasets: [{
            label: "Devengado (M S/)",
            data: filas.map(d => d.DEVENGADO / 1e6),
            backgroundColor: "#2563eb",
          }],
        },
        options: {
          indexAxis: "y",
          responsive: true,
          plugins: { legend: { display: false } },
          scales: { x: { title: { display: true, text: "Millones de S/" } } },
        },
      });
    }

    // ---------- Gráfico por nivel (barras verticales agrupadas) ----------
    function renderNivel() {
      const niveles = [...new Set(datos.nivel.map(d => d.NIVEL_GOBIERNO_NOMBRE))];
      const filas = datos.nivel.filter(d => d.anio === anioActual);
      const ctx = document.getElementById("chart-nivel");
      if (charts.nivel) charts.nivel.destroy();
      charts.nivel = new Chart(ctx, {
        type: "bar",
        data: {
          labels: niveles,
          datasets: [
            { label: "PIM",       data: niveles.map(n => (filas.find(f => f.NIVEL_GOBIERNO_NOMBRE === n)?.PIM || 0) / 1e6),       backgroundColor: "#93c5fd" },
            { label: "Devengado", data: niveles.map(n => (filas.find(f => f.NIVEL_GOBIERNO_NOMBRE === n)?.DEVENGADO || 0) / 1e6), backgroundColor: "#2563eb" },
          ],
        },
        options: {
          responsive: true,
          plugins: { legend: { position: "bottom" } },
          scales: { y: { title: { display: true, text: "Millones de S/" } } },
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
          labels: filas.map(d => d.SECTOR_NOMBRE || "SIN SECTOR"),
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

    // ---------- Render global ----------
    function renderTodo() {
      renderKPIs();
      renderFuncion();
      renderNivel();
      renderSector();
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
const dados = JSON.parse(document.getElementById("dados-previsao").textContent);

new Chart(document.getElementById("grafico"), {
  data: {
    labels: dados.map((d) => d.dia),
    datasets: [
      {
        type: "line",
        label: "Máxima (°C)",
        data: dados.map((d) => d.maxima),
        borderColor: "#e8590c",
        backgroundColor: "#e8590c",
        tension: 0.3,
        yAxisID: "temperatura",
        order: 1,
      },
      {
        type: "line",
        label: "Mínima (°C)",
        data: dados.map((d) => d.minima),
        borderColor: "#1c7ed6",
        backgroundColor: "#1c7ed6",
        tension: 0.3,
        yAxisID: "temperatura",
        order: 1,
      },
      {
        type: "bar",
        label: "Chuva (%)",
        data: dados.map((d) => d.chuva),
        backgroundColor: "rgba(77, 171, 247, 0.3)",
        yAxisID: "chuva",
        order: 2,
      },
    ],
  },
  options: {
    responsive: true,
    maintainAspectRatio: false,
    interaction: { mode: "index", intersect: false },
    scales: {
      temperatura: {
        position: "left",
        title: { display: true, text: "°C" },
      },
      chuva: {
        position: "right",
        min: 0,
        max: 100,
        grid: { drawOnChartArea: false },
        title: { display: true, text: "% chuva" },
      },
    },
  },
});
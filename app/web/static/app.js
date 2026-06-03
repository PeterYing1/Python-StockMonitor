const state = {
  stocks: [],
  selectedTicker: null,
  selectedDuration: "quarter",
  chart: null,
};

const rows = document.querySelector("#stock-rows");
const statusEl = document.querySelector("#status");
const emptyState = document.querySelector("#empty-state");
const chartTitle = document.querySelector("#chart-title");
const chartSubtitle = document.querySelector("#chart-subtitle");
const refreshButton = document.querySelector("#refresh-button");
const durationButtons = document.querySelectorAll("[data-duration]");
const chartCanvas = document.querySelector("#history-chart");

function setStatus(message) {
  statusEl.textContent = message;
}

function setEmptyState(message) {
  emptyState.textContent = message;
}

function money(value) {
  return new Intl.NumberFormat("en-US", {
    style: "currency",
    currency: "USD",
    maximumFractionDigits: 2,
  }).format(value);
}

function percent(value) {
  return `${value >= 0 ? "+" : ""}${value.toFixed(2)}%`;
}

async function fetchJson(url) {
  const response = await fetch(url);
  if (!response.ok) {
    const payload = await response.json().catch(() => ({}));
    throw new Error(payload.detail || "Request failed");
  }
  return response.json();
}

function renderRows() {
  rows.innerHTML = "";
  emptyState.classList.toggle("hidden", state.stocks.length > 0);

  for (const stock of state.stocks) {
    const tr = document.createElement("tr");
    tr.className = stock.ticker === state.selectedTicker ? "active" : "";
    tr.tabIndex = 0;
    tr.innerHTML = `
      <td><span class="ticker">${stock.ticker}</span><span class="company">${stock.name}</span></td>
      <td>${money(stock.price)}</td>
      <td class="${stock.change >= 0 ? "positive" : "negative"}">${money(stock.change)}</td>
      <td class="${stock.change_percent >= 0 ? "positive" : "negative"}">${percent(stock.change_percent)}</td>
    `;
    tr.addEventListener("click", () => selectStock(stock.ticker));
    tr.addEventListener("keydown", (event) => {
      if (event.key === "Enter" || event.key === " ") {
        event.preventDefault();
        selectStock(stock.ticker);
      }
    });
    rows.appendChild(tr);
  }
}

async function loadTopStocks() {
  setStatus("Loading market data");
  setEmptyState("No ranked stocks are available.");
  rows.innerHTML = "";
  try {
    const data = await fetchJson("/api/stocks/top?limit=10");
    state.stocks = data.items;
    state.selectedTicker = state.stocks[0]?.ticker || null;
    renderRows();
    setStatus(`Updated ${new Date(data.as_of).toLocaleTimeString()}`);
    if (state.selectedTicker) {
      await loadHistory();
    }
  } catch (error) {
    state.stocks = [];
    setEmptyState(`Market data could not be loaded: ${error.message}`);
    renderRows();
    setStatus(error.message);
  }
}

async function selectStock(ticker) {
  state.selectedTicker = ticker;
  renderRows();
  await loadHistory();
}

async function loadHistory() {
  if (!state.selectedTicker) {
    return;
  }

  const selected = state.stocks.find((stock) => stock.ticker === state.selectedTicker);
  chartTitle.textContent = `${state.selectedTicker} Trend`;
  chartSubtitle.textContent = selected?.name || "Historical close";
  setStatus("Loading chart");

  try {
    const data = await fetchJson(
      `/api/stocks/${state.selectedTicker}/history?duration=${state.selectedDuration}`,
    );
    renderChart(data.points);
    setStatus("Ready");
  } catch (error) {
    setStatus(error.message);
  }
}

function renderChart(points) {
  const labels = points.map((point) => point.date);
  const values = points.map((point) => point.close);

  if (state.chart) {
    state.chart.destroy();
  }

  state.chart = new Chart(chartCanvas, {
    type: "line",
    data: {
      labels,
      datasets: [
        {
          label: "Close",
          data: values,
          borderColor: "#176b87",
          backgroundColor: "rgba(23, 107, 135, 0.12)",
          fill: true,
          tension: 0.25,
          pointRadius: 0,
        },
      ],
    },
    options: {
      maintainAspectRatio: false,
      interaction: {
        intersect: false,
        mode: "index",
      },
      plugins: {
        legend: {
          display: false,
        },
        tooltip: {
          callbacks: {
            label: (context) => `Close: ${money(context.parsed.y)}`,
          },
        },
      },
      scales: {
        x: {
          ticks: {
            maxTicksLimit: 8,
          },
        },
        y: {
          ticks: {
            callback: (value) => money(value),
          },
        },
      },
    },
  });
}

for (const button of durationButtons) {
  button.addEventListener("click", async () => {
    state.selectedDuration = button.dataset.duration;
    durationButtons.forEach((item) => item.classList.toggle("active", item === button));
    await loadHistory();
  });
}

refreshButton.addEventListener("click", loadTopStocks);
loadTopStocks();

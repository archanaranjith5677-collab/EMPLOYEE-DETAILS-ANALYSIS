let dashboardData = null;
let filteredRows = [];
let sortState = { column: null, direction: "asc" };
const charts = {};

const chartColors = ["#2563eb", "#dc2626", "#059669", "#d97706", "#7c3aed"];

async function loadDashboard() {
    const response = await fetch("data/dashboard_data.json");
    if (!response.ok) {
        throw new Error(`Dashboard JSON could not be loaded: ${response.status}`);
    }
    dashboardData = await response.json();
    populateFilters();
    applyFilters();
}

function populateFilters() {
    const filters = dashboardData.filters;
    fillSelect("cityFilter", filters.city);
    fillSelect("genderFilter", filters.gender);
    fillSelect("educationFilter", filters.education);
    fillSelect("paymentFilter", filters.payment_tier);
}

function fillSelect(id, values) {
    const select = document.getElementById(id);
    values.forEach((value) => {
        const option = document.createElement("option");
        option.value = String(value);
        option.textContent = String(value);
        select.appendChild(option);
    });
}

function applyFilters() {
    const city = document.getElementById("cityFilter").value;
    const gender = document.getElementById("genderFilter").value;
    const education = document.getElementById("educationFilter").value;
    const payment = document.getElementById("paymentFilter").value;

    filteredRows = dashboardData.data_table.filter((row) =>
        (!city || row.City === city) &&
        (!gender || row.Gender === gender) &&
        (!education || row.Education === education) &&
        (!payment || String(row.PaymentTier) === payment)
    );

    updateKpis(filteredRows);
    renderCharts(filteredRows);
    renderTable();
}

function updateKpis(rows) {
    const total = rows.length;
    const left = rows.filter((row) => row.LeaveOrNot === 1).length;
    const benched = rows.filter((row) => row.EverBenched === "Yes").length;
    const ageSum = rows.reduce((sum, row) => sum + row.Age, 0);
    const tenureSum = rows.reduce((sum, row) => sum + row.tenure_years, 0);

    document.getElementById("totalEmployees").textContent = total.toLocaleString();
    document.getElementById("attritionRate").textContent =
        `${total ? (left / total * 100).toFixed(2) : "0"}%`;
    document.getElementById("averageAge").textContent =
        total ? (ageSum / total).toFixed(2) : "0";
    document.getElementById("averageTenure").textContent =
        total ? (tenureSum / total).toFixed(2) : "0";
    document.getElementById("benchRate").textContent =
        `${total ? (benched / total * 100).toFixed(2) : "0"}%`;
}

function groupedAttrition(rows, column) {
    const groups = {};
    rows.forEach((row) => {
        const key = String(row[column]);
        if (!groups[key]) groups[key] = { count: 0, left: 0 };
        groups[key].count += 1;
        groups[key].left += row.LeaveOrNot;
    });
    return Object.entries(groups).map(([key, value]) => ({
        key,
        count: value.count,
        rate: value.count ? value.left / value.count * 100 : 0,
    }));
}

function createOrUpdateChart(id, type, labels, datasets, options = {}) {
    if (charts[id]) charts[id].destroy();
    charts[id] = new Chart(document.getElementById(id), {
        type,
        data: { labels, datasets },
        options: {
            responsive: true,
            maintainAspectRatio: false,
            plugins: { legend: { display: type !== "bar" } },
            ...options,
        },
    });
}

function renderCharts(rows) {
    const education = groupedAttrition(rows, "Education");
    createOrUpdateChart(
        "educationChart",
        "bar",
        education.map((item) => item.key),
        [{ label: "Attrition rate (%)", data: education.map((item) => item.rate), backgroundColor: chartColors }]
    );

    const joining = groupedAttrition(rows, "JoiningYear")
        .sort((a, b) => Number(a.key) - Number(b.key));
    createOrUpdateChart(
        "joiningChart",
        "line",
        joining.map((item) => item.key),
        [{
            label: "Attrition rate (%)",
            data: joining.map((item) => item.rate),
            borderColor: "#2563eb",
            backgroundColor: "rgba(37,99,235,.12)",
            tension: 0.25,
            fill: true,
        }]
    );

    const genderCounts = countValues(rows, "Gender");
    createOrUpdateChart(
        "genderChart",
        "doughnut",
        Object.keys(genderCounts),
        [{ data: Object.values(genderCounts), backgroundColor: ["#2563eb", "#ec4899"] }]
    );

    const benchCounts = countValues(rows, "EverBenched");
    createOrUpdateChart(
        "benchChart",
        "doughnut",
        Object.keys(benchCounts),
        [{ data: Object.values(benchCounts), backgroundColor: ["#059669", "#d97706"] }]
    );

    const histogram = buildAgeHistogram(rows);
    createOrUpdateChart(
        "ageChart",
        "bar",
        histogram.map((item) => item.bin),
        [{ label: "Employees", data: histogram.map((item) => item.count), backgroundColor: "#7c3aed" }]
    );
}

function countValues(rows, column) {
    const counts = {};
    rows.forEach((row) => {
        counts[row[column]] = (counts[row[column]] || 0) + 1;
    });
    return counts;
}

function buildAgeHistogram(rows) {
    if (!rows.length) return [];
    const counts = {};
    rows.forEach((row) => {
        const start = Math.floor(row.Age / 5) * 5;
        const bin = `${start}-${start + 4}`;
        counts[bin] = (counts[bin] || 0) + 1;
    });
    return Object.entries(counts)
        .sort((a, b) => Number(a[0].split("-")[0]) - Number(b[0].split("-")[0]))
        .map(([bin, count]) => ({ bin, count }));
}

function getSearchRows() {
    const term = document.getElementById("tableSearch").value.trim().toLowerCase();
    if (!term) return filteredRows;
    return filteredRows.filter((row) =>
        Object.values(row).some((value) => String(value).toLowerCase().includes(term))
    );
}

function renderTable() {
    let rows = getSearchRows();
    if (sortState.column) {
        rows = [...rows].sort((a, b) => {
            const left = a[sortState.column];
            const right = b[sortState.column];
            const result = typeof left === "number"
                ? left - right
                : String(left).localeCompare(String(right));
            return sortState.direction === "asc" ? result : -result;
        });
    }

    const body = document.getElementById("employeeRows");
    body.innerHTML = rows.slice(0, 500).map((row) => `
        <tr>
            <td>${row.Education}</td><td>${row.JoiningYear}</td><td>${row.City}</td>
            <td>${row.PaymentTier}</td><td>${row.Age}</td><td>${row.Gender}</td>
            <td>${row.EverBenched}</td><td>${row.ExperienceInCurrentDomain}</td>
            <td>${row.LeaveOrNot}</td>
        </tr>
    `).join("");
    document.getElementById("tableCount").textContent =
        `${rows.length.toLocaleString()} matching employee rows${rows.length > 500 ? " (first 500 shown)" : ""}`;
}

document.querySelectorAll("th[data-column]").forEach((header) => {
    header.addEventListener("click", () => {
        const column = header.dataset.column;
        if (sortState.column === column) {
            sortState.direction = sortState.direction === "asc" ? "desc" : "asc";
        } else {
            sortState = { column, direction: "asc" };
        }
        renderTable();
    });
});

["cityFilter", "genderFilter", "educationFilter", "paymentFilter"].forEach((id) => {
    document.getElementById(id).addEventListener("change", applyFilters);
});
document.getElementById("tableSearch").addEventListener("input", renderTable);
document.getElementById("resetFilters").addEventListener("click", () => {
    ["cityFilter", "genderFilter", "educationFilter", "paymentFilter"].forEach((id) => {
        document.getElementById(id).value = "";
    });
    document.getElementById("tableSearch").value = "";
    applyFilters();
});

loadDashboard().catch((error) => {
    document.querySelector("main").innerHTML =
        `<section class="panel"><h2>Dashboard unavailable</h2><p>${error.message}</p></section>`;
});

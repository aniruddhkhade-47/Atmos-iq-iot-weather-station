
// ATMOS IQ - Live Weather Dashboard

const REFRESH_INTERVAL = 5000;

let latestHistory = [];
let requestRunning = false;

// Update HTML elements safely
function setText(id, value) {
    const element = document.getElementById(id);

    if (element) {
        element.textContent = value;
    }
}

// Format numeric values
function formatNumber(value, decimals = 1) {
    if (value === null || value === undefined) {
        return "--";
    }

    const number = Number(value);

    return Number.isFinite(number)
        ? number.toFixed(decimals)
        : "--";
}

// Format timestamp
function formatTime(timestamp) {
    return new Date(timestamp).toLocaleTimeString(
        "en-IN",
        { hour12: false }
    );
}

// Update connection status
function updateStatus(status) {
    const badge = document.getElementById(
        "connection-status"
    );

    badge.className = "status-badge";

    if (status === "online") {
        badge.classList.add("online");
        badge.textContent = "● DATA ONLINE";
    } else if (status === "offline") {
        badge.classList.add("offline");
        badge.textContent = "● DATA OFFLINE";
    } else {
        badge.classList.add("offline");
        badge.textContent = "● API UNAVAILABLE";
    }
}

// Update statistical values
function updateStatistics(stats) {
    const metrics = {
        temperature: "temp",
        humidity: "hum",
        light: "light",
        rssi: "rssi"
    };

    for (const [metric, prefix] of Object.entries(metrics)) {
        setText(
            `${prefix}-min`,
            formatNumber(stats[metric].minimum, 2)
        );

        setText(
            `${prefix}-max`,
            formatNumber(stats[metric].maximum, 2)
        );

        setText(
            `${prefix}-avg`,
            formatNumber(stats[metric].average, 2)
        );
    }
}

// Update alert center
function updateAlerts(alerts) {
    const container = document.getElementById(
        "alerts-container"
    );

    container.replaceChildren();

    if (alerts.length === 0) {
        const item = document.createElement("div");

        item.className = "alert success";
        item.textContent =
            "✓ No active threshold warnings.";

        container.appendChild(item);
        return;
    }

    alerts.forEach(alert => {
        const item = document.createElement("div");

        const type = alert.type === "danger"
            ? "danger"
            : "warning";

        item.className = `alert ${type}`;
        item.textContent = "⚠ " + alert.message;

        container.appendChild(item);
    });
}

// Update weather history table
function updateHistory(history) {
    const tbody = document.getElementById(
        "history-body"
    );

    tbody.replaceChildren();

    [...history].reverse().forEach(record => {
        const row = document.createElement("tr");

        const values = [
            record.reading_id,
            new Date(record.timestamp).toLocaleString("en-IN"),
            formatNumber(record.temperature) + " °C",
            formatNumber(record.humidity) + " %",
            formatNumber(record.light, 0) + " %",
            formatNumber(record.rssi, 0) + " dBm",
            String(record.mode).toUpperCase()
        ];

        values.forEach(value => {
            const cell = document.createElement("td");
            cell.textContent = value;
            row.appendChild(cell);
        });

        tbody.appendChild(row);
    });
}

// Native Canvas chart engine
function drawChart(id, history, metric, color, unit) {
    const canvas = document.getElementById(id);

    if (!canvas || history.length === 0) {
        return;
    }

    const ctx = canvas.getContext("2d");

    const width = canvas.clientWidth;
    const height = canvas.clientHeight;
    const ratio = window.devicePixelRatio || 1;

    if (width < 100 || height < 100) {
        return;
    }

    canvas.width = width * ratio;
    canvas.height = height * ratio;

    ctx.scale(ratio, ratio);
    ctx.clearRect(0, 0, width, height);

    const padding = {
        left: 52,
        right: 18,
        top: 20,
        bottom: 35
    };

    const chartWidth =
        width - padding.left - padding.right;

    const chartHeight =
        height - padding.top - padding.bottom;

    const values = history.map(
        record => Number(record[metric])
    );

    let min = Math.min(...values);
    let max = Math.max(...values);

    const margin = Math.max((max - min) * 0.15, 1);

    min -= margin;
    max += margin;

    const range = max - min;

    const points = values.map((value, index) => ({
        x: padding.left +
            (history.length === 1
                ? chartWidth / 2
                : index * chartWidth / (history.length - 1)),

        y: padding.top +
            chartHeight -
            ((value - min) / range) * chartHeight
    }));

    // Horizontal grid and Y-axis labels
    ctx.font = "10px Segoe UI";
    ctx.textAlign = "right";

    for (let i = 0; i <= 4; i++) {
        const y = padding.top + i * chartHeight / 4;
        const value = max - i * range / 4;

        ctx.beginPath();
        ctx.strokeStyle = "#26364d";
        ctx.setLineDash([4, 4]);

        ctx.moveTo(padding.left, y);
        ctx.lineTo(width - padding.right, y);
        ctx.stroke();

        ctx.fillStyle = "#94a3b8";

        ctx.fillText(
            value.toFixed(1) + unit,
            padding.left - 7,
            y + 3
        );
    }

    ctx.setLineDash([]);

    // Gradient area
    const gradient = ctx.createLinearGradient(
        0, padding.top,
        0, height - padding.bottom
    );

    gradient.addColorStop(0, color + "40");
    gradient.addColorStop(1, color + "00");

    ctx.beginPath();

    points.forEach((point, index) => {
        if (index === 0) {
            ctx.moveTo(point.x, point.y);
        } else {
            ctx.lineTo(point.x, point.y);
        }
    });

    ctx.lineTo(
        points[points.length - 1].x,
        height - padding.bottom
    );

    ctx.lineTo(
        points[0].x,
        height - padding.bottom
    );

    ctx.closePath();
    ctx.fillStyle = gradient;
    ctx.fill();

    // Main graph line
    ctx.beginPath();
    ctx.strokeStyle = color;
    ctx.lineWidth = 2.5;
    ctx.lineJoin = "round";

    points.forEach((point, index) => {
        if (index === 0) {
            ctx.moveTo(point.x, point.y);
        } else {
            ctx.lineTo(point.x, point.y);
        }
    });

    ctx.stroke();

    // Data points
    points.forEach(point => {
        ctx.beginPath();
        ctx.arc(point.x, point.y, 3, 0, Math.PI * 2);
        ctx.fillStyle = color;
        ctx.fill();
    });

    // Time labels
    ctx.fillStyle = "#94a3b8";
    ctx.textAlign = "center";

    const step = Math.max(
        1, Math.ceil(history.length / 5)
    );

    history.forEach((record, index) => {
        if (index % step === 0) {
            ctx.fillText(
                formatTime(record.timestamp),
                points[index].x,
                height - 10
            );
        }
    });
}

// Render all four charts
function renderCharts(history) {
    drawChart(
        "temperature-chart",
        history,
        "temperature",
        "#fb923c",
        "°"
    );

    drawChart(
        "humidity-chart",
        history,
        "humidity",
        "#38bdf8",
        "%"
    );

    drawChart(
        "light-chart",
        history,
        "light",
        "#facc15",
        "%"
    );

    drawChart(
        "signal-chart",
        history,
        "rssi",
        "#4ade80",
        ""
    );
}

// Fetch live data from Flask API
async function fetchWeatherData() {
    if (requestRunning) {
        return;
    }

    requestRunning = true;

    try {
        const response = await fetch(
            "/api/weather",
            { cache: "no-store" }
        );

        if (!response.ok) {
            throw new Error(
                "API returned HTTP " + response.status
            );
        }

        const data = await response.json();

        if (data.status !== "success") {
            throw new Error("Weather data unavailable");
        }

        const latest = data.latest;

        // Update main weather cards
        setText(
            "temperature",
            formatNumber(latest.temperature)
        );

        setText(
            "humidity",
            formatNumber(latest.humidity)
        );

        setText(
            "light",
            formatNumber(latest.light, 0)
        );

        setText(
            "rssi",
            formatNumber(latest.rssi, 0)
        );

        // Update system information
        setText("total-records", data.total_records);

        setText(
            "analyzed-records",
            data.analyzed_records
        );

        setText(
            "last-updated",
            "Last reading: " + formatTime(latest.timestamp)
        );

        setText(
            "last-seen",
            Math.floor(data.seconds_since_update) +
            " seconds ago"
        );

        updateStatus(data.device_status);
        updateStatistics(data.statistics);
        updateAlerts(data.alerts);
        updateHistory(data.history);

        latestHistory = data.history;
        renderCharts(latestHistory);

        console.log(
            "[ATMOS IQ] Dashboard updated successfully"
        );

    } catch (error) {
        updateStatus("error");

        updateAlerts([{
            type: "danger",
            message:
                "Unable to retrieve weather data. " +
                "Displayed readings may be outdated."
        }]);

        setText(
            "last-updated",
            "Live updates unavailable"
        );

        console.error("[ATMOS IQ]", error);

    } finally {
        requestRunning = false;
    }
}

// Redraw graphs when browser size changes
window.addEventListener("resize", () => {
    renderCharts(latestHistory);
});

// Initial loading and automatic refresh
fetchWeatherData();

setInterval(
    fetchWeatherData,
    REFRESH_INTERVAL
);

// ATMOS IQ - Sound Notification Engine

let audioContext = null;
let soundEnabled = false;
let previousAlerts = new Set();

function playAlertSound() {
    if (!soundEnabled || !audioContext) {
        return;
    }

    const oscillator = audioContext.createOscillator();
    const gain = audioContext.createGain();

    oscillator.connect(gain);
    gain.connect(audioContext.destination);

    oscillator.type = "sine";
    oscillator.frequency.value = 880;

    gain.gain.setValueAtTime(
        0.15, audioContext.currentTime
    );

    gain.gain.exponentialRampToValueAtTime(
        0.001, audioContext.currentTime + 0.6
    );

    oscillator.start();
    oscillator.stop(audioContext.currentTime + 0.6);
}

// Create sound control button
const soundButton = document.createElement("button");

soundButton.textContent = "Enable Alert Sound";
soundButton.className = "download-button";
soundButton.style.cursor = "pointer";
soundButton.style.border = "none";
soundButton.style.marginTop = "15px";

document.getElementById("alerts-container")
    .before(soundButton);

soundButton.addEventListener("click", async () => {
    if (!audioContext) {
        audioContext = new (
            window.AudioContext ||
            window.webkitAudioContext
        )();
    }

    await audioContext.resume();

    soundEnabled = !soundEnabled;

    soundButton.textContent = soundEnabled
        ? "Disable Alert Sound"
        : "Enable Alert Sound";

    soundButton.style.background = soundEnabled
        ? "#15803d"
        : "#0284c7";

    if (soundEnabled) {
        playAlertSound();
    }
});

// Monitor newly detected alerts
const originalUpdateAlerts = updateAlerts;

updateAlerts = function(alerts) {
    originalUpdateAlerts(alerts);

    const currentAlerts = new Set(
        alerts.map(alert => alert.message)
    );

    const newAlert = [...currentAlerts].some(
        message => !previousAlerts.has(message)
    );

    if (newAlert) {
        playAlertSound();
    }

    previousAlerts = currentAlerts;
};


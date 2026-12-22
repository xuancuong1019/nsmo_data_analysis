"""Web demo tương tác cho Phần 9: dự đoán đỉnh phụ tải điện theo miền.

Dùng hoàn toàn thư viện chuẩn (`http.server`) kết hợp trực tiếp với
`s01_raw_data`, `s02_preprocess`, `s03_model` và `models/model.joblib`.
Chạy: `python demo_web.py` rồi mở http://127.0.0.1:8000
"""

from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

import config  # noqa: E402
import s01_raw_data as s01  # noqa: E402
import s02_preprocess as s02  # noqa: E402
import s03_model as s03  # noqa: E402

HOST = "127.0.0.1"
PORT = 8000
MODELS = s03.load_model()

WEEKDAY_VN = [
    "Thứ 2", "Thứ 3", "Thứ 4", "Thứ 5", "Thứ 6", "Thứ 7", "Chủ nhật"
]
REGION_SCALE = {
    "north": {"label": "Miền Bắc", "degree": 2, "min": 10000, "max": 30000},
    "central": {"label": "Miền Trung", "degree": 2, "min": 2000, "max": 8500},
    "south": {"label": "Miền Nam", "degree": 1, "min": 7000, "max": 24000},
}

HTML_PAGE = r"""<!DOCTYPE html>
<html lang="vi">
<head>
<meta charset="UTF-8" />
<meta name="viewport" content="width=device-width, initial-scale=1.0" />
<title>Demo Dự đoán Đỉnh Phụ tải Điện theo Miền</title>
<style>
  :root {
    --bg: #f4f6f9;
    --card: #ffffff;
    --border: #dce3ec;
    --text: #0f172a;
    --muted: #64748b;
    --primary: #1d4ed8;
    --primary-soft: #eff6ff;
    --accent: #0f766e;
    --danger: #b91c1c;
  }
  * { box-sizing: border-box; }
  body {
    margin: 0;
    font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif;
    background: var(--bg);
    color: var(--text);
  }
  header {
    background: #0f172a;
    color: #fff;
    padding: 18px 28px;
    border-bottom: 3px solid var(--primary);
  }
  header h1 {
    margin: 0;
    font-size: 20px;
    font-weight: 700;
  }
  header p {
    margin: 4px 0 0;
    font-size: 13px;
    color: #cbd5e1;
  }
  .container {
    max-width: 1220px;
    margin: 22px auto;
    padding: 0 20px 36px;
    display: grid;
    grid-template-columns: 1.15fr 0.85fr;
    gap: 20px;
    align-items: start;
  }
  @media (max-width: 920px) {
    .container { grid-template-columns: 1fr; }
  }
  .card {
    background: var(--card);
    border: 1px solid var(--border);
    border-radius: 12px;
    padding: 20px;
    box-shadow: 0 1px 3px rgba(15, 23, 42, 0.05);
  }
  .card h2 {
    margin: 0 0 14px;
    font-size: 15px;
    text-transform: uppercase;
    letter-spacing: 0.04em;
    color: #334155;
    border-bottom: 1px solid #eef2f7;
    padding-bottom: 8px;
  }
  .presets {
    display: flex;
    flex-wrap: wrap;
    gap: 8px;
    margin-bottom: 16px;
  }
  .preset-btn {
    border: 1px solid #cbd5e1;
    background: #f8fafc;
    color: #1e293b;
    padding: 6px 11px;
    border-radius: 8px;
    font-size: 12.5px;
    cursor: pointer;
    transition: all 0.15s;
  }
  .preset-btn:hover {
    background: var(--primary-soft);
    border-color: var(--primary);
    color: var(--primary);
  }
  .top-row {
    display: grid;
    grid-template-columns: 1fr 1.4fr;
    gap: 14px;
    margin-bottom: 16px;
  }
  label.field-label {
    display: block;
    font-size: 12.5px;
    font-weight: 600;
    color: #334155;
    margin-bottom: 6px;
  }
  input[type="date"] {
    width: 100%;
    padding: 9px 11px;
    border: 1px solid #cbd5e1;
    border-radius: 8px;
    font-size: 14px;
    color: var(--text);
    background: #fff;
  }
  .region-group {
    display: grid;
    grid-template-columns: repeat(3, 1fr);
    gap: 8px;
  }
  .region-btn {
    padding: 9px 6px;
    border: 1px solid #cbd5e1;
    background: #fff;
    border-radius: 8px;
    font-size: 13px;
    font-weight: 600;
    cursor: pointer;
    color: #334155;
    transition: all 0.15s;
  }
  .region-btn.active {
    background: var(--primary);
    border-color: var(--primary);
    color: #fff;
  }
  .slider-list {
    display: flex;
    flex-direction: column;
    gap: 12px;
  }
  .slider-item {
    display: grid;
    grid-template-columns: 165px 1fr 92px;
    gap: 12px;
    align-items: center;
    padding: 8px 10px;
    background: #f8fafc;
    border: 1px solid #e2e8f0;
    border-radius: 8px;
  }
  .slider-meta {
    display: flex;
    flex-direction: column;
  }
  .slider-meta strong {
    font-size: 13px;
    color: #0f172a;
  }
  .slider-meta span {
    font-size: 11.5px;
    color: var(--muted);
  }
  input[type="range"] {
    width: 100%;
    accent-color: var(--primary);
    cursor: pointer;
  }
  .num-wrap {
    display: flex;
    align-items: center;
    gap: 4px;
  }
  .num-wrap input[type="number"] {
    width: 68px;
    padding: 5px 6px;
    border: 1px solid #cbd5e1;
    border-radius: 6px;
    font-size: 13px;
    text-align: right;
    font-weight: 600;
  }
  .unit {
    font-size: 11.5px;
    color: var(--muted);
    min-width: 24px;
  }
  .actions {
    display: flex;
    align-items: center;
    justify-content: space-between;
    margin-top: 16px;
    gap: 12px;
  }
  .auto-toggle {
    display: flex;
    align-items: center;
    gap: 6px;
    font-size: 13px;
    color: #334155;
    cursor: pointer;
  }
  .btn-primary {
    background: var(--primary);
    color: #fff;
    border: none;
    padding: 10px 20px;
    border-radius: 8px;
    font-size: 14px;
    font-weight: 600;
    cursor: pointer;
  }
  .btn-primary:hover { background: #1e40af; }
  .btn-secondary {
    background: #fff;
    color: #334155;
    border: 1px solid #cbd5e1;
    padding: 9px 14px;
    border-radius: 8px;
    font-size: 13px;
    cursor: pointer;
  }
  .btn-secondary:hover { background: #f1f5f9; }
  .result-box {
    background: linear-gradient(135deg, #0f172a 0%, #1e3a8a 100%);
    color: #fff;
    border-radius: 12px;
    padding: 22px;
    margin-bottom: 16px;
  }
  .result-label {
    font-size: 12.5px;
    text-transform: uppercase;
    letter-spacing: 0.06em;
    color: #bfdbfe;
  }
  .result-value {
    font-size: 40px;
    font-weight: 800;
    margin: 6px 0 4px;
    letter-spacing: -0.02em;
  }
  .result-sub {
    font-size: 13px;
    color: #dbeafe;
  }
  .meter {
    margin-top: 14px;
    height: 10px;
    background: rgba(255, 255, 255, 0.2);
    border-radius: 999px;
    overflow: hidden;
  }
  .meter-fill {
    height: 100%;
    background: #38bdf8;
    width: 0%;
    transition: width 0.25s ease;
  }
  .meter-labels {
    display: flex;
    justify-content: space-between;
    font-size: 11px;
    color: #cbd5e1;
    margin-top: 4px;
  }
  .info-grid {
    display: grid;
    grid-template-columns: repeat(2, 1fr);
    gap: 10px;
    margin-bottom: 16px;
  }
  .info-chip {
    background: #f8fafc;
    border: 1px solid #e2e8f0;
    border-radius: 8px;
    padding: 9px 11px;
  }
  .info-chip .k {
    font-size: 11.5px;
    color: var(--muted);
  }
  .info-chip .v {
    font-size: 14px;
    font-weight: 700;
    color: #0f172a;
    margin-top: 2px;
  }
  .badge {
    display: inline-block;
    padding: 2px 8px;
    border-radius: 999px;
    font-size: 11.5px;
    font-weight: 600;
  }
  .badge-normal { background: #e2e8f0; color: #334155; }
  .badge-warn { background: #fef3c7; color: #92400e; }
  .badge-tet { background: #fee2e2; color: #991b1b; }
  .error-msg {
    display: none;
    background: #fef2f2;
    border: 1px solid #fecaca;
    color: var(--danger);
    padding: 9px 12px;
    border-radius: 8px;
    font-size: 13px;
    margin-bottom: 12px;
  }
  table {
    width: 100%;
    border-collapse: collapse;
    font-size: 12.5px;
  }
  th, td {
    text-align: left;
    padding: 7px 6px;
    border-bottom: 1px solid #e2e8f0;
  }
  th {
    color: var(--muted);
    font-weight: 600;
    font-size: 11.5px;
  }
  td.num { text-align: right; font-variant-numeric: tabular-nums; font-weight: 600; }
</style>
</head>
<body>
<header>
  <h1>Demo Dự đoán Đỉnh Phụ tải Điện theo Miền (Phần 9 — V2_BM)</h1>
  <p>3 Pipeline Hồi quy tuyến tính mở rộng đa thức + Log target (models/model.joblib) · Gọi trực tiếp s03.predict_manual()</p>
</header>

<div class="container">
  <!-- LEFT: INPUTS -->
  <div class="card">
    <h2>1. Chọn ngày, miền & thông số thời tiết</h2>

    <div class="presets">
      <button class="preset-btn" onclick="applyPreset('north_hot')">Ngày thường nóng · Bắc</button>
      <button class="preset-btn" onclick="applyPreset('south_wknd')">Cuối tuần nóng · Nam</button>
      <button class="preset-btn" onclick="applyPreset('south_tet')">Mùng 1 Tết · Nam</button>
      <button class="preset-btn" onclick="applyPreset('central_norm')">Ngày thường · Trung</button>
    </div>

    <div class="top-row">
      <div>
        <label class="field-label" for="dateInput">Ngày dương lịch</label>
        <input type="date" id="dateInput" value="2025-06-04" min="2022-01-01" max="2030-12-31" />
      </div>
      <div>
        <label class="field-label">Miền dự đoán</label>
        <div class="region-group">
          <button class="region-btn active" data-region="north" onclick="setRegion('north')">Miền Bắc</button>
          <button class="region-btn" data-region="central" onclick="setRegion('central')">Miền Trung</button>
          <button class="region-btn" data-region="south" onclick="setRegion('south')">Miền Nam</button>
        </div>
      </div>
    </div>

    <div id="errorBox" class="error-msg"></div>

    <div class="slider-list" id="sliderList"></div>

    <div class="actions">
      <label class="auto-toggle">
        <input type="checkbox" id="autoPredict" checked />
        Tự động dự đoán khi kéo trượt
      </label>
      <div style="display:flex; gap:8px;">
        <button class="btn-secondary" onclick="saveToHistory()">Lưu so sánh</button>
        <button class="btn-primary" onclick="runPredict()">Dự đoán ngay</button>
      </div>
    </div>
  </div>

  <!-- RIGHT: RESULTS -->
  <div>
    <div class="result-box">
      <div class="result-label" id="resHeader">Đỉnh phụ tải dự đoán — Miền Bắc</div>
      <div class="result-value" id="resMw">— MW</div>
      <div class="result-sub" id="resSub">Đang chờ dữ liệu...</div>
      <div class="meter"><div class="meter-fill" id="meterFill"></div></div>
      <div class="meter-labels">
        <span id="meterMin">0 MW</span>
        <span id="meterMax">30.000 MW</span>
      </div>
    </div>

    <div class="card" style="margin-bottom: 16px;">
      <h2>2. Đặc trưng lịch & dẫn xuất tự sinh</h2>
      <div class="info-grid">
        <div class="info-chip">
          <div class="k">Thứ trong tuần</div>
          <div class="v" id="infoWeekday">—</div>
        </div>
        <div class="info-chip">
          <div class="k">Loại ngày (s01)</div>
          <div class="v" id="infoDayType">—</div>
        </div>
        <div class="info-chip">
          <div class="k">Biên độ nhiệt (t_range)</div>
          <div class="v" id="infoTrange">—</div>
        </div>
        <div class="info-chip">
          <div class="k">Cách Tết (trước / sau)</div>
          <div class="v" id="infoTetDist">—</div>
        </div>
      </div>
    </div>

    <div class="card">
      <div style="display:flex; justify-content:space-between; align-items:center; margin-bottom:8px;">
        <h2 style="margin:0; border:none; padding:0;">3. Bảng so sánh các kịch bản đã lưu</h2>
        <button class="btn-secondary" style="padding:4px 9px; font-size:11.5px;" onclick="clearHistory()">Xóa</button>
      </div>
      <table>
        <thead>
          <tr>
            <th>Ngày</th>
            <th>Miền</th>
            <th>t_max</th>
            <th>Loại ngày</th>
            <th style="text-align:right;">Dự đoán (MW)</th>
          </tr>
        </thead>
        <tbody id="historyBody">
          <tr><td colspan="5" style="color:#94a3b8; text-align:center;">Bấm "Lưu so sánh" để giữ kịch bản đối chiếu</td></tr>
        </tbody>
      </table>
    </div>
  </div>
</div>

<script>
const FIELDS = [
  { key: "t_max",      label: "Nhiệt độ tối đa",      sub: "t_max (đa thức)",  min: 10,  max: 43,   step: 0.1, val: 36.5, unit: "°C" },
  { key: "t_min",      label: "Nhiệt độ tối thiểu",   sub: "t_min -> t_range", min: 5,   max: 35,   step: 0.1, val: 27.0, unit: "°C" },
  { key: "rh_min",     label: "Độ ẩm tối thiểu",      sub: "rh_min",           min: 15,  max: 100,  step: 1,   val: 45,   unit: "%" },
  { key: "rad_sum",    label: "Tổng bức xạ mặt trời", sub: "rad_sum",          min: 0,   max: 9000, step: 50,  val: 6500, unit: "W/m²" },
  { key: "rain_hours", label: "Số giờ mưa",           sub: "rain_hours",       min: 0,   max: 24,   step: 1,   val: 0,    unit: "giờ" },
  { key: "cloud_mean", label: "Độ che phủ mây TB",    sub: "cloud_mean",       min: 0,   max: 100,  step: 1,   val: 40,   unit: "%" },
  { key: "wind_mean",  label: "Tốc độ gió TB",        sub: "wind_mean",        min: 0,   max: 40,   step: 0.5, val: 10.0, unit: "km/h" },
];

const PRESETS = {
  north_hot:    { date: "2025-06-04", region: "north",   t_max: 36.5, t_min: 27.0, rh_min: 45, rad_sum: 6500, rain_hours: 0, cloud_mean: 40, wind_mean: 10.0 },
  south_wknd:   { date: "2025-06-07", region: "south",   t_max: 36.5, t_min: 27.0, rh_min: 45, rad_sum: 6500, rain_hours: 0, cloud_mean: 40, wind_mean: 10.0 },
  south_tet:    { date: "2025-01-29", region: "south",   t_max: 21.0, t_min: 15.0, rh_min: 60, rad_sum: 2500, rain_hours: 3, cloud_mean: 80, wind_mean: 12.0 },
  central_norm: { date: "2025-07-15", region: "central", t_max: 34.0, t_min: 25.5, rh_min: 55, rad_sum: 5800, rain_hours: 1, cloud_mean: 50, wind_mean: 11.0 },
};

let currentRegion = "north";
let lastResult = null;
let timer = null;
const history = [];

function initSliders() {
  const wrap = document.getElementById("sliderList");
  FIELDS.forEach(f => {
    const row = document.createElement("div");
    row.className = "slider-item";
    row.innerHTML = `
      <div class="slider-meta">
        <strong>${f.label}</strong>
        <span>${f.sub}</span>
      </div>
      <input type="range" id="rng_${f.key}" min="${f.min}" max="${f.max}" step="${f.step}" value="${f.val}" />
      <div class="num-wrap">
        <input type="number" id="num_${f.key}" min="${f.min}" max="${f.max}" step="${f.step}" value="${f.val}" />
        <span class="unit">${f.unit}</span>
      </div>
    `;
    wrap.appendChild(row);
    const rng = row.querySelector(`#rng_${f.key}`);
    const num = row.querySelector(`#num_${f.key}`);
    rng.addEventListener("input", () => { num.value = rng.value; schedulePredict(); });
    num.addEventListener("input", () => { rng.value = num.value; schedulePredict(); });
  });
  document.getElementById("dateInput").addEventListener("change", schedulePredict);
}

function setRegion(reg) {
  currentRegion = reg;
  document.querySelectorAll(".region-btn").forEach(b => {
    b.classList.toggle("active", b.dataset.region === reg);
  });
  schedulePredict();
}

function applyPreset(key) {
  const p = PRESETS[key];
  document.getElementById("dateInput").value = p.date;
  setRegion(p.region);
  FIELDS.forEach(f => {
    document.getElementById(`rng_${f.key}`).value = p[f.key];
    document.getElementById(`num_${f.key}`).value = p[f.key];
  });
  runPredict();
}

function schedulePredict() {
  if (!document.getElementById("autoPredict").checked) return;
  clearTimeout(timer);
  timer = setTimeout(runPredict, 120);
}

function getPayload() {
  const weather = {};
  FIELDS.forEach(f => {
    weather[f.key] = parseFloat(document.getElementById(`num_${f.key}`).value);
  });
  return {
    date: document.getElementById("dateInput").value,
    region: currentRegion,
    weather,
  };
}

async function runPredict() {
  const errBox = document.getElementById("errorBox");
  const payload = getPayload();
  if (payload.weather.t_min > payload.weather.t_max) {
    errBox.style.display = "block";
    errBox.textContent = "Lưu ý: Nhiệt độ tối thiểu (t_min) đang lớn hơn nhiệt độ tối đa (t_max).";
  } else {
    errBox.style.display = "none";
  }
  try {
    const res = await fetch("/api/predict", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(payload),
    });
    const data = await res.json();
    if (!res.ok) throw new Error(data.error || "Lỗi dự đoán");
    lastResult = data;
    renderResult(data);
  } catch (e) {
    errBox.style.display = "block";
    errBox.textContent = e.message;
  }
}

function renderResult(d) {
  document.getElementById("resHeader").textContent =
    `Đỉnh phụ tải dự đoán — ${d.region_label} (bậc đa thức ${d.degree})`;
  document.getElementById("resMw").textContent =
    `${d.pred_mw.toLocaleString("vi-VN", { maximumFractionDigits: 1 })} MW`;
  document.getElementById("resSub").textContent =
    `≈ ${(d.pred_mw / 1000).toFixed(2)} GW · Ngày ${d.date} (${d.weekday_label})`;

  const pct = Math.max(0, Math.min(100, ((d.pred_mw - d.scale_min) / (d.scale_max - d.scale_min)) * 100));
  document.getElementById("meterFill").style.width = `${pct.toFixed(1)}%`;
  document.getElementById("meterMin").textContent = `${d.scale_min.toLocaleString("vi-VN")} MW`;
  document.getElementById("meterMax").textContent = `${d.scale_max.toLocaleString("vi-VN")} MW`;

  document.getElementById("infoWeekday").textContent = d.weekday_label;
  let badge = `<span class="badge badge-normal">${d.day_type}</span>`;
  if (d.is_tet) badge = `<span class="badge badge-tet">${d.day_type}</span>`;
  else if (d.is_holiday || d.is_near_holiday || d.is_weekend) badge = `<span class="badge badge-warn">${d.day_type}</span>`;
  document.getElementById("infoDayType").innerHTML = badge;
  document.getElementById("infoTrange").textContent = `${d.t_range.toFixed(1)} °C`;
  document.getElementById("infoTetDist").textContent =
    `${d.days_before_tet} ngày / ${d.days_after_tet} ngày`;
}

function saveToHistory() {
  if (!lastResult) return;
  history.unshift({ ...lastResult });
  if (history.length > 8) history.pop();
  renderHistory();
}

function clearHistory() {
  history.length = 0;
  renderHistory();
}

function renderHistory() {
  const tbody = document.getElementById("historyBody");
  if (!history.length) {
    tbody.innerHTML = '<tr><td colspan="5" style="color:#94a3b8; text-align:center;">Bấm "Lưu so sánh" để giữ kịch bản đối chiếu</td></tr>';
    return;
  }
  tbody.innerHTML = history.map(r => `
    <tr>
      <td>${r.date}</td>
      <td>${r.region_label}</td>
      <td>${r.t_max.toFixed(1)}°C</td>
      <td>${r.day_type}</td>
      <td class="num">${r.pred_mw.toLocaleString("vi-VN", { maximumFractionDigits: 1 })}</td>
    </tr>
  `).join("");
}

initSliders();
runPredict();
</script>
</body>
</html>
"""


def _day_type_label(row):
    if int(row["is_tet"]) == 1:
        return "Tết Âm lịch"
    if int(row["is_holiday"]) == 1:
        return "Nghỉ lễ"
    if int(row["is_near_holiday"]) == 1:
        return "Cận lễ"
    if int(row["is_weekend"]) == 1:
        return "Cuối tuần"
    return "Ngày thường"


class DemoHandler(BaseHTTPRequestHandler):
    """Phục vụ giao diện HTML và API JSON `/api/predict`."""

    def _send_json(self, status, payload):
        body = json.dumps(payload, ensure_ascii=False).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        if self.path in ("/", "/index.html"):
            body = HTML_PAGE.encode("utf-8")
            self.send_response(200)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)
        else:
            self.send_error(404)

    def do_POST(self):
        if self.path != "/api/predict":
            self.send_error(404)
            return
        try:
            length = int(self.headers.get("Content-Length", 0))
            req = json.loads(self.rfile.read(length).decode("utf-8"))
            date = str(req["date"])
            region = str(req["region"])
            if region not in config.REGIONS:
                raise ValueError(f"Vùng không hợp lệ: {region}")
            weather = {k: float(req["weather"][k]) for k in config.WEATHER_INPUTS}

            pred_mw = s03.predict_manual(MODELS, date=date, region=region, **weather)
            cal = s01.make_calendar_features(date, date)
            feat = s02.make_features(cal.assign(region=region, **weather)).iloc[0]
            meta = REGION_SCALE[region]

            self._send_json(200, {
                "date": date,
                "region": region,
                "region_label": meta["label"],
                "degree": meta["degree"],
                "scale_min": meta["min"],
                "scale_max": meta["max"],
                "pred_mw": round(pred_mw, 2),
                "t_max": weather["t_max"],
                "t_range": float(feat["t_range"]),
                "weekday_label": WEEKDAY_VN[int(feat["weekday"])],
                "is_tet": int(feat["is_tet"]),
                "is_holiday": int(feat["is_holiday"]),
                "is_near_holiday": int(feat["is_near_holiday"]),
                "is_weekend": int(feat["is_weekend"]),
                "days_before_tet": int(feat["days_before_tet"]),
                "days_after_tet": int(feat["days_after_tet"]),
                "day_type": _day_type_label(feat),
            })
        except Exception as exc:
            self._send_json(400, {"error": str(exc)})

    def log_message(self, format, *args):
        return


def main():
    server = ThreadingHTTPServer((HOST, PORT), DemoHandler)
    print(f"Web demo đang chạy tại: http://{HOST}:{PORT}")
    print("Nhấn Ctrl+C để dừng server.")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        server.server_close()


if __name__ == "__main__":
    main()

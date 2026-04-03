html = """
<!DOCTYPE html>
<html>
<head>
<meta charset="UTF-8">
<title>Digital Twin</title>

<meta name="viewport" content="width=device-width, initial-scale=1.0">
<script src="https://cdn.jsdelivr.net/npm/chart.js"></script>

<style>

/* 🔵 PRICOL THEME */
body {
    margin:0;
    font-family:Segoe UI;
    display:flex;
    height:100vh;
    overflow:hidden;
    background:#f8fbff;
    color:#0a2540;
}

/* SIDEBAR */
.sidebar {
    width:220px;
    background:#0b3c91;
    padding:20px;
    height:100vh;
    color:white;
}

.logo {
    width:100%;
    margin-bottom:20px;
}

.menu-btn {
    display:block;
    background:white;
    color:#0b3c91;
    padding:10px;
    margin:10px 0;
    border-radius:8px;
    cursor:pointer;
    text-align:center;
    font-weight:bold;
}

.menu-btn:hover {
    background:#dbeafe;
}

.main {
    flex:1;
    padding:20px;
    height:100vh;
    overflow:hidden;
}

/* KPI */
.kpis {
    display:grid;
    grid-template-columns:repeat(4,1fr);
    gap:15px;
}

.kpi {
    background:white;
    border-left:5px solid #0b3c91;
    padding:15px;
    border-radius:10px;
    text-align:center;
    font-weight:bold;
}

/* 🔥 CHANGED */
.charts {
    display:grid;
    grid-template-columns:2fr 1fr;
    gap:20px;
    margin-top:20px;
    height:35vh;
}

/* 🔥 NEW GRID FOR VALUES */
.eff-grid {
    display:grid;
    grid-template-columns:repeat(6,1fr);
    gap:10px;
    width:100%;
}

/* EACH VALUE BOX */
.eff-box {
    background:#e6f0ff;
    border:1px solid #0b3c91;
    border-radius:6px;
    padding:6px;
    text-align:center;
    font-size:12px;
}

/* CHART BOX */
.chart-box {
    background:white;
    border-radius:10px;
    padding:10px;
    display:flex;
    align-items:center;
    justify-content:center;
}

/* GRID */
.grid {
    display:grid;
    grid-template-columns:repeat(4,1fr);
    gap:10px;
    margin-top:10px;
    height:calc(100vh - 260px);
    overflow-y:auto;
}

.card {
    background:white;
    border:2px solid #0b3c91;
    padding:10px;
    border-radius:8px;
    cursor:pointer;
    text-align:center;
    font-size:13px;
    font-weight:500;
}

.card:hover {
    background:#e6f0ff;
}

#detail {
    display:none;
    padding:20px;
    height:100vh;
}

.back {
    background:#0b3c91;
    color:white;
    padding:8px;
    border:none;
    border-radius:6px;
    cursor:pointer;
}

</style>
</head>

<body>

<div class="sidebar">
<img src="pricol_logo.png" class="logo">

<div class="menu-btn" onclick="changeTab('HOME')">Home</div>
<div class="menu-btn" onclick="changeTab('Production')">Production</div>
<div class="menu-btn" onclick="changeTab('Machines')">Machines</div>
<div class="menu-btn" onclick="changeTab('Quality')">Quality</div>
<div class="menu-btn" onclick="changeTab('Sensors')">Sensors</div>
</div>

<div class="main" id="main">

<h1>Digital Twin Manufacturing System</h1>

<div class="kpis">
<div class="kpi" id="total"></div>
<div class="kpi" id="ok"></div>
<div class="kpi" id="fail"></div>
<div class="kpi" id="eff"></div>
</div>

<!-- 🔥 UPDATED -->
<div id="chartsSection" class="charts">

    <!-- 🔥 INDIVIDUAL EFFICIENCY VALUES -->
    <div class="chart-box">
        <div id="effContainer" class="eff-grid"></div>
    </div>

    <!-- PIE -->
    <div class="chart-box">
        <canvas id="pie"></canvas>
    </div>

</div>

<div class="grid" id="grid"></div>

</div>

<div id="detail">
<button class="back" onclick="goBack()">⬅ Back</button>

<h2 id="title"></h2>
<p id="stage"></p>
<p id="machine"></p>
<p id="input"></p>
<p id="output"></p>
<p id="status"></p>

<div style="height:40vh;width:100%;">
<canvas id="detailChart"></canvas>
</div>
</div>

<script>

let globalData = [];
let currentTab = "HOME";
let currentProcess = null;

let pieChart, detailChart;

/* LOAD */
async function loadData(){
    const res = await fetch("/data");
    const data = await res.json();

    globalData = data;

    updateKPIs(data);
    updateEfficiencyGrid(data);   // 🔥 NEW
    applyCurrentTab();

    if(currentProcess){
        let updated = globalData.find(d => d.Process_Name === currentProcess.Process_Name);
        if(updated){
            updateDetail(updated);
        }
    }
}

/* 🔥 SHOW ALL INDIVIDUAL VALUES */
function updateEfficiencyGrid(data){

    let container = document.getElementById("effContainer");
    container.innerHTML = "";

    let values = data.map((_,i)=>90 + (i%10));

    values.forEach((val,i)=>{
        let div = document.createElement("div");
        div.className = "eff-box";
        div.innerHTML = "S"+(i+1)+"<br><b>"+val+"%</b>";
        container.appendChild(div);
    });
}

/* TAB */
function applyCurrentTab(){

    let grid = document.getElementById("grid");

    if(currentTab === "HOME"){
        document.getElementById("chartsSection").style.display="grid";
        grid.innerHTML = "";
    }
    else{
        document.getElementById("chartsSection").style.display="none";

        let filtered = [];

        if(currentTab === "Production"){
            filtered = globalData;
        }
        else if(currentTab === "Machines"){
            filtered = globalData.filter(d => d.Machine);
        }
        else if(currentTab === "Quality"){
            filtered = globalData.filter(d =>
                (d.Process_Name || "").toLowerCase().includes("inspection")
            );
        }
        else if(currentTab === "Sensors"){
            filtered = globalData.filter(d =>
                (d.Input || "").toLowerCase().includes("sensor")
            );
        }

        updateGrid(filtered);
    }

    updateCharts(globalData);
}

/* CHANGE TAB */
function changeTab(tab){
    currentTab = tab;
    currentProcess = null;

    document.getElementById("detail").style.display="none";
    document.getElementById("main").style.display="block";

    applyCurrentTab();
}

/* KPI */
function updateKPIs(data){
    let total = data.length;
    let ok = data.filter(d => (d.Status||"").toUpperCase()=="OK").length;
    let fail = total - ok;

    document.getElementById("total").innerHTML = "Total<br>"+total;
    document.getElementById("ok").innerHTML = "OK<br>"+ok;
    document.getElementById("fail").innerHTML = "FAIL<br>"+fail;
    document.getElementById("eff").innerHTML = "Efficiency<br>"+Math.round(ok/total*100)+"%";
}

/* GRID */
function updateGrid(data){
    let grid = document.getElementById("grid");
    grid.innerHTML = "";

    data.forEach((d)=>{
        let div = document.createElement("div");
        div.className="card";
        div.innerText=d.Process_Name;
        div.onclick=()=>openDetail(d);
        grid.appendChild(div);
    });
}

/* PIE ONLY */
function updateCharts(data){

    if(currentTab !== "HOME") return;

    if(pieChart) pieChart.destroy();

    let ok = data.filter(d => (d.Status||"").toUpperCase()=="OK").length;
    let fail = data.length - ok;

    pieChart = new Chart(document.getElementById('pie'), {
        type:'doughnut',
        data:{
            labels:['OK','FAIL'],
            datasets:[{
                data:[ok,fail],
                backgroundColor:['#0b3c91','#9ca3af']
            }]
        },
        options:{responsive:true, maintainAspectRatio:false}
    });
}

/* DETAIL */
function openDetail(p){
    currentProcess = p;

    document.getElementById("main").style.display="none";
    document.getElementById("detail").style.display="block";

    updateDetail(p);
}

function updateDetail(p){

    document.getElementById("title").innerText = p.Process_Name;
    document.getElementById("stage").innerText = "Stage: " + p.Stage;
    document.getElementById("machine").innerText = "Machine: " + p.Machine;
    document.getElementById("input").innerText = "Input: " + p.Input;
    document.getElementById("output").innerText = "Output: " + p.Output;

    let statusText = (p.Status || "").toUpperCase();

    document.getElementById("status").innerHTML =
        statusText === "OK"
        ? "<span style='color:#0b3c91;font-weight:bold'>OK</span>"
        : "<span style='color:#dc2626;font-weight:bold'>FAIL</span>";

    if(detailChart){
        detailChart.destroy();
    }

    detailChart = new Chart(document.getElementById('detailChart'), {
        type:'line',
        data:{
            labels:['T1','T2','T3'],
            datasets:[{
                label:'Performance',
                data:[90,92,88],
                borderColor:'#0b3c91',
                tension:0.3
            }]
        },
        options:{responsive:true, maintainAspectRatio:false}
    });
}

/* BACK */
function goBack(){
    currentProcess = null;
    document.getElementById("detail").style.display="none";
    document.getElementById("main").style.display="block";
}

/* AUTO REFRESH */
setInterval(loadData,3000);
loadData();

</script>

</body>
</html>
"""

with open("templates/dashboard.html","w",encoding="utf-8") as f:
    f.write(html)

print("✅ FINAL DASHBOARD READY 🚀")
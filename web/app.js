const $ = id => document.getElementById(id);
const config = window.IRIS_CONFIG || {apiBase: '', local: false};
let chart;
let busy = false;
if (config.local) $('environment').textContent = 'Local demonstration';
function render(rows) {
  if (!Array.isArray(rows)) throw new Error('The server returned an unexpected response.');
  const body = $('results');
  body.replaceChildren();
  if (!rows.length) {
    const row = body.insertRow(); const cell = row.insertCell(); cell.colSpan = 6;
    cell.textContent = 'No predictions yet. Upload a valid JSON file to get started.';
  }
  rows.forEach(item => {
    const row = body.insertRow();
    [item.fileName, item.prediction, `${(item.confidence * 100).toFixed(1)}%`,
      `${Number(item.durationMs).toFixed(2)} ms`, item.modelVersion,
      new Date(item.timestamp).toLocaleString()].forEach(value => { row.insertCell().textContent = value; });
  });
  $('count').textContent = rows.length;
  $('latency').textContent = rows.length ? `${(rows.reduce((s,r)=>s+Number(r.durationMs),0)/rows.length).toFixed(2)} ms` : '—';
  const labels = ['setosa','versicolor','virginica'];
  const values = labels.map(label => rows.filter(r=>r.prediction===label).length);
  $('chart-summary').textContent = labels.map((label,i)=>`${label}: ${values[i]}`).join(', ');
  if (typeof Chart !== 'undefined') {
    if (chart) {chart.data.datasets[0].data = values; chart.update();}
    else chart = new Chart($('chart'), {type:'bar',data:{labels,datasets:[{data:values,backgroundColor:['#22634b','#9c733b','#799075'],borderRadius:3}]},options:{responsive:true,maintainAspectRatio:false,animation:false,plugins:{legend:{display:false}},scales:{y:{beginAtZero:true,ticks:{precision:0},grid:{color:'#dce1d5'}},x:{grid:{display:false}}}}});
  } else {
    $('chart-summary').classList.remove('sr-only');
  }
}
async function refresh() {
  if (busy) return;
  busy = true; $('refresh').disabled = true; $('status').classList.remove('error');
  try {
    const response = await fetch(`${config.apiBase.replace(/\/$/,'')}/api/recent`, {cache:'no-store',signal:AbortSignal.timeout(15000)});
    if (!response.ok) throw new Error(`Results service returned HTTP ${response.status}.`);
    render(await response.json());
    $('status').textContent = config.local ? 'Local demonstration — results generated on this computer.' : 'Connected · Results are up to date';
    $('updated').textContent = `Updated ${new Date().toLocaleTimeString()}`;
  } catch(error) {
    $('status').textContent = `${error.message} Check the endpoint and try Refresh results.`;
    $('status').classList.add('error');
    if ($('updated').textContent === 'No results loaded') {
      $('results').replaceChildren(); const cell=$('results').insertRow().insertCell();
      cell.colSpan=6; cell.textContent='Results unavailable. No predictions have been loaded.';
    } else $('updated').textContent = 'Showing last loaded results · connection lost';
  } finally {busy=false; $('refresh').disabled=false;}
}
$('refresh').addEventListener('click',refresh);
refresh(); setInterval(refresh,30000);

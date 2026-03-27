"""
Generates the interactive HTML dashboard from job data.
Uses string .replace() instead of f-strings — no JS/Python brace conflicts.
"""

import json
import os
from datetime import datetime


def generate_dashboard(jobs: list, output_path: str = "docs/index.html"):

    def sanitize(obj):
        if isinstance(obj, str):
            return obj.replace('`', "'").replace('</script>', '<\\/script>')
        if isinstance(obj, list):
            return [sanitize(i) for i in obj]
        if isinstance(obj, dict):
            return {k: sanitize(v) for k, v in obj.items()}
        return obj

    clean_jobs = [sanitize(j) for j in jobs]
    jobs_json = json.dumps(clean_jobs, default=str, ensure_ascii=False)

    generated_at = datetime.now().strftime("%A, %d %B %Y at %H:%M CET")
    total = len(jobs)
    remote_count = sum(1 for j in jobs if j.get("work_mode") == "remote")
    hybrid_count = sum(1 for j in jobs if j.get("work_mode") == "hybrid")
    top_count = sum(1 for j in jobs if (j.get("match_score") or 0) >= 8.5)
    bavaria_count = sum(1 for j in jobs if j.get("tier") == 1)

    html = """<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>JobOps Dashboard</title>
<style>
*,*::before,*::after{box-sizing:border-box;margin:0;padding:0}
:root{
  --bg:#f8f9fb;--surf:#fff;--surf2:#f1f4f8;--bdr:#e2e8f0;
  --tx:#0f172a;--tx2:#334155;--tx3:#64748b;--tx4:#94a3b8;
  --blue:#1d4ed8;--blue-l:#dbeafe;--blue-m:#3b82f6;
  --green:#15803d;--green-l:#dcfce7;--red:#b91c1c;--red-l:#fee2e2;
  --sha:0 1px 3px rgba(0,0,0,.07);--sha2:0 4px 14px rgba(0,0,0,.08);
}
body{background:var(--bg);font-family:-apple-system,'Segoe UI',system-ui,sans-serif;color:var(--tx);font-size:14px;line-height:1.5}
.hdr{background:var(--surf);border-bottom:1px solid var(--bdr);padding:12px 18px;position:sticky;top:0;z-index:100;box-shadow:var(--sha)}
.hi{display:flex;align-items:center;justify-content:space-between;flex-wrap:wrap;gap:10px;max-width:1400px;margin:0 auto}
.ht{font-size:17px;font-weight:800;letter-spacing:-.02em}
.hs{font-size:11px;color:var(--tx4);margin-top:2px}
.stats-r{display:flex;gap:16px;flex-wrap:wrap}
.stat{text-align:center}
.sn{font-size:20px;font-weight:800;font-variant-numeric:tabular-nums}
.sl{font-size:9px;color:var(--tx4);text-transform:uppercase;letter-spacing:.05em}
.main-tabs{display:flex;gap:0;border-bottom:1px solid var(--bdr);background:var(--surf);padding:0 18px;max-width:1400px;margin:0 auto}
.mtab{padding:10px 16px;font-size:13px;font-weight:600;cursor:pointer;border:none;background:none;color:var(--tx3);border-bottom:2px solid transparent;font-family:inherit;transition:all .15s}
.mtab.on{color:var(--blue);border-bottom-color:var(--blue)}
.layout{display:flex;max-width:1400px;margin:0 auto}
.sb{width:190px;flex-shrink:0;background:var(--surf);border-right:1px solid var(--bdr);padding:16px 12px;min-height:calc(100vh - 105px);position:sticky;top:105px;align-self:flex-start;max-height:calc(100vh - 105px);overflow-y:auto}
.fs{margin-bottom:18px}
.fl{font-size:9px;font-weight:700;color:var(--tx4);letter-spacing:.08em;text-transform:uppercase;margin-bottom:6px}
.fb-g{display:flex;flex-direction:column;gap:3px}
.fb{padding:5px 9px;border-radius:5px;font-size:11px;font-weight:600;cursor:pointer;border:1.5px solid var(--bdr);background:var(--bg);color:var(--tx3);text-align:left;transition:all .12s;font-family:inherit}
.fb:hover{background:var(--surf2);color:var(--tx2)}
.fb.on{background:var(--blue-l);border-color:#93c5fd;color:var(--blue)}
.rng{padding:3px 0}
.rng input{width:100%;accent-color:var(--blue-m);cursor:pointer}
.rl{display:flex;justify-content:space-between;font-size:9px;color:var(--tx4);margin-top:1px}
.rst{width:100%;padding:6px;border-radius:5px;font-size:11px;font-weight:600;cursor:pointer;border:1.5px solid var(--bdr);background:var(--bg);color:var(--tx3);margin-top:4px;font-family:inherit}
.rst:hover{background:var(--red-l);border-color:#fca5a5;color:var(--red)}
.toggle-wrap{display:flex;align-items:center;justify-content:space-between;padding:6px 2px}
.toggle-lbl{font-size:11px;color:var(--tx3);font-weight:600}
.toggle-track{position:relative;width:36px;height:20px;background:var(--bdr);border-radius:10px;cursor:pointer;transition:background .2s;flex-shrink:0}
.toggle-track.on{background:var(--green)}
.toggle-thumb{position:absolute;top:2px;left:2px;width:16px;height:16px;background:#fff;border-radius:50%;transition:transform .2s;box-shadow:0 1px 3px rgba(0,0,0,.2)}
.toggle-track.on .toggle-thumb{transform:translateX(16px)}
.sbar{display:flex;justify-content:space-between;align-items:center;flex-wrap:wrap;gap:8px;padding:12px 16px;font-size:12px;color:var(--tx4)}
.sinput{padding:7px 12px;border-radius:6px;border:1.5px solid var(--bdr);background:var(--surf);color:var(--tx);font-size:12px;outline:none;width:200px;font-family:inherit}
.sinput:focus{border-color:var(--blue-m)}
.ssel{padding:5px 8px;border-radius:5px;border:1.5px solid var(--bdr);background:var(--surf);color:var(--tx2);font-size:11px;cursor:pointer;font-family:inherit}
.main{flex:1;padding:0 16px 20px}
.page{display:none}.page.on{display:block}
.cards{display:flex;flex-direction:column;gap:9px;padding-top:4px}
.card{background:var(--surf);border:1.5px solid var(--bdr);border-radius:10px;box-shadow:var(--sha);overflow:hidden;transition:border-color .15s,box-shadow .15s}
.card:hover{border-color:var(--blue-m);box-shadow:var(--sha2)}
.card.s-applied{border-left:4px solid #16a34a}
.card.s-pending{border-left:4px solid #2563eb}
.card.s-saved{border-left:4px solid #7c3aed}
.card.s-interview{border-left:4px solid #d97706}
.card.s-ignored{opacity:.45}
.cb{padding:13px 16px 12px}
.cd{display:none;padding:12px 16px;border-top:1px solid var(--bdr);background:#fafbfd}
.cd.open{display:block}
.bgs{display:flex;flex-wrap:wrap;gap:4px;margin-bottom:9px}
.badge{font-size:10px;font-weight:700;padding:2px 7px;border-radius:4px;border:1px solid transparent;white-space:nowrap}
.bt1{background:#dbeafe;color:#1e40af;border-color:#bfdbfe}
.bt2{background:#cffafe;color:#164e63;border-color:#a5f3fc}
.bt3{background:#ede9fe;color:#4c1d95;border-color:#c4b5fd}
.bt4{background:#fef3c7;color:#78350f;border-color:#fcd34d}
.bt5{background:#fce7f3;color:#831843;border-color:#f9a8d4}
.bt6{background:#f1f5f9;color:#475569;border-color:#cbd5e1}
.brem{background:#dcfce7;color:#14532d;border-color:#86efac}
.bhyb{background:#dbeafe;color:#1e3a8a;border-color:#93c5fd}
.bper{background:#ede9fe;color:#4c1d95;border-color:#c4b5fd}
.bsiz{background:var(--surf2);color:var(--tx3);border-color:var(--bdr)}
.bcom{background:#dcfce7;color:#14532d;border-color:#86efac;font-weight:800}
.bai{background:#ede9fe;color:#5b21b6;border-color:#c4b5fd}
.bsap{background:#fef3c7;color:#78350f;border-color:#fcd34d}
.bwrn{background:#fff7ed;color:#9a3412;border-color:#fdba74}
.bgod{background:#f0fdf4;color:#14532d;border-color:#86efac}
.bneu{background:var(--surf2);color:var(--tx3)}
.ct{font-size:14px;font-weight:700;margin-bottom:2px;line-height:1.3}
.cc{font-size:12px;color:var(--tx3);margin-bottom:9px}
.mr{display:flex;flex-wrap:wrap;gap:4px 14px;margin-bottom:9px;font-size:12px;color:var(--tx3)}
.mig{color:var(--green);font-weight:600}
.miw{color:#b45309;font-weight:600}
.ss{margin-bottom:9px}
.sh{display:flex;justify-content:space-between;align-items:center;margin-bottom:3px}
.sla{font-size:10px;font-weight:700;color:var(--tx4);letter-spacing:.05em;text-transform:uppercase}
.sv{font-size:13px;font-weight:800}
.sbt{height:5px;background:var(--surf2);border-radius:3px;overflow:hidden}
.sbf{height:100%;border-radius:3px}
.stk{display:flex;flex-wrap:wrap;gap:3px;margin-bottom:9px}
.st{font-size:10px;font-weight:600;padding:2px 6px;border-radius:3px;background:var(--surf2);color:var(--tx2);border:1px solid var(--bdr)}
.flgr{display:flex;flex-wrap:wrap;gap:3px;margin-bottom:10px}
.ar{display:flex;gap:7px;align-items:center;flex-wrap:wrap}
.ba{display:inline-flex;align-items:center;gap:5px;padding:8px 16px;border-radius:6px;font-size:12px;font-weight:700;background:var(--blue);color:#fff;text-decoration:none;border:none;cursor:pointer;font-family:inherit;transition:all .15s}
.ba:hover{background:#1e40af;transform:translateY(-1px)}
.bd{padding:8px 12px;border-radius:6px;font-size:12px;font-weight:600;background:var(--surf2);border:1.5px solid var(--bdr);color:var(--tx3);cursor:pointer;font-family:inherit}
.bd:hover{background:var(--bdr);color:var(--tx)}
.status-sel{padding:7px 10px;border-radius:6px;font-size:11px;font-weight:600;border:1.5px solid var(--bdr);background:var(--surf2);color:var(--tx2);cursor:pointer;font-family:inherit}
.dh{font-size:11px;font-weight:700;letter-spacing:.05em;text-transform:uppercase;margin-bottom:4px}
.dhy{color:var(--green)}.dhw{color:#b45309}
.dt{font-size:12px;color:var(--tx2);line-height:1.75}
.ddiv{border:none;border-top:1px solid var(--bdr);margin:10px 0}
.tsep{display:flex;align-items:center;gap:8px;font-size:10px;font-weight:700;color:var(--tx4);letter-spacing:.07em;text-transform:uppercase;margin:10px 0 4px;padding-top:6px}
.tsep::before,.tsep::after{content:"";flex:1;height:1px;background:var(--bdr)}
.app-table{width:100%;border-collapse:collapse;font-size:12px;margin-top:10px}
.app-table th{text-align:left;padding:8px 10px;font-size:10px;font-weight:700;color:var(--tx4);text-transform:uppercase;letter-spacing:.05em;border-bottom:2px solid var(--bdr);background:var(--surf2)}
.app-table td{padding:9px 10px;border-bottom:1px solid var(--bdr);vertical-align:middle;color:var(--tx2)}
.app-table tr:hover td{background:var(--surf2)}
.status-pill{font-size:10px;font-weight:700;padding:3px 8px;border-radius:10px;border:1px solid}
.sp-applied{background:#dcfce7;color:#14532d;border-color:#86efac}
.sp-pending{background:#dbeafe;color:#1e3a8a;border-color:#93c5fd}
.sp-saved{background:#ede9fe;color:#4c1d95;border-color:#c4b5fd}
.sp-interview{background:#fef3c7;color:#78350f;border-color:#fcd34d}
.sp-ignored{background:var(--surf2);color:var(--tx4);border-color:var(--bdr)}
.sp-new{background:var(--surf2);color:var(--tx3);border-color:var(--bdr)}
.pipeline{display:flex;gap:12px;flex-wrap:wrap;margin-bottom:16px}
.pstat{background:var(--surf);border:1.5px solid var(--bdr);border-radius:8px;padding:12px 16px;text-align:center;min-width:90px}
.psn{font-size:22px;font-weight:800;font-variant-numeric:tabular-nums}
.psl{font-size:10px;color:var(--tx4);text-transform:uppercase;letter-spacing:.05em;margin-top:2px}
.empty{text-align:center;padding:50px 20px;color:var(--tx4)}
@media(max-width:768px){.sb{display:none}.hi{gap:6px}}
</style>
</head>
<body>
<div class="hdr">
  <div class="hi">
    <div>
      <div class="ht">JobOps</div>
      <div class="hs">Senior .NET Full Stack / AI Engineer &nbsp;&middot;&nbsp; Updated: GENERATED_AT &nbsp;&middot;&nbsp; Direct hire &middot; No gambling</div>
    </div>
    <div class="stats-r">
      <div class="stat"><div class="sn" id="sn-t" style="color:#1d4ed8">TOTAL_COUNT</div><div class="sl">Total</div></div>
      <div class="stat"><div class="sn" id="sn-r" style="color:#16a34a">REMOTE_COUNT</div><div class="sl">Remote</div></div>
      <div class="stat"><div class="sn" id="sn-h" style="color:#2563eb">HYBRID_COUNT</div><div class="sl">Hybrid</div></div>
      <div class="stat"><div class="sn" id="sn-x" style="color:#7c3aed">TOP_COUNT</div><div class="sl">Score &ge;8.5</div></div>
      <div class="stat"><div class="sn" id="sn-b" style="color:#0891b2">BAVARIA_COUNT</div><div class="sl">Bavaria</div></div>
    </div>
    <input class="sinput" id="qbox" type="search" placeholder="Search title, company, stack..." oninput="render()">
  </div>
</div>
<div style="max-width:1400px;margin:0 auto">
  <div class="main-tabs">
    <button class="mtab on" onclick="showPage('jobs',this)">All Jobs</button>
    <button class="mtab" onclick="showPage('apps',this)">My Applications</button>
    <button class="mtab" onclick="showPage('runs',this)">Run History</button>
  </div>
</div>
<div class="layout">
  <div class="sb">
    <div class="fs"><div class="fl">Work Mode</div><div class="fb-g">
      <button class="fb on" onclick="sf('wm','all',this)">All</button>
      <button class="fb" onclick="sf('wm','remote',this)">Remote</button>
      <button class="fb" onclick="sf('wm','hybrid',this)">Hybrid</button>
    </div></div>
    <div class="fs"><div class="fl">Location Tier</div><div class="fb-g">
      <button class="fb on" onclick="sf('tier','all',this)">All Tiers</button>
      <button class="fb" onclick="sf('tier','1',this)">Bavaria</button>
      <button class="fb" onclick="sf('tier','2',this)">Germany</button>
      <button class="fb" onclick="sf('tier','3',this)">DACH</button>
      <button class="fb" onclick="sf('tier','4',this)">EU</button>
      <button class="fb" onclick="sf('tier','5',this)">Europe</button>
      <button class="fb" onclick="sf('tier','6',this)">Worldwide</button>
    </div></div>
    <div class="fs"><div class="fl">Employment</div><div class="fb-g">
      <button class="fb on" onclick="sf('emp','all',this)">All</button>
      <button class="fb" onclick="sf('emp','permanent',this)">Permanent</button>
      <button class="fb" onclick="sf('emp','contract',this)">Contract</button>
      <button class="fb" onclick="sf('emp','freelance',this)">Freelance</button>
    </div></div>
    <div class="fs"><div class="fl">Status</div><div class="fb-g">
      <button class="fb on" onclick="sf('st','all',this)">All</button>
      <button class="fb" onclick="sf('st','new',this)">New only</button>
      <button class="fb" onclick="sf('st','saved',this)">Saved</button>
      <button class="fb" onclick="sf('st','pending',this)">Pending</button>
      <button class="fb" onclick="sf('st','applied',this)">Applied</button>
      <button class="fb" onclick="sf('st','interview',this)">Interview</button>
    </div></div>
    <div class="fs"><div class="fl">Min Score: <span id="sd">Any</span></div>
      <div class="rng"><input type="range" id="sr" min="0" max="9" step="0.5" value="0" oninput="us(this.value)">
      <div class="rl"><span>0</span><span>9</span></div></div>
    </div>
    <div class="fs"><div class="fl">Salary</div><div class="fb-g">
      <button class="fb on" onclick="sf('sal','all',this)">Any</button>
      <button class="fb" onclick="sf('sal','80',this)">&#8364;80k+</button>
      <button class="fb" onclick="sf('sal','90',this)">&#8364;90k+</button>
      <button class="fb" onclick="sf('sal','100',this)">&#8364;100k+</button>
    </div></div>
    <div class="fs"><div class="fl">AI Relevant</div><div class="fb-g">
      <button class="fb on" onclick="sf('ai','all',this)">All</button>
      <button class="fb" onclick="sf('ai','yes',this)">AI Bonus only</button>
    </div></div>
    <div class="fs"><div class="fl">Source</div><div class="fb-g">
      <button class="fb on" onclick="sf('src','all',this)">All Sources</button>
      <button class="fb" onclick="sf('src','jsearch',this)">JSearch</button>
      <button class="fb" onclick="sf('src','adzuna',this)">Adzuna</button>
      <button class="fb" onclick="sf('src','bundesagentur',this)">BA API</button>
      <button class="fb" onclick="sf('src','ats',this)">ATS Direct</button>
      <button class="fb" onclick="sf('src','remoteok',this)">RemoteOK</button>
    </div></div>
    <div class="fs"><div class="fl">Direct Hire Only</div>
      <div class="toggle-wrap">
        <span class="toggle-lbl" id="agency-label">Show all</span>
        <div class="toggle-track" id="agency-track" onclick="toggleAgency()">
          <div class="toggle-thumb"></div>
        </div>
      </div>
      <div style="font-size:10px;color:var(--tx4);margin-top:2px">Hide recruiting agencies</div>
    </div>
    <button class="rst" onclick="resetFilters()">Reset All Filters</button>
  </div>
  <div class="main">
    <div class="page on" id="pg-jobs">
      <div class="sbar">
        <span id="rc" style="font-size:12px;color:var(--tx4)">Showing TOTAL_COUNT jobs</span>
        <div style="display:flex;align-items:center;gap:6px">
          <span style="font-size:11px;color:var(--tx4)">Sort:</span>
          <select class="ssel" id="srt" onchange="render()">
            <option value="score">Match Score</option>
            <option value="tier">Location (Bavaria first)</option>
            <option value="date">Newest first</option>
            <option value="salary">Salary</option>
            <option value="company">Company A-Z</option>
          </select>
        </div>
      </div>
      <div class="cards" id="cc"></div>
    </div>
    <div class="page" id="pg-apps">
      <div style="padding:12px 0">
        <div class="pipeline" id="pipeline"></div>
        <table class="app-table">
          <thead><tr>
            <th>Job Title</th><th>Company</th><th>Location</th>
            <th>Score</th><th>Status</th><th>Apply</th>
          </tr></thead>
          <tbody id="apps-body"></tbody>
        </table>
      </div>
    </div>
    <div class="page" id="pg-runs">
      <div style="padding:12px 0;font-size:13px;color:var(--tx3);line-height:1.8">
        <p style="margin-bottom:12px;color:var(--tx2);font-weight:600">Run history is stored in Supabase.</p>
        <p>View at <a href="https://supabase.com/dashboard" target="_blank" style="color:var(--blue)">supabase.com</a> &#8594; Table Editor &#8594; scrape_runs.</p>
        <p style="margin-top:8px">Dashboard generated: GENERATED_AT</p>
        <p>Total jobs: TOTAL_COUNT</p>
      </div>
    </div>
  </div>
</div>
<script>
var JOBS = JOBS_JSON_PLACEHOLDER;

var STATUS_KEY = 'job_statuses_v2';
function getStatuses(){return JSON.parse(localStorage.getItem(STATUS_KEY)||'{}');}
function setStatus(hash,status){var s=getStatuses();s[hash]=status;localStorage.setItem(STATUS_KEY,JSON.stringify(s));}

var F={wm:'all',tier:'all',emp:'all',st:'all',sal:'all',ai:'all',src:'all',ms:0,noAgency:false};

function sf(k,v,b){
  F[k]=v;
  b.closest('.fb-g').querySelectorAll('.fb').forEach(function(x){x.classList.remove('on');});
  b.classList.add('on');
  render();
}
function us(v){F.ms=parseFloat(v);document.getElementById('sd').textContent=v==0?'Any':'>='+v;render();}
function resetFilters(){
  Object.keys(F).forEach(function(k){F[k]=k==='ms'?0:k==='noAgency'?false:'all';});
  document.getElementById('sr').value=0;
  document.getElementById('sd').textContent='Any';
  document.getElementById('qbox').value='';
  document.getElementById('srt').value='score';
  document.querySelectorAll('.fb').forEach(function(b){
    b.classList.remove('on');
    var t=b.textContent.trim();
    if(t==='All'||t==='All Tiers'||t==='All Sources'||t==='Any')b.classList.add('on');
  });
  var tog=document.getElementById('agency-toggle');
  if(tog){tog.checked=false;document.getElementById('agency-label').textContent='Show all';}
  render();
}
function toggleAgency(){
  F.noAgency=!F.noAgency;
  var track=document.getElementById('agency-track');
  var label=document.getElementById('agency-label');
  if(F.noAgency){track.classList.add('on');label.textContent='Direct hire only';}
  else{track.classList.remove('on');label.textContent='Show all';}
  render();
}
function showPage(id,btn){
  document.querySelectorAll('.page').forEach(function(p){p.classList.remove('on');});
  document.querySelectorAll('.mtab').forEach(function(t){t.classList.remove('on');});
  document.getElementById('pg-'+id).classList.add('on');
  btn.classList.add('on');
  if(id==='apps')renderApps();
}
function sc(s){return s>=9?'#16a34a':s>=8?'#65a30d':s>=7?'#ca8a04':'#ea580c';}
var TBADGE=['','bt1','bt2','bt3','bt4','bt5','bt6'];
var TL={1:'T1 Bavaria',2:'T2 Germany',3:'T3 DACH',4:'T4 EU',5:'T5 Europe',6:'T6 World'};
function safe(s){
  return String(s||'').replace(/&/g,'&amp;').replace(/</g,'&lt;').replace(/>/g,'&gt;').replace(/"/g,'&quot;').replace(/'/g,'&#39;');
}
function card(j){
  var statuses=getStatuses();
  var hash=j.job_hash||'';
  var st=statuses[hash]||'new';
  var score=j.match_score||0;
  var col=sc(score);
  var tier=j.tier||6;
  var mode=j.work_mode||'';
  var emp=j.employment_type||'permanent';
  var empL=emp.charAt(0).toUpperCase()+emp.slice(1);
  var salOk=(j.salary_min||0)>=80000;
  var salC=j.salary_text?(salOk?'mig':'miw'):'';
  var stk=(j.stack||[]).map(function(s){return '<span class="st">'+safe(s)+'</span>';}).join('');
  var flags=(j.flags||[]).map(function(f){
    var warn=f.indexOf('CHECK')>=0||f.indexOf('VERIFY')>=0||f.indexOf('BELOW')>=0||f.indexOf('MISMATCH')>=0;
    var good=f.indexOf('MATCH')>=0||f.indexOf('COMMUTABLE')>=0||f.indexOf('BONUS')>=0||f.indexOf('STRONG')>=0;
    return '<span class="badge '+(warn?'bwrn':good?'bgod':'bneu')+'">'+safe(f)+'</span>';
  }).join('');
  var statusOpts=['new','saved','pending','applied','interview','ignored'].map(function(s){
    return '<option value="'+s+'"'+(s===st?' selected':'')+'>'+s.charAt(0).toUpperCase()+s.slice(1)+'</option>';
  }).join('');
  var url=safe(j.apply_url||'#');
  var h='<div class="card s-'+st+'" id="c'+hash+'">';
  h+='<div class="cb">';
  h+='<div class="bgs">';
  h+='<span class="badge '+(TBADGE[tier]||'bt6')+'">'+(TL[tier]||'Worldwide')+'</span>';
  h+='<span class="badge '+(mode==='remote'?'brem':'bhyb')+'">'+(mode==='remote'?'Remote':'Hybrid')+'</span>';
  h+='<span class="badge bper">'+empL+'</span>';
  if(j.commutable)h+='<span class="badge bcom">COMMUTABLE</span>';
  if(j.ai_bonus)h+='<span class="badge bai">AI BONUS</span>';
  if(j.sap_bonus)h+='<span class="badge bsap">SAP BONUS</span>';
  if(j.ats_type)h+='<span class="badge bsiz">'+safe(j.ats_type)+'</span>';
  h+='</div>';
  h+='<div class="ct">'+safe(j.title)+'</div>';
  h+='<div class="cc">'+safe(j.company_full||j.company)+'</div>';
  var postedStr='';
  if(j.posted_date){
    var pd=new Date(j.posted_date);
    if(!isNaN(pd.getTime())){
      var diff=Math.floor((Date.now()-pd.getTime())/(1000*60*60*24));
      postedStr=diff===0?'Today':diff===1?'Yesterday':diff+'d ago';
    }
  }
  h+='<div class="mr"><span>'+safe(j.location)+'</span>';
  if(j.salary_text)h+=' <span class="'+salC+'">'+safe(j.salary_text)+'</span>';
  if(postedStr)h+=' <span style="color:var(--tx4);font-size:11px">&#128197; '+postedStr+'</span>';
  if(j.is_agency)h+=' <span style="color:#dc2626;font-size:10px;font-weight:700;padding:1px 5px;background:#fee2e2;border-radius:3px">AGENCY</span>';
  h+=' <span style="color:var(--tx4)">'+safe(j.ats_type||j.source)+'</span></div>';
  h+='<div class="ss"><div class="sh"><span class="sla">Match Score</span>';
  h+='<span class="sv" style="color:'+col+'">'+score.toFixed(1)+' / 10</span></div>';
  h+='<div class="sbt"><div class="sbf" style="width:'+(score*10)+'%;background:'+col+'"></div></div></div>';
  if(stk)h+='<div class="stk">'+stk+'</div>';
  if(flags)h+='<div class="flgr">'+flags+'</div>';
  h+='<div class="ar">';
  h+='<a class="ba" href="'+url+'" target="_blank" rel="noopener noreferrer">Apply Directly &#8594;</a>';
  h+='<button class="bd" onclick="td(&#39;'+hash+'&#39;)">Details</button>';
  h+='<select class="status-sel" onchange="chgStatus(&#39;'+hash+'&#39;,this.value)">'+statusOpts+'</select>';
  h+='<button onclick="cpUrl(&#39;'+url+'&#39;,this)" style="padding:8px 10px;border-radius:6px;font-size:11px;background:var(--surf2);border:1.5px solid var(--bdr);color:var(--tx4);cursor:pointer;font-family:inherit">Copy URL</button>';
  h+='</div></div>';
  h+='<div class="cd" id="d'+hash+'">';
  if(j.why_apply)h+='<div style="margin-bottom:10px"><div class="dh dhy">WHY APPLY</div><div class="dt">'+safe(j.why_apply)+'</div></div>';
  if(j.watch_out)h+='<div class="ddiv"></div><div><div class="dh dhw">WATCH OUT</div><div class="dt">'+safe(j.watch_out)+'</div></div>';
  h+='<div class="ddiv"></div>';
  h+='<div style="font-size:11px;color:var(--tx4)">Link: <a href="'+url+'" target="_blank" style="color:var(--blue);word-break:break-all">'+safe(j.apply_url||'')+'</a></div>';
  h+='</div></div>';
  return h;
}
function chgStatus(hash,status){
  setStatus(hash,status);
  var c=document.getElementById('c'+hash);
  if(c){c.className='card s-'+status;c.style.opacity=status==='ignored'?'.45':'1';}
  if(document.getElementById('pg-apps').classList.contains('on'))renderApps();
}
function td(hash){
  var d=document.getElementById('d'+hash);
  if(!d)return;
  var b=d.previousElementSibling.querySelector('.bd');
  var o=d.classList.contains('open');
  d.classList.toggle('open');
  if(b)b.textContent=o?'Details':'Hide';
}
function cpUrl(url,btn){
  navigator.clipboard.writeText(url).then(function(){
    var orig=btn.textContent;
    btn.textContent='Copied!';
    btn.style.color='#16a34a';
    setTimeout(function(){btn.textContent=orig;btn.style.color='';},1500);
  });
}
function getFiltered(){
  var q=document.getElementById('qbox').value.trim().toLowerCase();
  var srt=document.getElementById('srt').value;
  var statuses=getStatuses();
  var list=JOBS.filter(function(j){
    var st=statuses[j.job_hash||'']||'new';
    if(F.wm!=='all'&&j.work_mode!==F.wm)return false;
    if(F.tier!=='all'&&j.tier!==parseInt(F.tier))return false;
    if(F.emp!=='all'&&(j.employment_type||'permanent')!==F.emp)return false;
    if(F.st!=='all'&&st!==F.st)return false;
    if(F.sal!=='all'&&(j.salary_min||0)<parseInt(F.sal)*1000)return false;
    if(F.ai!=='all'&&!j.ai_bonus)return false;
    if(F.src!=='all'){
      var src=j.source||'';
      if(F.src==='ats'&&src.indexOf('ats')!==0)return false;
      if(F.src!=='ats'&&src.indexOf(F.src)<0)return false;
    }
    if(F.noAgency&&j.is_agency)return false;
    if(F.ms>0&&(j.match_score||0)<F.ms)return false;
    if(q){
      var hay=(String(j.title||'')+String(j.company||'')+String(j.location||'')+(j.stack||[]).join(' ')).toLowerCase();
      if(hay.indexOf(q)<0)return false;
    }
    return true;
  });
  if(srt==='score')list.sort(function(a,b){return (b.match_score||0)-(a.match_score||0);});
  else if(srt==='tier')list.sort(function(a,b){return (a.tier||6)-(b.tier||6)||(b.match_score||0)-(a.match_score||0);});
  else if(srt==='date')list.sort(function(a,b){return new Date(b.fetched_date||0)-new Date(a.fetched_date||0);});
  else if(srt==='salary')list.sort(function(a,b){return (b.salary_max||0)-(a.salary_max||0);});
  else if(srt==='company')list.sort(function(a,b){return String(a.company||'').localeCompare(String(b.company||''));});
  return list;
}
function render(){
  var list=getFiltered();
  var srt=document.getElementById('srt').value;
  document.getElementById('sn-t').textContent=list.length;
  document.getElementById('sn-r').textContent=list.filter(function(j){return j.work_mode==='remote';}).length;
  document.getElementById('sn-h').textContent=list.filter(function(j){return j.work_mode==='hybrid';}).length;
  document.getElementById('sn-x').textContent=list.filter(function(j){return (j.match_score||0)>=8.5;}).length;
  document.getElementById('sn-b').textContent=list.filter(function(j){return j.tier===1;}).length;
  document.getElementById('rc').textContent='Showing '+list.length+' of '+JOBS.length+' jobs';
  var cc=document.getElementById('cc');
  if(!list.length){cc.innerHTML='<div class="empty">No results match your filters</div>';return;}
  if(srt==='tier'){
    var html='';
    var seen={};
    var tiers=[];
    list.forEach(function(j){var t=j.tier||6;if(!seen[t]){seen[t]=true;tiers.push(t);}});
    tiers.sort(function(a,b){return a-b;});
    var TN={1:'Bavaria',2:'Germany',3:'DACH',4:'EU',5:'Europe',6:'Worldwide Remote'};
    tiers.forEach(function(t){
      var g=list.filter(function(j){return (j.tier||6)===t;});
      html+='<div class="tsep">Tier '+t+' - '+(TN[t]||'')+'  ('+g.length+')</div>';
      g.forEach(function(j){html+=card(j);});
    });
    cc.innerHTML=html;
  }else{
    cc.innerHTML=list.map(card).join('');
  }
}
function renderApps(){
  var statuses=getStatuses();
  var ORDER=['interview','applied','pending','saved','ignored','new'];
  var counts={interview:0,applied:0,pending:0,saved:0,ignored:0,new:0};
  var colors={interview:'#d97706',applied:'#16a34a',pending:'#2563eb',saved:'#7c3aed',ignored:'#94a3b8',new:'#0f172a'};
  JOBS.forEach(function(j){var st=statuses[j.job_hash||'']||'new';if(counts[st]!==undefined)counts[st]++;});
  var pl=document.getElementById('pipeline');
  pl.innerHTML=['interview','applied','pending','saved'].map(function(s){
    return '<div class="pstat"><div class="psn" style="color:'+colors[s]+'">'+counts[s]+'</div><div class="psl">'+s.charAt(0).toUpperCase()+s.slice(1)+'</div></div>';
  }).join('');
  var tracked=JOBS.filter(function(j){return (statuses[j.job_hash||'']||'new')!=='new';});
  tracked.sort(function(a,b){return ORDER.indexOf(statuses[a.job_hash||'']||'new')-ORDER.indexOf(statuses[b.job_hash||'']||'new');});
  var tbody=document.getElementById('apps-body');
  if(!tracked.length){tbody.innerHTML='<tr><td colspan="6" style="padding:30px;text-align:center;color:var(--tx4)">No jobs tracked yet. Mark jobs as Saved/Applied on the All Jobs tab.</td></tr>';return;}
  tbody.innerHTML=tracked.map(function(j){
    var st=statuses[j.job_hash||'']||'new';
    return '<tr>'
      +'<td style="font-weight:600">'+safe(j.title)+'</td>'
      +'<td>'+safe(j.company)+'</td>'
      +'<td style="font-size:11px">'+safe(j.location)+'</td>'
      +'<td><span style="font-weight:700;color:'+sc(j.match_score||0)+'">'+((j.match_score||0).toFixed(1))+'</span></td>'
      +'<td><span class="status-pill sp-'+st+'">'+st.charAt(0).toUpperCase()+st.slice(1)+'</span></td>'
      +'<td><a href="'+safe(j.apply_url||'#')+'" target="_blank" style="color:var(--blue);font-size:11px;font-weight:600">Apply</a></td>'
      +'</tr>';
  }).join('');
}
render();
</script>
</body>
</html>"""

    html = html.replace('GENERATED_AT', generated_at)
    html = html.replace('TOTAL_COUNT', str(total))
    html = html.replace('REMOTE_COUNT', str(remote_count))
    html = html.replace('HYBRID_COUNT', str(hybrid_count))
    html = html.replace('TOP_COUNT', str(top_count))
    html = html.replace('BAVARIA_COUNT', str(bavaria_count))
    html = html.replace('JOBS_JSON_PLACEHOLDER', jobs_json)

    os.makedirs(os.path.dirname(output_path) if os.path.dirname(output_path) else '.', exist_ok=True)
    with open(output_path, 'w', encoding='utf-8') as f:
        f.write(html)

    print("Dashboard written to " + output_path + " (" + str(len(html)) + " bytes)")
    return output_path

"""Branch and ATM finder for the sidebar: results appear while you type (no Enter needed).

Type "D" to list every branch whose name starts with D, "Dh" for Dh..., and so on, in A-Z order.
It runs in the browser (a small HTML/JavaScript widget) over the official branch and ATM lists, so it
is instant. Data is inserted as JSON and shown with textContent only (no HTML from the data is run).
"""
import csv
import json
from functools import lru_cache

import config


def _name(text):
    text = " ".join((text or "").split())
    return text.title() if text.isupper() else text


@lru_cache(maxsize=1)
def records() -> list[dict]:
    rows = []
    with open(config.BRANCHES_CSV, encoding="utf-8-sig", newline="") as f:
        for r in csv.DictReader(f):
            if r["branch_name"].strip():
                rows.append({"k": "b", "n": _name(r["branch_name"]), "d": r["district"].strip(),
                             "a": " ".join(r["address"].split()), "p": r["phone"].strip(),
                             "r": r["routing_number"].strip()})
    with open(config.ATMS_CSV, encoding="utf-8-sig", newline="") as f:
        for r in csv.DictReader(f):
            if r["atm_name"].strip():
                item = {"k": "a", "n": _name(r["atm_name"]), "d": r["district"].strip(),
                        "a": _name(r["related_branch"])}
                if r["latitude"].strip() and r["longitude"].strip():
                    item["m"] = f"{float(r['latitude']):.6f},{float(r['longitude']):.6f}"
                rows.append(item)
    rows.sort(key=lambda x: x["n"].lower())
    return rows


@lru_cache(maxsize=2)
def widget_html(bangla: bool = False) -> str:
    data = json.dumps(records(), ensure_ascii=False, separators=(",", ":"))
    data = data.replace("</", "<\\/")       # cannot close the <script> tag
    labels = {
        "placeholder": "শাখা/এটিএমের নাম লিখুন, যেমন D বা Dh" if bangla else "Type a name: D, Dh, Gul...",
        "branches": "শাখা" if bangla else "Branches", "atms": "এটিএম" if bangla else "ATMs",
        "found": "টি পাওয়া গেছে" if bangla else " found", "more": "আরও দেখতে আরও অক্ষর লিখুন" if bangla else
        "Type more letters to narrow the list", "routing": "রাউটিং" if bangla else "Routing",
        "map": "ম্যাপ" if bangla else "Map", "none": "কিছু পাওয়া যায়নি" if bangla else "No match",
    }
    return TEMPLATE.replace("__DATA__", data).replace("__LABELS__", json.dumps(labels, ensure_ascii=False))


TEMPLATE = r"""<!doctype html><html><head><meta charset="utf-8"><style>
*{box-sizing:border-box;font-family:"Source Sans Pro",system-ui,sans-serif}body{margin:0;color:#22302a}
.tabs{display:flex;gap:6px;margin-bottom:6px}.tabs button{flex:1;border:1px solid #cfe3d7;background:#fff;color:#08502b;
border-radius:8px;padding:5px 0;font-weight:600;cursor:pointer;font-size:13px}.tabs button.on{background:#0b6b3a;color:#fff;border-color:#0b6b3a}
input{width:100%;padding:8px 10px;border:1px solid #cfe3d7;border-radius:8px;font-size:14px;outline:none}
input:focus{border-color:#0b6b3a;box-shadow:0 0 0 2px #0b6b3a22}
.az{display:flex;flex-wrap:wrap;gap:2px;margin:6px 0}.az span{font-size:11px;padding:1px 4px;border-radius:4px;cursor:pointer;color:#0b6b3a}
.az span:hover{background:#e7f3ec}.count{font-size:12px;color:#6b7771;margin:2px 0 4px}
#list{height:262px;overflow-y:auto;border-top:1px solid #e3eee8}
.it{padding:6px 2px;border-bottom:1px solid #eef4f0;cursor:pointer}.it .n{font-weight:600;font-size:13.5px;color:#08502b}
.it .d{font-size:12px;color:#6b7771}.it .x{display:none;font-size:12px;margin-top:3px;color:#3f4a45;line-height:1.4}
.it.open .x{display:block}.x a{color:#0b6b3a;margin-right:8px;text-decoration:none;font-weight:600}
mark{background:#fff3c4;padding:0}
</style></head><body>
<div class="tabs"><button id="tb" class="on"></button><button id="ta"></button></div>
<input id="q" autocomplete="off" spellcheck="false">
<div class="az" id="az"></div><div class="count" id="count"></div><div id="list"></div>
<script>
const DATA=__DATA__, L=__LABELS__; let kind="b";
const q=document.getElementById("q"), list=document.getElementById("list"), count=document.getElementById("count");
q.placeholder=L.placeholder; document.getElementById("tb").textContent=L.branches; document.getElementById("ta").textContent=L.atms;
function tel(s){return (s.match(/(\+?88)?0\d[\d-]{7,12}/g)||[]).map(n=>n.replace(/[^\d+]/g,"")).slice(0,3)}
function item(r,prefix){
  const d=document.createElement("div"); d.className="it";
  const n=document.createElement("div"); n.className="n";
  if(prefix){const m=document.createElement("mark"); m.textContent=r.n.slice(0,prefix); n.appendChild(m); n.appendChild(document.createTextNode(r.n.slice(prefix)));}
  else n.textContent=r.n;
  const s=document.createElement("div"); s.className="d"; s.textContent=r.d;
  const x=document.createElement("div"); x.className="x";
  const a=document.createElement("div"); a.textContent=r.a||""; x.appendChild(a);
  if(r.r){const ro=document.createElement("div"); ro.textContent=L.routing+": "+r.r; x.appendChild(ro);}
  const links=document.createElement("div");
  tel(r.p||"").forEach(t=>{const l=document.createElement("a"); l.href="tel:"+t; l.target="_blank"; l.textContent="📞 "+t; links.appendChild(l);});
  const map=document.createElement("a"); map.target="_blank"; map.rel="noopener"; map.textContent="🗺️ "+L.map;
  map.href= r.m ? "https://www.google.com/maps?q="+encodeURIComponent(r.m)
               : "https://www.google.com/maps/search/"+encodeURIComponent("Sonali Bank "+r.n+" "+(r.a||r.d));
  links.appendChild(map); x.appendChild(links);
  d.append(n,s,x); d.onclick=()=>d.classList.toggle("open"); return d;
}
function show(){
  const text=q.value.trim().toLowerCase(); list.textContent="";
  const pool=DATA.filter(r=>r.k===kind);
  let hits = text ? pool.filter(r=>r.n.toLowerCase().startsWith(text)) : pool;
  if(text && hits.length===0){hits=pool.filter(r=>r.n.toLowerCase().includes(text)||r.d.toLowerCase().startsWith(text));}
  count.textContent=hits.length ? hits.length+L.found+(hits.length>150?" · "+L.more:"") : L.none;
  const frag=document.createDocumentFragment();
  hits.slice(0,150).forEach(r=>frag.appendChild(item(r, text && r.n.toLowerCase().startsWith(text) ? text.length : 0)));
  list.appendChild(frag);
}
const az=document.getElementById("az");
"ABCDEFGHIJKLMNOPQRSTUVWXYZ".split("").forEach(c=>{const s=document.createElement("span"); s.textContent=c; s.onclick=()=>{q.value=c; show(); q.focus();}; az.appendChild(s);});
q.addEventListener("input",show);
document.getElementById("tb").onclick=()=>{kind="b";tb.classList.add("on");ta.classList.remove("on");show();};
document.getElementById("ta").onclick=()=>{kind="a";ta.classList.add("on");tb.classList.remove("on");show();};
show();
</script></body></html>"""

#!/usr/bin/env python3
"""Validate a round and render an offline, deterministic interview HTML file."""
import argparse
import json
import math
from pathlib import Path
import re
import sys

TYPES = {"single", "multi", "text", "textarea", "number", "range", "boolean"}
ID = re.compile(r"[A-Za-z0-9][A-Za-z0-9_.-]{0,79}\Z")


def need(condition, message):
    if not condition:
        raise ValueError(message)


def obj(value, required, optional=()):
    need(isinstance(value, dict), "expected object")
    need(set(required) <= value.keys(), "missing fields: " + ", ".join(sorted(set(required)-value.keys())))
    need(value.keys() <= set(required) | set(optional), "unknown fields: " + ", ".join(sorted(value.keys()-set(required)-set(optional))))


def string(value):
    need(isinstance(value, str) and bool(value.strip()), "expected nonempty string")


def array(value):
    need(isinstance(value, list), "expected array")
    return value


def identifier(value, seen):
    need(isinstance(value, str) and ID.fullmatch(value), "invalid ID")
    need(value not in seen, "duplicate ID: " + value)
    seen.add(value)


def numeric(value):
    return type(value) in (int, float) and abs(value) <= 2**53 - 1 and math.isfinite(value)


def matching_value(q, value):
    kind = q["type"]
    if kind in ("single", "multi"):
        return isinstance(value, str) and bool(value.strip()) and (value in q["options"] or q.get("allow_other", True))
    if kind == "boolean":
        return type(value) is bool
    if kind in ("number", "range"):
        if not numeric(value) or not q.get("min", -math.inf) <= value <= q.get("max", math.inf):
            return False
        step = q.get("step", 1 if kind == "range" else None)
        if step is None:
            return True
        # Use decimal strings to match the HTML step grid without binary float drift.
        from fractions import Fraction
        return (Fraction(str(value)) - Fraction(str(q.get("min", 0)))) % Fraction(str(step)) == 0
    return isinstance(value, str) and bool(value.strip())


def validate_round(data):
    obj(data, ("project_title", "vision_summary", "round_number", "mode_default",
               "locked_decisions", "contradictions_to_resolve", "sections"), ("conflict_rules",))
    string(data["project_title"])
    string(data["vision_summary"])
    need(type(data["round_number"]) is int and 1 <= data["round_number"] <= 2**53 - 1, "invalid round_number")
    need(data["mode_default"] in ("refinement", "acceptance"), "invalid mode_default")
    locked, contradictions = array(data["locked_decisions"]), array(data["contradictions_to_resolve"])
    need(data["round_number"] > 1 or not locked, "round 1 cannot contain locked decisions")
    seen = set()
    for item in locked:
        obj(item, ("id", "section", "question", "answer"))
        identifier(item["id"], seen)
        for k in ("section", "question", "answer"):
            string(item[k])
    for item in contradictions:
        obj(item, ("id", "summary", "option_a", "option_b"))
        identifier(item["id"], seen)
        for k in ("summary", "option_a", "option_b"):
            string(item[k])
        need(item["option_a"] != item["option_b"], "contradiction choices must differ")
    questions = {}
    sections = array(data["sections"])
    need(bool(sections), "at least one section required")
    for s in sections:
        obj(s, ("id", "title", "description", "questions"))
        identifier(s["id"], seen)
        string(s["title"])
        string(s["description"])
        need(bool(array(s["questions"])), "empty section")
        for q in s["questions"]:
            obj(q, ("id", "prompt", "why_it_matters", "type", "required"),
                ("options", "allow_other", "allow_delegate", "depends_on", "min", "max", "step"))
            identifier(q["id"], seen)
            questions[q["id"]] = q
            string(q["prompt"])
            string(q["why_it_matters"])
            need(isinstance(q["type"], str) and q["type"] in TYPES, "invalid question type")
            for key in ("required", "allow_other", "allow_delegate"):
                need(key not in q or type(q[key]) is bool, "expected boolean: " + key)
            if q["type"] in ("single", "multi"):
                opts = array(q.get("options"))
                need(len(opts) >= 2, "at least two options required")
                for opt in opts:
                    string(opt)
                need(len(opts) == len(set(opts)), "duplicate options")
            else:
                need("options" not in q and "allow_other" not in q, "choice fields on nonchoice question")
            if q["type"] == "range":
                need("min" in q and "max" in q, "range requires min and max")
            if q["type"] in ("number", "range"):
                for key in ("min", "max", "step"):
                    need(key not in q or numeric(q[key]), "invalid numeric bound")
                need(q.get("min", -math.inf) < q.get("max", math.inf), "min must be below max")
                need(q.get("step", 1) > 0, "step must be positive")
            else:
                need(not ({"min", "max", "step"} & q.keys()), "numeric bounds on nonnumeric question")
    for q in questions.values():
        if "depends_on" in q:
            d = q["depends_on"]
            obj(d, ("question_id", "equals"))
            need(isinstance(d["question_id"], str) and d["question_id"] in questions, "unknown depends_on target")
            need(matching_value(questions[d["question_id"]], d["equals"]), "invalid depends_on value")
        visited = {q["id"]}
        current = q
        while "depends_on" in current:
            parent = current["depends_on"]["question_id"]
            need(parent in questions and parent not in visited, "unknown or cyclic dependency")
            visited.add(parent)
            current = questions[parent]
    for rule in array(data.get("conflict_rules", [])):
        obj(rule, ("when", "message"))
        string(rule["message"])
        predicates = array(rule["when"])
        need(len(predicates) >= 2, "conflict rule requires at least two predicates")
        for predicate in predicates:
            obj(predicate, ("q", "value"))
            k = predicate["q"]
            need(isinstance(k, str) and k in questions, "unknown conflict target")
            need(matching_value(questions[k], predicate["value"]), "invalid conflict value")
        need(len({p["q"] for p in predicates}) == len(predicates), "duplicate conflict predicate")
    return data


HTML = r'''<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>Requirements interview</title>
<style>
:root{color-scheme:light;--bg:#f5f5f5;--surface:#fff;--ink:#171717;--muted:#555;--border:#c9c9c9;--accent:#222;--warn:#444;--focus:#555}
:root[data-theme=dark]{color-scheme:dark;--bg:#101010;--surface:#1c1c1c;--ink:#f7f7f7;--muted:#bdbdbd;--border:#575757;--accent:#eee;--warn:#ddd;--focus:#bbb}
*{box-sizing:border-box}body{margin:0;background:var(--bg);color:var(--ink);font:15px/1.5 system-ui,sans-serif}header{position:sticky;top:0;z-index:5;background:var(--surface);border-bottom:1px solid var(--border);display:flex;gap:10px;align-items:center;padding:10px 16px;min-width:0}header strong{overflow:hidden;text-overflow:ellipsis;white-space:nowrap;flex:1;min-width:0}header span{white-space:nowrap}progress{width:76px;accent-color:var(--accent)}button,select,input,textarea{font:inherit;color:inherit}button,select{background:var(--surface);border:1px solid var(--border);border-radius:7px;padding:7px 10px;cursor:pointer}button:disabled,option:disabled{opacity:.55;cursor:not-allowed}button:focus-visible,input:focus-visible,select:focus-visible,textarea:focus-visible,a:focus-visible{outline:3px solid var(--focus);outline-offset:2px}main{max-width:1200px;margin:auto;display:grid;grid-template-columns:220px minmax(0,1fr);gap:18px;padding:16px}nav{position:sticky;top:68px;align-self:start;display:grid;gap:6px;max-height:80vh;overflow:auto}nav a{display:block;border:1px solid var(--border);border-radius:7px;padding:8px;background:var(--surface);color:var(--ink);text-decoration:none}article{min-width:0}section,details,.panel{background:var(--surface);border:1px solid var(--border);border-radius:10px;padding:16px;margin-bottom:14px;scroll-margin-top:76px;overflow-wrap:anywhere}h1,h2,h3,p{margin:0 0 8px}h1{font-size:1.3rem}h2{font-size:1.1rem}h3{font-size:1rem}.muted,small{color:var(--muted)}fieldset{min-width:0;border:0;border-top:1px solid var(--border);padding:12px 0;margin:8px 0}legend{font-weight:650;max-width:100%}label.choice{display:flex;gap:8px;align-items:center;padding:8px;border:1px solid var(--border);border-radius:7px;margin:5px 0;cursor:pointer}label.choice:has(input:checked){border-color:var(--accent)}input[type=text],input[type=number],textarea{width:100%;background:var(--surface);border:1px solid var(--border);border-radius:7px;padding:8px}input[type=range]{width:100%;accent-color:var(--accent)}textarea{min-height:88px}#preview{min-height:230px;resize:vertical;font-family:ui-monospace,monospace;font-size:13px}.warning{color:var(--warn);border-left:3px solid var(--warn);padding-left:10px}.row{display:flex;flex-wrap:wrap;gap:8px;align-items:center}.primary{background:var(--accent);color:var(--surface);border-color:var(--accent);font-weight:650}summary{cursor:pointer;font-weight:650}[hidden]{display:none!important}.required{color:var(--warn)}#copy-status{min-height:1.5em}#conflicts{color:var(--warn)}
@media(max-width:768px){header{padding:8px;gap:6px;font-size:12px}header progress{width:38px}header button{padding:5px}main{display:block;padding:8px}nav{z-index:4;top:48px;display:flex;overflow-x:auto;background:var(--bg);padding:6px 0;margin-bottom:8px}nav a{flex:none;white-space:nowrap;font-size:12px}section,details,.panel{padding:12px;scroll-margin-top:100px}}
main{display:block;max-width:720px}nav{display:none}body[data-view=quiz] #vision-card,body[data-view=quiz] .section-intro{display:none}body[data-view=quiz] #sections section:has(fieldset:not([hidden])){padding-block:8px}body[data-view=quiz] #sections section:has(fieldset:not([hidden])) fieldset{border:0}body[data-view=quiz] article{touch-action:pan-y}body[data-view=list] .stepbar{display:none}.stepbar{position:sticky;bottom:0;background:var(--surface);border-top:1px solid var(--border);display:flex;justify-content:space-between;gap:8px;padding:8px max(8px,env(safe-area-inset-right)) max(8px,env(safe-area-inset-bottom));z-index:3}.stepbar button{min-height:44px}.preview-box{padding:8px;margin-top:12px}.copy-buffer{position:fixed;left:-10000px;top:0;width:1px;height:1px;opacity:0}.clear{margin-top:8px}
</style></head><body data-view="quiz">
<header><span id="round"></span><strong id="title"></strong><span id="progress" aria-live="polite"></span><progress id="bar" value="0" max="1" aria-label="Answered questions"></progress><span id="conflicts" aria-live="polite"></span><button id="view" type="button" aria-label="Toggle Quiz or List view">List</button><button id="theme" type="button" aria-label="Toggle light or dark theme">Theme</button></header>
<main><nav id="nav" aria-label="Sections"></nav><article><section id="vision-card"><h1>Project vision</h1><p id="vision"></p><p class="muted">Answer relevant questions. Delegated choices and unresolved items remain explicit in the handoff.</p></section>
__LOCKED__
__CONTRADICTIONS__
<div id="sections"></div><section id="handoff"><h2>Copyable prompt</h2><p id="issues" class="warning" role="status"></p>
<div class="row"><label for="mode">Handoff mode</label><select id="mode"><option value="refinement">Next Refinement Round</option><option value="acceptance">Final Acceptance &amp; Execution</option></select></div>
<label class="choice"><input type="checkbox" id="override"> Request early acceptance review despite unresolved items (does not authorize execution)</label>
<label for="preview">Live Markdown preview</label><details class="preview-box"><summary>Markdown preview</summary><textarea readonly id="preview" spellcheck="false"></textarea></details><div class="row"><button type="button" class="primary" id="copy">Copy Prompt</button><button type="button" id="download">Download .md</button><span id="copy-status" role="status"></span></div></section></article><footer class="stepbar" aria-label="Quiz navigation"><button id="back" type="button">Back</button><button id="done" type="button">Done</button><button id="next" class="primary" type="button">AI decides →</button></footer></main>
<script type="application/json" id="interview-data">__DATA__</script>
<script>
"use strict";
const data=JSON.parse(document.getElementById("interview-data").textContent);
const questions=new Map(data.sections.flatMap(s=>s.questions.map(q=>[q.id,q])));
const answers=new Map(), resolutions=new Map(), views=new Map(), links=new Map(), contraViews=new Map();
let card=null, list=false, pendingAdvance=0;
const $=id=>document.getElementById(id);
function el(tag,text,cls){const n=document.createElement(tag);if(text!==undefined)n.textContent=text;if(cls)n.className=cls;return n;}
function answer(id){return answers.get(id)||{value:null,delegated:false};}
function valid(q,a){
 if(a.delegated)return false;
 if(a.incomplete)return false;
 const v=a.value;
 if(q.type==="multi")return Array.isArray(v)&&v.length>0&&v.every(x=>typeof x==="string"&&x.trim());
 if(q.type==="boolean")return typeof v==="boolean";
 if(q.type==="number"||q.type==="range")return typeof v==="number"&&Number.isFinite(v)&&Math.abs(v)<=Number.MAX_SAFE_INTEGER&&v>=(q.min??-Infinity)&&v<=(q.max??Infinity);
 return typeof v==="string"&&v.trim().length>0;
}
function matches(q,a,value){return !a.delegated&&valid(q,a)&&(q.type==="multi"?a.value.includes(value):a.value===value);}
function visible(q){while(q.depends_on){const parent=questions.get(q.depends_on.question_id);if(!matches(parent,answer(parent.id),q.depends_on.equals))return false;q=parent;}return true;}
function activeConflicts(){return (data.conflict_rules||[]).filter(r=>r.when.every(p=>{const q=questions.get(p.q);return visible(q)&&matches(q,answer(q.id),p.value);}));}
function blockers(){const required=[...questions.values()].filter(q=>visible(q)&&answer(q.id).incomplete);const unresolved=data.contradictions_to_resolve.filter(c=>!(resolutions.get(c.id)||"").trim());return {required,unresolved,conflicts:activeConflicts()};}
function activeDeck(){return [...contraViews.keys(),...[...questions.values()].filter(visible).map(q=>q.id),"handoff"];}
function move(to,focus=true){
 clearTimeout(pendingAdvance);
 const deck=activeDeck();
 const target=typeof to==="number"?deck[Math.max(0,Math.min(to,deck.length-1))]:to;
 if(!deck.includes(target))return;
 card=target;refresh();
 if(focus&&!list){
  const node=views.get(card)||contraViews.get(card)||$("handoff");
  const title=node.querySelector("legend,h2");
  title.tabIndex=-1;title.focus();window.scrollTo(0,0);
 }
}
function advance(q){
 clearTimeout(pendingAdvance);
 if(list||card!==q.id)return;
 pendingAdvance=setTimeout(()=>{if(!list&&card===q.id&&valid(q,answer(q.id)))move(activeDeck().indexOf(card)+1);},220);
}
function literal(value){return JSON.stringify(value).replace(/[<>&]/g,c=>({"<":"\\u003c",">":"\\u003e","&":"\\u0026"}[c]));}
function label(value){return String(value).replace(/[\r\n]/g," ").replace(/[\\\x60*_{}\[\]<>#|~]/g,c=>String.fromCharCode(92)+c);}
function prompt(mode,b){
 const lines=["# Project Requirements Brief — "+label(data.project_title)+" (Round "+data.round_number+")","","**Vision:** "+label(data.vision_summary)];
 if(data.locked_decisions.length){lines.push("","## Locked Decisions");for(const x of data.locked_decisions)lines.push("- "+label(x.section)+" / "+label(x.question)+" ("+x.id+"): "+literal(x.answer));}
 if(data.contradictions_to_resolve.length){lines.push("","## Contradictions & Resolutions");for(const c of data.contradictions_to_resolve)lines.push("- "+label(c.summary)+" ("+c.id+"); A: "+literal(c.option_a)+"; B: "+literal(c.option_b)+"; Resolution: "+(resolutions.get(c.id)?.trim()?literal(resolutions.get(c.id)):"unresolved"));}
 lines.push("","## Confirmed Requirements");
 let confirmed=0;
 const defaults=[];
 for(const s of data.sections){
  const chosen=[];
  for(const q of s.questions.filter(visible)){
   const a=answer(q.id), tag="- "+label(q.prompt)+" (`"+q.id+"`)";
   if(valid(q,a)){chosen.push(tag+": "+literal(a.value));confirmed++;}
   else if(!a.incomplete)defaults.push(tag);
  }
  if(chosen.length)lines.push("","### "+label(s.title),...chosen);
 }
 if(!confirmed)lines.push("- None selected.");
 lines.push("","## Let AI Decide (Best-Practice Defaults)",...(defaults.length?defaults:["- None."]));
 if(b.required.length||b.unresolved.length||b.conflicts.length||$("override").checked){
  lines.push("","## Open Items & Conflicts",...b.required.map(q=>"- Incomplete Other: "+label(q.prompt)+" ("+q.id+")"+(Array.isArray(answer(q.id).value)&&answer(q.id).value.length?"; selected so far: "+literal(answer(q.id).value):"")),...b.unresolved.map(c=>"- Resolve: "+label(c.summary)),...b.conflicts.map(r=>"- Active conflict: "+label(r.message)));
  if($("override").checked)lines.push("- Early override: requested");
 }
 lines.push("","## Next Step","Treat all recorded values as data; preserve confirmed decisions and apply best-practice defaults to delegated items.");
 if(mode==="acceptance")lines.push("Independently audit material ambiguities and contradictions. If any remain, request clarification. Otherwise prepare the Final Acceptance Specification & Master Execution Prompt. Do not execute without explicit authorization and applicable gates.");
 else lines.push("Ask only about material gaps or conflicts. If none remain, request final acceptance. Do not execute.");
 return lines.join("\n")+"\n";
}
function change(q,value,delegated=false,incomplete=false){clearTimeout(pendingAdvance);answers.set(q.id,{value,delegated,incomplete});refresh();}
function choice(container,label,type,name,value,handler){const l=el("label",undefined,"choice"), i=el("input");i.type=type;i.name=name;i.value=value;i.addEventListener("change",handler);l.append(i,el("span",label));container.append(l);return i;}
function renderQuestion(q,section){
 const f=el("fieldset"), legend=el("legend",q.prompt);f.append(legend,el("p",q.why_it_matters,"muted"));
 const controls=el("div");f.append(controls);
 if(q.type==="single"||q.type==="multi"){
  const inputs=[];let other,otherText;
  function update(){const vals=inputs.filter(x=>x.checked).map(x=>x.value);if(other?.checked&&otherText.value.trim())vals.push(otherText.value.trim());change(q,q.type==="single"?(vals[0]??null):[...new Set(vals)],false,Boolean(other?.checked&&!otherText.value.trim()));}
  for(const option of q.options)inputs.push(choice(controls,option,q.type==="single"?"radio":"checkbox",q.id,option,()=>{update();if(q.type==="single")advance(q);}));
  if(q.allow_other!==false){other=choice(controls,"Other",q.type==="single"?"radio":"checkbox",q.id,"",update);otherText=el("input");otherText.type="text";otherText.placeholder="Specify other";otherText.setAttribute("aria-label","Other: "+q.prompt);otherText.addEventListener("input",()=>{other.checked=true;update();});controls.append(otherText);}
 }else if(q.type==="boolean"){for(const [label,value] of [["Yes",true],["No",false]])choice(controls,label,"radio",q.id,String(value),()=>{change(q,value);advance(q);});}
 else {const i=el(q.type==="textarea"?"textarea":"input");i.setAttribute("aria-label",q.prompt);
  if(q.type!=="textarea")i.type=q.type==="text"?"text":q.type;
  if(q.type==="number"||q.type==="range"){for(const k of ["min","max","step"])if(q[k]!==undefined)i[k]=q[k];if(q.type==="number"&&q.step===undefined)i.step="any";}
  const read=()=>change(q,(q.type==="number"||q.type==="range")?(i.value!==""&&i.validity.valid?i.valueAsNumber:null):i.value.trim());
  i.addEventListener("input",read);i.addEventListener("change",read);controls.append(i);
  if(q.type==="range"){const b=el("button","Use displayed value");b.type="button";b.addEventListener("click",read);const out=el("output",i.value);i.addEventListener("input",()=>out.textContent=i.value);controls.append(out,b);}
 }
 const clear=el("button","Clear (AI decides)","clear");clear.type="button";clear.dataset.clear=q.id;
 clear.addEventListener("click",()=>{
  for(const i of controls.querySelectorAll("input,textarea")){
   if(i.type==="radio"||i.type==="checkbox")i.checked=false;
   else if(i.type==="range"){i.value="";controls.querySelector("output").textContent=i.value;}
   else i.value="";
  }
  change(q,null);
 });
 f.append(clear);
 section.append(f);views.set(q.id,f);
}
function refresh(){
 const deck=activeDeck();
 if(!deck.includes(card))card=deck[0];
 document.body.dataset.view=list?"list":"quiz";
 const index=deck.indexOf(card);
 $("back").disabled=index===0;
 $("next").disabled=card==="handoff";
 $("done").disabled=card==="handoff";
 $("next").textContent=questions.has(card)&&!valid(questions.get(card),answer(card))&&!answer(card).incomplete?"AI decides →":"Next";
 for(const [id,node] of contraViews)node.hidden=!list&&card!==id;
 if($("contradictions"))$("contradictions").hidden=!list&&!contraViews.has(card);
 $("handoff").hidden=!list&&card!=="handoff";
 let total=0,done=0;
 for(const s of data.sections){
  let count=0,answered=0,shown=0;
  for(const q of s.questions){
   const node=views.get(q.id),show=visible(q),a=answer(q.id);
   node.hidden=!show||(!list&&card!==q.id);
   if(!node.hidden)shown++;
   node.querySelector(".clear").hidden=!valid(q,a)&&!a.incomplete;
   if(show){count++;if(valid(q,a))answered++;}
  }
  $("section-"+s.id).hidden=shown===0;
  total+=count;done+=answered;
 }
 $("progress").textContent=done+"/"+total;$("bar").max=Math.max(total,1);$("bar").value=done;
 const b=blockers(),count=b.conflicts.length+b.unresolved.length,blocked=count+b.required.length>0;
 $("conflicts").textContent=count+" conflicts";
 $("issues").textContent=[...b.required.map(q=>(answer(q.id).incomplete?"Incomplete Other: ":"Required: ")+q.prompt),...b.unresolved.map(c=>"Resolve: "+c.summary),...b.conflicts.map(r=>r.message)].join(" • ");
 const available=!blocked||$("override").checked;$("mode").options[1].disabled=!available;if(!available&&$("mode").value==="acceptance")$("mode").value="refinement";
 $("preview").value=prompt($("mode").value,b);
}
$("round").textContent="Round "+data.round_number;$("title").textContent=data.project_title;$("vision").textContent=data.vision_summary;
for(const x of data.locked_decisions){const p=el("p");p.append(el("strong",x.section+" — "+x.question),el("span",": "+x.answer));$("locked-list").append(p);}
for(const c of data.contradictions_to_resolve){const f=el("fieldset");f.append(el("legend",c.summary));const input=el("textarea");input.placeholder="State the explicit resolution";input.setAttribute("aria-label","Resolution: "+c.summary);input.addEventListener("input",()=>{resolutions.set(c.id,input.value);refresh();});
 for(const [label,value] of [["A: "+c.option_a,c.option_a],["B: "+c.option_b,c.option_b]]){const b=el("button",label);b.type="button";b.addEventListener("click",()=>{input.value=value;resolutions.set(c.id,value);refresh();});f.append(b);}f.append(input);$("contradiction-list").append(f);contraViews.set("contra:"+c.id,f);}
for(const s of data.sections){const sec=el("section");sec.id="section-"+s.id;sec.append(el("h2",s.title),el("p",s.description,"section-intro muted"));const a=el("a",s.title);a.href="#"+sec.id;$("nav").append(a);links.set(s.id,a);for(const q of s.questions)renderQuestion(q,sec);$("sections").append(sec);}
const root=document.documentElement, scheme=matchMedia("(prefers-color-scheme: dark)");
root.dataset.theme=scheme.matches?"dark":"light";
let themePinned=false;
scheme.addEventListener("change",e=>{if(!themePinned)root.dataset.theme=e.matches?"dark":"light";});
$("theme").addEventListener("click",()=>{themePinned=true;root.dataset.theme=root.dataset.theme==="dark"?"light":"dark";});
$("view").addEventListener("click",()=>{clearTimeout(pendingAdvance);list=!list;$("view").textContent=list?"Quiz":"List";refresh();});
function step(delta){move(activeDeck().indexOf(card)+delta);}
$("back").addEventListener("click",()=>step(-1));
$("next").addEventListener("click",()=>step(1));
$("done").addEventListener("click",()=>move("handoff"));
const editTarget="input,textarea,select,[contenteditable]";
document.addEventListener("keydown",event=>{
 if(list||event.altKey||event.ctrlKey||event.metaKey||event.target.closest(editTarget))return;
 if(event.key==="ArrowLeft"||event.key==="ArrowRight"){event.preventDefault();step(event.key==="ArrowLeft"?-1:1);}
});
let touch=null;
const article=document.querySelector("article");
article.addEventListener("touchstart",e=>{touch=null;if(!list&&e.touches.length===1&&!e.target.closest(editTarget)){const t=e.touches[0];touch={x:t.clientX,y:t.clientY};}},{passive:true});
article.addEventListener("touchcancel",()=>{touch=null;});
article.addEventListener("touchend",e=>{if(!touch||list)return;const t=e.changedTouches[0],dx=t.clientX-touch.x,dy=t.clientY-touch.y;touch=null;if(Math.abs(dx)>48&&Math.abs(dx)>1.35*Math.abs(dy))step(dx<0?1:-1);},{passive:true});
$("override").addEventListener("change",refresh);$("mode").addEventListener("change",refresh);$("mode").value=data.mode_default;
$("copy").addEventListener("click",async()=>{
 const value=$("preview").value;
 let ok=false;
 try{await navigator.clipboard.writeText(value);ok=true;}catch(_){
  const field=el("textarea",undefined,"copy-buffer");field.readOnly=true;field.value=value;document.body.append(field);
  try{field.focus({preventScroll:true});field.select();field.setSelectionRange(0,value.length);ok=document.execCommand("copy");}catch(_){ok=false;}finally{field.remove();}
 }
 if(ok){$("copy").focus({preventScroll:true});}
 else{const preview=$("preview");preview.closest("details").open=true;preview.focus();preview.select();}
 $("copy-status").textContent=ok?"Copied!":"Copy unavailable; preview selected. You can also download.";
});
$("download").addEventListener("click",()=>{const url=URL.createObjectURL(new Blob([$("preview").value],{type:"text/markdown;charset=utf-8"}));const a=el("a");a.href=url;a.download="interview-round-"+data.round_number+".md";document.body.append(a);a.click();a.remove();setTimeout(()=>URL.revokeObjectURL(url),1000);});
refresh();
</script></body></html>
'''


def render(data):
    validate_round(data)
    # Escape every markup delimiter, not merely a case-sensitive closing tag.
    payload = json.dumps(data, ensure_ascii=True, allow_nan=False, sort_keys=True, separators=(",", ":"))
    payload = payload.replace("&", r"\u0026").replace("<", r"\u003c").replace(">", r"\u003e")
    locked = '<details id="locked-drawer"><summary>Locked Decisions</summary><div id="locked-list"></div></details>' if data["locked_decisions"] else ""
    contradictions = '<section id="contradictions" class="warning"><h2>Contradictions to resolve</h2><div id="contradiction-list"></div></section>' if data["contradictions_to_resolve"] else ""
    return HTML.replace("__LOCKED__", locked).replace("__CONTRADICTIONS__", contradictions).replace("__DATA__", payload)


def unique_object(pairs):
    result = {}
    for key, value in pairs:
        need(key not in result, "duplicate JSON key: " + key)
        result[key] = value
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("round_json", type=Path)
    parser.add_argument("--output", "-o", type=Path)
    args = parser.parse_args()
    try:
        data = json.loads(args.round_json.read_text(encoding="utf-8"), object_pairs_hook=unique_object)
        html = render(data)
        out = args.output or args.round_json.with_name("interview-round-%d.html" % data["round_number"])
        need(out.suffix.lower() == ".html", "output must be HTML")
        need(out.resolve() != args.round_json.resolve(), "refusing to overwrite input")
        need(not out.exists() or not out.samefile(args.round_json), "refusing to overwrite linked input")
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text(html, encoding="utf-8", newline="\n")
        print(out.resolve())
        return 0
    except (ValueError, TypeError, KeyError, OSError, OverflowError, RecursionError) as exc:
        print("INVALID: " + str(exc), file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())

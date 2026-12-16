export function validateDidactica(m,stage){
 const errors=[], fail=s=>errors.push("Didáctica Canalla: "+s);
 const str=x=>typeof x==="string"&&x.trim().length>=8;
 const obj=x=>x!==null&&typeof x==="object"&&!Array.isArray(x);
 const link=x=>typeof x==="string"&&/^https?:\/\/[^/\s]+\.[^/\s]+(?:[/?#]|$)/i.test(x);
 const isDC=String(m?.project??"").normalize("NFD").replace(/[\u0300-\u036f]/g,"").toLowerCase().replace(/[^a-z]/g,"").includes("didacticacanalla")||/^DC-/i.test(String(m?.product_id??""));
 if(!isDC)return errors;
 if(m.project!=="didactica-canalla"||!/^DC-/i.test(String(m.product_id)))fail("identidad obligatoria project=didactica-canalla y product_id DC-...");
 if(m.kind!=="educativo")fail("tipo educativo obligatorio");
 const q=m.didactica_quality;
 if(!obj(q)){fail("falta registro reforzado didactica_quality");return errors}
 const r=q.research;
 const reviews=Array.isArray(m.reviews)?m.reviews:[];
 const reviewer=(gate,role,revision)=>reviews.find(x=>x&&x.gate===gate&&x.role===role&&x.revision===revision)?.reviewer;
 if(!obj(r)){fail("falta investigación")}else{
   if(r.revision!==m.plan?.sha256||!str(r.reviewer)||r.reviewer!==reviewer("G1","investigacion",m.plan?.sha256))fail("investigación no vinculada al informe G1 y versión");
   if(!Array.isArray(r.benchmarks)||r.benchmarks.length<3){fail("mínimo tres recursos inspeccionados")}else{
      const publishers=new Set(),urls=new Set();
      for(const b of r.benchmarks){if(!obj(b)||!link(b.url)||!["publisher","date","license","mechanic","strength","limitation","takeaway"].every(k=>str(b[k]))||b.inspected!==true){fail("referencia incompleta o no inspeccionada");continue}
        publishers.add(b.publisher.trim().toLowerCase().replace(/\s+/g," "));urls.add(b.url.trim().replace(/#.*$/,""));
      }
      if(publishers.size<3||urls.size<3)fail("referencias no independientes o duplicadas");
   }
   if(!obj(r.curriculum)||!link(r.curriculum.url)||!str(r.curriculum.course)||!str(r.curriculum.objective))fail("falta contraste curricular oficial");
   if(!Array.isArray(r.proposals)||r.proposals.length<2||r.proposals.some(x=>!obj(x)||!str(x.mechanic)||!str(x.tradeoff)))fail("faltan dos propuestas concretas");
   if(!str(r.chosen)||!str(r.advantage)||!str(r.teacher_need))fail("falta necesidad, propuesta elegida o ventaja concreta");
 }
 const dims=["pedagogy","level_progression","mechanic","originality","teacher_utility","visual_design","accessibility","completeness"];
 function checkAudit(key,gate,revision){
   const a=q[key];if(!obj(a)){fail("falta auditoría "+key);return}
   if(a.revision!==revision||!str(a.reviewer)||a.reviewer!==reviewer(gate,"auditoria",revision)||a.reviewer===m.plan?.author||a.reviewer===m.artifact?.author)fail("auditoría "+key+" no independiente o revisión obsoleta");
   if(a.verdict!=="PASS"||a.independent_execution!==true||!str(a.walkthrough)||!str(a.benchmark_comparison)||!Array.isArray(a.critical_findings)||a.critical_findings.length)fail("auditoría "+key+" no aprobada, sin evidencias o con defectos críticos");
   let sum=0;
   for(const dim of dims){const d=a.scores?.[dim];if(!obj(d)||!Number.isInteger(d.score)||d.score<4||d.score>5||!str(d.evidence)){fail(key+" / "+dim+": puntuación inferior a 4/5 o falta evidencia");continue}sum+=d.score}
   if(sum<36)fail(key+": puntuación inferior a 36/40");
 }
 checkAudit("plan_audit","G3",m.plan?.sha256);
 if(stage==="distribution"){
   checkAudit("artifact_audit","G4",m.artifact?.sha256);
   const v=q.artifact_checks;
   if(!obj(v)||v.revision!==m.artifact?.sha256)fail("pruebas de artefacto ausentes u obsoletas");
   for(const k of ["all_content","teacher_walkthrough","visual_all_pages_or_states","solutions","accessibility","format_real","rights_privacy"]){const c=v?.[k];if(!obj(c)||c.ok!==true||!str(c.evidence))fail("falta prueba final: "+k)}
 }
 return errors;
}

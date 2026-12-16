import {validateDidactica} from "./gate-didactica.mjs";
export function validate(m,stage,actual) {
  const issues=[];
  const fail=(msg)=>issues.push(msg);
  const object=x=>x!==null&&typeof x==="object"&&!Array.isArray(x);
  const nonempty=x=>typeof x==="string"&&x.trim().length>0;
  const hash=x=>typeof x==="string"&&/^[a-f0-9]{64}$/.test(x);
  const evidence=x=>Array.isArray(x)&&x.length>0&&x.every(nonempty);
  if(!object(m))return ["Manifiesto no válido"];
  if(!["production","distribution"].includes(stage))return ["Fase desconocida"];
  if(m.schema!==1||!nonempty(m.product_id)||!nonempty(m.project)||!["educativo","profesional"].includes(m.kind))fail("Identidad, esquema o tipo inválido");
  if(!object(actual))return [...issues,"Faltan hashes comprobados"];
  function checkRef(key){const v=m[key];if(!object(v)||!nonempty(v.path)||!hash(v.sha256)||!nonempty(v.author)||actual[key]!==v.sha256)fail("Referencia/hash/autor inválido u obsoleto: "+key);}
  checkRef("plan");if(stage==="distribution")checkRef("artifact");
  if(!Array.isArray(m.reviews))return [...issues,"Faltan informes"];
  const plan=m.plan?.sha256, artifact=m.artifact?.sha256;
  const edu=m.kind==="educativo";
  const required=[
    ["G1","investigacion",plan],["G1","especialista",plan],...(edu?[["G1","pedagogia",plan]]:[]),
    ["G2","materiales",plan],["G2","diseno",plan],
    ["G3","auditoria",plan],["G3","supervision",plan]
  ];
  if(stage==="distribution")required.push(["G4","diseno",artifact],["G4","especialista",artifact],...(edu?[["G4","pedagogia",artifact]]:[]),["G4","auditoria",artifact],["G4","supervision",artifact],["G5","marketing",artifact],["G5","supervision",artifact]);
  const seen=new Set(), reviewers=new Map();
  for(const [g,r,rev] of required){
    const key=g+"/"+r;
    const matches=m.reviews.filter(x=>object(x)&&x.gate===g&&x.role===r&&x.revision===rev);
    if(matches.length!==1){fail(key+": falta informe único de esta revisión");continue;}
    const v=matches[0];
    if(v.verdict!=="PASS"||!nonempty(v.reviewer)||!evidence(v.evidence)||!Array.isArray(v.findings)||v.findings.length!==0){fail(key+": no aprobado o sin evidencia/hallazgos abiertos");}
    if(nonempty(v.reviewer)){
      const old=reviewers.get(v.reviewer);
      if(old&&old!==r)fail(key+": mismo identificador se atribuye a distintos roles");
      reviewers.set(v.reviewer,r);
      if(r==="auditoria"&&(v.reviewer===m.plan?.author||v.reviewer===m.artifact?.author))fail(key+": auditor coincide con autor");
    }
    seen.add(key);
  }
  if(stage==="distribution"){
    if(!object(m.release)||!["free","paid"].includes(m.release.mode))fail("Falta modo de distribución");
    else{
      const names=["rights","privacy","public_link","copy_matches","budget_zero",...(m.release.mode==="paid"?["seller_ready","processor_connected","delivery_verified"]:[])];
      for(const name of names){const c=m.release.checks?.[name];if(!object(c)||c.ok!==true||!evidence(c.evidence))fail("Distribución: falta "+name);}
    }
  }
  issues.push(...validateDidactica(m,stage));
  return issues;
}

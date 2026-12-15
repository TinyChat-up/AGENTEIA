import {validate} from "./gate.mjs";
const p="a".repeat(64),a="b".repeat(64), actual={plan:p,artifact:a};
const roles=[["G1","investigacion",p],["G1","especialista",p],["G1","pedagogia",p],["G2","materiales",p],["G2","diseno",p],["G3","auditoria",p],["G3","supervision",p],["G4","diseno",a],["G4","especialista",a],["G4","pedagogia",a],["G4","auditoria",a],["G4","supervision",a],["G5","marketing",a],["G5","supervision",a]];
const fresh=()=>({schema:1,product_id:"synthetic-test",project:"fixture",kind:"educativo",plan:{path:"plan.md",sha256:p,author:"author-plan"},artifact:{path:"artifact.md",sha256:a,author:"author-artifact"},reviews:roles.map(([gate,role,revision])=>({gate,role,revision,reviewer:"synthetic-"+role,verdict:"PASS",evidence:["fixture only"],findings:[]})),release:{mode:"free",checks:Object.fromEntries(["rights","privacy","public_link","copy_matches","budget_zero","seller_ready","processor_connected","delivery_verified"].map(x=>[x,{ok:true,evidence:["fixture only"]}]))}});
const cases=[
 ["complete plan",()=>validate(fresh(),"production",actual).length===0],
 ["complete free release",()=>validate(fresh(),"distribution",actual).length===0],
 ["missing G3",()=>{const m=fresh();m.reviews=m.reviews.filter(x=>x.gate!=="G3");return validate(m,"production",actual).length>0}],
 ["changed plan hash",()=>validate(fresh(),"production",{...actual,plan:"c".repeat(64)}).length>0],
 ["changed artifact hash",()=>validate(fresh(),"distribution",{...actual,artifact:"c".repeat(64)}).length>0],
 ["rejected review",()=>{const m=fresh();m.reviews[0].verdict="REVISE";return validate(m,"production",actual).length>0}],
 ["obsolete review",()=>{const m=fresh();m.reviews[0].revision="d".repeat(64);return validate(m,"production",actual).length>0}],
 ["missing evidence",()=>{const m=fresh();m.reviews[0].evidence=[];return validate(m,"production",actual).length>0}],
 ["open finding",()=>{const m=fresh();m.reviews[0].findings=["defect"];return validate(m,"production",actual).length>0}],
 ["self review",()=>{const m=fresh();m.plan.author="synthetic-auditoria";return validate(m,"production",actual).length>0}],
 ["same reviewer different roles",()=>{const m=fresh();m.reviews[0].reviewer=m.reviews[1].reviewer;return validate(m,"production",actual).length>0}],
 ["duplicate review",()=>{const m=fresh();m.reviews.push({...m.reviews[0]});return validate(m,"production",actual).length>0}],
 ["paid checkout unverified",()=>{const m=fresh();m.release.mode="paid";m.release.checks.processor_connected.ok=false;return validate(m,"distribution",actual).length>0}],
 ["paid all recorded",()=>{const m=fresh();m.release.mode="paid";return validate(m,"distribution",actual).length===0}],
 ["professional without pedagogy",()=>{const m=fresh();m.kind="profesional";m.reviews=m.reviews.filter(x=>x.role!=="pedagogia");return validate(m,"distribution",actual).length===0}],
 ["no preview checked",()=>{const m=fresh();m.release.checks.public_link.ok=false;return validate(m,"distribution",actual).length>0}]
];
export function runTests(){return cases.map(([name,fn])=>({name,pass:fn()}));}
const result=runTests();if(result.some(x=>!x.pass))throw Error("Gate tests failed: "+JSON.stringify(result));console.log(JSON.stringify(result,null,2));
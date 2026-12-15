import {readFileSync,realpathSync} from "node:fs";
import {createHash} from "node:crypto";
import {resolve,dirname,relative,isAbsolute} from "node:path";
import {validate} from "./gate.mjs";
const args=process.argv.slice(2);
if(args.length!==2){console.error("Uso: node equipo/gate-cli.mjs revision.json production|distribution");process.exit(2);}
try{
 const manifest=realpathSync(args[0]), base=dirname(manifest), m=JSON.parse(readFileSync(manifest,"utf8")), stage=args[1], actual={};
 for(const key of (stage==="distribution"?["plan","artifact"]:["plan"])){
   const ref=m[key];
   if(!ref||typeof ref.path!=="string"||isAbsolute(ref.path))continue;
   const target=realpathSync(resolve(base,ref.path)), rel=relative(base,target);
   if(rel.startsWith("..")||isAbsolute(rel))throw Error("La referencia sale de la carpeta del manifiesto: "+key);
   actual[key]=createHash("sha256").update(readFileSync(target)).digest("hex");
 }
 const issues=validate(m,stage,actual);
 console.log(JSON.stringify({stage,verdict:issues.length?"BLOCKED":"PASS",issues,note:"Valida registro y hashes, no calidad ni identidad."},null,2));
 process.exitCode=issues.length?1:0;
}catch(e){console.error("BLOCKED: "+e.message);process.exitCode=1;}

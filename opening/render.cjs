// node render.cjs <fps> <outdir> <channel|star_ninja|nullshift> [t,t,...]  -> PNG frames with transparency
const fs=require("fs"),path=require("path");let pw;try{pw=require("playwright")}catch{pw=require("/opt/node22/lib/node_modules/playwright")}
(async()=>{const[,,fps,out,th="channel",ts]=process.argv;fs.mkdirSync(out,{recursive:true});const b=await pw.chromium.launch(),p=await b.newPage();p.on("pageerror",e=>console.log("ERR",e.message));
const f=fs.readFileSync(path.join(__dirname,"../fonts/MB.ttf")).toString("base64");
await p.setContent(`<style>@font-face{font-family:Montserrat;font-weight:900;src:url(data:font/ttf;base64,${f})}</style><canvas id=c width=1080 height=1920></canvas>`);
await p.addScriptTag({content:fs.readFileSync(path.join(__dirname,"opening.js"),"utf8")});const lg=fs.readFileSync(path.join(__dirname,"logo.png")).toString("base64");await p.evaluate(async l=>{LOGO=new Image();LOGO.src="data:image/png;base64,"+l;await LOGO.decode()},lg);await p.evaluate(th=>{if(!THEMES[th])throw Error("unknown style "+th);TH=THEMES[th];return document.fonts.load("900 40px Montserrat").then(()=>1)},th);
const n=Math.ceil(2.38*fps),L=ts?ts.split(",").map(Number):Array.from({length:n},(_,i)=>i/fps);
for(let i=0;i<L.length;i++){const u=await p.evaluate(t=>{draw(c.getContext("2d"),t);return c.toDataURL("image/png")},L[i]);fs.writeFileSync(`${out}/${String(i).padStart(3,"0")}.png`,Buffer.from(u.split(",")[1],"base64"))}
console.log(L.length,"frames");await b.close()})()

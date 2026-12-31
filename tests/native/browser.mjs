// Run with Node 22+ in the isolated browser's network namespace.
import assert from "node:assert/strict";
import fs from "node:fs";
const sleep = ms => new Promise(resolve => setTimeout(resolve, ms));
const debuggerOrigin = "http://127.0.0.1:9222";
let pages;
for (let n=0;n<100;n++) {
    try { pages=await (await fetch(debuggerOrigin+"/json/list")).json();break; }
    catch { await sleep(100); }
}
assert.ok(pages?.length);
const ws=new WebSocket(pages.find(p=>p.type==="page").webSocketDebuggerUrl);
await new Promise((resolve,reject)=>{ws.onopen=resolve;ws.onerror=reject;});
const waiting=new Map(), events=[], replies=[], external=[];
let seq=0;
ws.onmessage=({data})=>{
    const m=JSON.parse(data);
    if (m.id) {const cb=waiting.get(m.id);waiting.delete(m.id);if(m.error) cb.reject(Error(m.error.message));else cb.resolve(m.result);}
    if (m.method==="Network.requestWillBeSent") {
        const r=m.params.request, u=new URL(r.url);
        if (u.protocol.startsWith("http") && u.hostname !== "127.0.0.1") {
            external.push({host:u.hostname,type:m.params.type,method:r.method,path:u.pathname});
        }
        if (u.pathname==="/website/rybbit/event") events.push(new URLSearchParams(r.postData).get("name"));
    }
    if (m.method==="Network.responseReceived" && m.params.response.url.endsWith("/website/rybbit/event")) replies.push(m.params.response.status);
};
function call(method,params={}) {
    return new Promise((resolve,reject)=>{waiting.set(++seq,{resolve,reject});ws.send(JSON.stringify({id:seq,method,params}));});
}
async function evaluate(expression) {
    const result=await call("Runtime.evaluate",{expression,returnByValue:true,awaitPromise:true});
    if(result.exceptionDetails)throw Error(result.exceptionDetails.exception?.description || result.exceptionDetails.text);
    return result.result.value;
}
async function until(fn,label) {
    for(let i=0;i<150;i++){if(await fn())return;await sleep(200);}
    const state = await evaluate('({hasMarker:!!document.querySelector("#rybbit-public"), started:document.querySelector("#rybbit-public")?.dataset.started, hasChoice:document.cookie.includes("website_cookies_bar"), title:document.title})');
    throw Error(label + " " + JSON.stringify({state,events,replies}));
}
await call("Network.enable");await call("Page.enable");
await call("Network.setUserAgentOverride",{userAgent:"Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/156.0.0.0 Safari/537.36"});
await until(async()=>{
    try {return (await fetch("http://127.0.0.1:8069/web/health")).ok;}
    catch {return false;}
},"Odoo HTTP readiness");
await call("Page.navigate",{url:"http://127.0.0.1:8069/"});
await until(()=>evaluate('document.readyState==="complete" && !!document.querySelector("#rybbit-public")'),"public marker");
await sleep(1200);
assert.deepEqual(events,[]);
// Make the same choice using the native, rendered banner.
await until(()=>evaluate('!!document.querySelector("#cookies-consent-all")?.getClientRects().length'),"consent control");
const xy=await evaluate('(()=>{const r=document.querySelector("#cookies-consent-all").getBoundingClientRect();return {x:r.x+r.width/2,y:r.y+r.height/2};})()');
for(const type of ["mousePressed","mouseReleased"]) await call("Input.dispatchMouseEvent",{type,...xy,button:"left",clickCount:1});
await until(()=>Promise.resolve(replies.includes(204)),"consented pageview");
await sleep(300);assert.deepEqual(events,["pageview"]);
await evaluate('document.body.insertAdjacentHTML("afterbegin",\'<button style="position:fixed;top:10px;left:10px;z-index:999999" id="rb-test" data-rb-action="contact" data-rb-placement="hero">Synthetic CTA</button>\')');
async function clickTest(){for(const type of ["mousePressed","mouseReleased"])await call("Input.dispatchMouseEvent",{type,x:35,y:20,button:"left",clickCount:1});}
await clickTest();await until(()=>Promise.resolve(replies.length===2),"trusted CTA");
await evaluate('document.cookie=\'website_cookies_bar={"required":true,"optional":false};path=/\';document.dispatchEvent(new Event("optionalCookiesDenied"))');
await clickTest();await sleep(500);assert.deepEqual(events,["pageview","cta_clicked"]);assert.deepEqual(replies,[204,204]);
// The stock fixture theme attempts a Google Fonts stylesheet in the isolated
// namespace. Record this separately and reject every external analytics request.
assert.ok(external.every(r => r.host==="fonts.googleapis.com" && r.type==="Stylesheet" &&
    r.method==="GET" && /^\/css2?$/.test(r.path)), JSON.stringify(external));
console.log("Native external stylesheet attempts (network isolated):",external.length);
if(process.argv[2]) fs.writeFileSync(process.argv[2],Buffer.from((await call("Page.captureScreenshot")).data,"base64"));
console.log("PASS rendered Chromium banner, pre-consent silence, same-document opt-in, trusted CTA, withdrawal, same-origin measurement requests");
ws.close();

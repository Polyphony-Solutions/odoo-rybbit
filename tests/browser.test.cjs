const { test } = require("node:test");
const assert = require("node:assert/strict");
const vm = require("node:vm");
const fs = require("node:fs");
const path = require("node:path");
const script = fs.readFileSync(path.join(__dirname, "../addons/website_rybbit/static/src/measure.js"), "utf8");

function browser(opts = {}) {
    const events = new Map(), windowEvents = new Map(), wires = [], timers = new Map();
    let now = 0, focus = true, top = 500;
    const doc = { cookie: 'website_cookies_bar={"optional":true}', hidden: false,
        hasFocus: () => focus, readyState: "complete", addEventListener: (k,v) => {const prev=events.get(k); events.set(k,e=>{prev?.(e);v(e);});} };
    const marker = {dataset: {page:"article",csrf:"fixture"}};
    const article = {getBoundingClientRect: () => ({top,height:1800,bottom:top+1800})};
    doc.querySelector = q => q === "#rybbit-public" ? (opts.noMarker ? null : marker) : article;
    Object.assign(doc, opts.document);
    const win = {addEventListener:(k,v)=>windowEvents.set(k,v)};
    win.self = win.top = win;
    const context = {document:doc,window:win,navigator:opts.navigator || {},
        location:new URL(opts.url || 'https://fixture.invalid/articles/buyer-guide?utm_source=private%40example.invalid'),
        performance:{now:()=>now},innerHeight:800,URL,URLSearchParams,decodeURIComponent,
        setInterval: fn => { timers.set(1,fn); return 1; },clearInterval:i=>timers.delete(i),
        setTimeout:fn=>fn(),fetch:(url,options)=>{ wires.push({url,options});return Promise.resolve(); }};
    vm.runInNewContext(script,context);
    return {doc,wires,events,boot:()=>vm.runInNewContext(script,context), near:()=>{top=-300;},
        focus:b=>{focus=b; windowEvents.get(b?'focus':'blur')?.();},
        advance:sec=>{for(let i=0;i<sec*2;i++){now+=500;for(const fn of timers.values())fn();}},
        names:()=>wires.map(w=>w.options.body.get("name"))};
}

test("absent, refused, GPC, DNT, preview and fragments remain quiet",()=>{
    for(const opt of [{noMarker:true},{document:{cookie:""}},{document:{cookie:'website_cookies_bar={"optional":false}'}},
        {navigator:{globalPrivacyControl:true}},{navigator:{doNotTrack:"1"}},{document:{prerendering:true}},
        {url:"https://fixture.invalid/#secret"},{url:"https://fixture.invalid/?enable_editor=1"}]) {
        assert.equal(browser(opt).wires.length,0);
    }
});
test("single pageview and finite first-party transport",()=>{
    const b=browser();b.boot();
    assert.deepEqual(b.names(),["pageview"]);
    const {url, options}=b.wires[0];
    assert.equal(url,"/website/rybbit/event");
    assert.equal(options.referrer,"https://fixture.invalid/articles/buyer-guide");
    assert.equal(options.body.get("detail"),"{}");
});
test("article requires thirty focused seconds and midpoint, once",()=>{
    const b=browser();b.advance(15);b.focus(false);b.advance(90);b.focus(true);b.advance(15);
    assert.deepEqual(b.names(),["pageview"]);b.near();b.advance(1);b.advance(80);
    assert.deepEqual(b.names(),["pageview","article_engaged"]);
    const c=browser();c.near();c.advance(29);assert.deepEqual(c.names(),["pageview"]);c.advance(1);
    assert.deepEqual(c.names(),["pageview","article_engaged"]);
});
test("withdrawal and tagged interactions",()=>{
    const b=browser();
    const el={dataset:{rbAction:"book",rbPlacement:"hero"}};
    const ev={isTrusted:true,target:{closest:q=>q.includes("rb-topic")||q.includes("rb-play")?null:el,validity:{valueMissing:true}}};
    for(const event of ["pointerdown","input","invalid","click"])b.events.get(event)(ev);
    assert.deepEqual(b.names(),["pageview","form_started","validation_blocked","cta_clicked"]);
    b.events.get("optionalCookiesDenied")();b.events.get("click")(ev);b.near();b.advance(50);
    assert.equal(b.wires.length,4);
});

test("optional media requires a deliberate control, excludes loops and completes once",()=>{
    const b=browser(), media={tagName:"VIDEO",autoplay:false,loop:true,dataset:{rbMedia:"overview"}};
    b.doc.getElementById=()=>media;
    const control={getAttribute:()=>"player"};
    const click={isTrusted:true,target:{closest:q=>q.includes("rb-play")?control:null}};
    const playback={isTrusted:true,target:media};
    b.events.get("click")(click);b.events.get("playing")(playback);b.events.get("ended")(playback);
    media.loop=false;b.events.get("playing")(playback);assert.deepEqual(b.names(),["pageview"]);
    b.events.get("click")(click);b.events.get("playing")(playback);b.events.get("ended")(playback);b.events.get("ended")(playback);
    assert.deepEqual(b.names(),["pageview","media_started","media_completed"]);
});

const {chromium}=require('playwright'),assert=require('assert'),fs=require('fs')
;(async()=>{
let b=await chromium.launch({executablePath:'/usr/bin/chromium',args:['--no-sandbox','--enable-unsafe-swiftshader','--use-angle=swiftshader']})
try{
let p=await b.newPage({viewport:{width:390,height:760},hasTouch:true})
await p.context().setOffline(true)
p.on('pageerror',e=>console.log('ERROR',e))
await p.setContent(fs.readFileSync('dist/index.html','utf8'),{timeout:40000})
await p.waitForSelector('#load',{state:'hidden'})
async function travel(key,label){
await p.keyboard.down(key);await p.waitForFunction(t=>document.querySelector('#action').textContent===t,label,{timeout:40000})
await p.keyboard.up(key);console.log('Reached',label)
}
await travel('w','进屋')
await p.tap('#act');assert.equal(await p.innerText('#where'),'四叶草花房')
await p.tap('#act');assert.equal(await p.innerText('#action'),'进屋')
await p.tap('#help');await p.locator('#trips button').nth(2).tap();await p.tap('#act')
await p.keyboard.down('d');await p.keyboard.down('w');await p.waitForFunction(()=>action.textContent==='打开木箱',null,{timeout:30000})
await p.keyboard.up('d');await p.keyboard.up('w');await p.tap('#act');console.log(await p.innerText('#hint'))
await p.waitForTimeout(1700);await p.screenshot({path:'/tmp/room3.jpg'})
await travel('w','熄灭壁炉');await p.tap('#act');console.log(await p.innerText('#hint'))
await p.tap('#exit');assert.equal(await p.innerText('#action'),'进屋');console.log('OK')
}finally{await b.close()}
})()

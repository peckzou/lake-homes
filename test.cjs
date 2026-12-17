const {chromium}=require('playwright');
(async()=>{
let b=await chromium.launch({executablePath:'/usr/bin/chromium',args:['--no-sandbox','--enable-unsafe-swiftshader','--use-angle=swiftshader']})
try{
let p=await b.newPage({viewport:{width:940,height:570}})
p.on('console',m=>console.log(m.text().slice(0,380)));p.on('pageerror',m=>console.log(m))
await p.goto('http://localhost:3000')
await p.waitForSelector('#load',{state:'hidden',timeout:14000})
async function shot(n){await p.waitForTimeout(500);console.log(n,await p.locator('#mode').innerText(),await p.locator('#action').innerText());await p.screenshot({path:'/tmp/'+n+'.jpg',quality:88,timeout:40000})}
await shot('walk')
await p.keyboard.press('e');await shot('sail')
await p.keyboard.down('a');await p.waitForTimeout(3100);await p.keyboard.up('a');await shot('lakeplay')
await p.keyboard.press('r');await p.keyboard.press('e');await p.keyboard.press('e')
await p.setViewportSize({width:390,height:790});await shot('touch')
}finally{await b.close()}
})()

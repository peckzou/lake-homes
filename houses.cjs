const {chromium}=require('playwright'),assert=require('assert')
;(async()=>{
let b=await chromium.launch({executablePath:'/usr/bin/chromium',args:['--no-sandbox','--enable-unsafe-swiftshader','--use-angle=swiftshader']})
try{
let p=await b.newPage({viewport:{width:860,height:540},hasTouch:true})
p.on('pageerror',m=>console.log('ERROR',m));p.on('console',m=>console.log(m.text().slice(0,230)))
await p.goto('http://localhost:3000');await p.waitForSelector('#load',{state:'hidden'})
const status=()=>p.evaluate(()=>[mode.textContent,document.getElementById('where').textContent,action.textContent])
for(let i=0;i<3;i++){
 await p.keyboard.press('m')
 await p.locator('#trips button').nth(i).click()
 console.log(await status());assert.equal((await status())[2],'进屋')
 await p.keyboard.press('e');console.log(await status());assert.equal((await status())[2],'出门')
 await p.waitForTimeout(2000)
 await p.screenshot({path:'/tmp/room'+i+'.jpg'})
 if(i<2){
 await p.keyboard.down('w')
 await p.waitForFunction(()=>action.textContent.includes('浇水')||action.textContent.includes('泡一壶茶'),null,{timeout:30000})
 await p.keyboard.up('w')
 await p.keyboard.press('e');console.log(await status(),await p.innerText('#hint'))
 }
 await p.tap('#exit');assert.equal((await status())[2],'进屋')
}
console.log('OK')
}finally{await b.close()}
})()

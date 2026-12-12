import paired as p
import threading, subprocess
with p.ThreadingHTTPServer(("127.0.0.1",0),p.Handler) as srv:
    threading.Thread(target=srv.serve_forever,daemon=True).start()
    subprocess.run(["node","-e", """
const {chromium}=require('./dashboard/node_modules/playwright');
(async()=>{
const b=await chromium.launch({channel:'chrome',headless:true});
try{
const soc=await b.newPage(), control=await b.newPage();
soc.on('pageerror', console.error);
const root=process.argv[1];
await soc.goto(root+'/soc');
await control.goto(root+process.argv[2]);
for(const id of ['normal','burst','spray','wave']){
 await control.click('#'+id,{timeout:4000});
 await control.waitForFunction(()=>document.querySelector('output').textContent.includes('Recorded'),null,{timeout:4000});
 const sid=(await control.locator('output').innerText()).split(' ').pop();
 await soc.getByText(sid,{exact:false}).first().waitFor({timeout:4000});
 console.log(id,await soc.locator('[role=status]').first().innerText({timeout:2000}));
}
}finally{await b.close()}
})()
""",f"http://127.0.0.1:{srv.server_port}",p.KEY],check=True)
    srv.shutdown()

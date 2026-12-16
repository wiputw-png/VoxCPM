// Cloudflare Worker: serves the UI and forwards /api/tts to the VoxCPM backend.
// Vars/secrets: BACKEND_URL (e.g. https://tts.example.com), API_TOKEN (optional secret)
const HTML = `<!doctype html><html lang="th"><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1"><title>VoxCPM TTS</title>
<style>body{font-family:system-ui,sans-serif;max-width:640px;margin:2rem auto;padding:0 1rem}
textarea,input{width:100%;box-sizing:border-box;padding:.6rem;font-size:1rem;margin:.3rem 0 1rem}
button{padding:.7rem 1.4rem;font-size:1rem;border:0;border-radius:8px;background:#f6821f;color:#fff;cursor:pointer}
button:disabled{opacity:.5}#err{color:#c00}</style>
<h1>🎙️ VoxCPM — แปลงข้อความเป็นเสียง</h1>
<label>ข้อความ</label><textarea id="t" rows="5" maxlength="500" placeholder="พิมพ์ข้อความที่ต้องการให้อ่าน..."></textarea>
<label>สไตล์เสียง (ไม่บังคับ)</label><input id="s" placeholder="เช่น young woman, gentle voice">
<button id="b">สร้างเสียง</button><p id="m"></p><p id="err"></p><audio id="a" controls hidden style="width:100%"></audio>
<script>
const $=i=>document.getElementById(i);
$("b").onclick=async()=>{
 const text=$("t").value.trim(); if(!text){$("err").textContent="กรุณาพิมพ์ข้อความ";return}
 $("b").disabled=true;$("err").textContent="";$("m").textContent="กำลังสร้างเสียง...";
 try{const r=await fetch("/api/tts",{method:"POST",headers:{"content-type":"application/json"},body:JSON.stringify({text,style:$("s").value})});
  if(!r.ok)throw new Error(await r.text());
  $("a").src=URL.createObjectURL(await r.blob());$("a").hidden=false;$("a").play();$("m").textContent="เสร็จแล้ว";
 }catch(e){$("m").textContent="";$("err").textContent="ผิดพลาด: "+e.message}
 $("b").disabled=false};
</script></html>`;

export default {
  async fetch(req, env) {
    const url = new URL(req.url);
    if (url.pathname === "/api/tts" && req.method === "POST") {
      if (!env.BACKEND_URL) return new Response("ยังไม่ได้เชื่อมต่อ backend ของ VoxCPM (ตั้งค่า BACKEND_URL)", { status: 503 });
      const body = await req.text();
      if (body.length > 2000) return new Response("ข้อความยาวเกินไป", { status: 413 });
      return fetch(env.BACKEND_URL.replace(/\/$/, "") + "/tts", {
        method: "POST",
        headers: { "content-type": "application/json", authorization: "Bearer " + (env.API_TOKEN || "") },
        body,
      });
    }
    return new Response(HTML, { headers: { "content-type": "text/html; charset=utf-8" } });
  },
};

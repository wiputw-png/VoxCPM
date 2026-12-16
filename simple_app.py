"""VoxCPM — หน้าเว็บแบบง่าย สวย ใช้ง่าย
รัน: python simple_app.py   แล้วเปิด http://localhost:7860
"""
import argparse
import numpy as np
import gradio as gr

p = argparse.ArgumentParser()
p.add_argument("--model", default="openbmb/VoxCPM2")
p.add_argument("--port", type=int, default=7860)
p.add_argument("--device", default="auto")
p.add_argument("--preview", action="store_true", help="ดูหน้าตาเฉยๆ ไม่โหลดโมเดล")
args = p.parse_args()

model, SR = None, 24000
if not args.preview:
    from voxcpm import VoxCPM
    print("กำลังโหลดโมเดล... (ครั้งแรกจะดาวน์โหลดนานหน่อย)")
    model = VoxCPM.from_pretrained(args.model, load_denoiser=False, optimize=False, device=args.device)
    SR = model.tts_model.sample_rate

EXAMPLES = [
    ["สวัสดีครับ ยินดีต้อนรับ วันนี้อากาศดีมากเลยนะครับ", ""],
    ["เรือเหล็กลำใหญ่ใช้เหล็กหลายเหล็ก", ""],
    ["ไก่ไข่ไข่ไก่ ไก่ขันขัน ไก่ไข่ไก่ไข่", "เสียงผู้ชาย พูดเร็ว สนุกสนาน"],
    ["Hello! This is a quick test of the voice model.", "young woman, gentle and sweet voice"],
]
MAX_CHARS = 300

CSS = """
.gradio-container {max-width: 860px !important; margin: auto !important;}
#hero {text-align:center; padding: 28px 0 8px;}
#hero h1 {font-size: 2.2rem; margin: 0; background: linear-gradient(90deg,#f6821f,#e94b8b);
          -webkit-background-clip: text; -webkit-text-fill-color: transparent;}
#hero p {opacity:.7; margin: 6px 0 0;}
#go {font-size: 1.15rem; padding: 14px; border-radius: 14px;}
#text textarea {font-size: 1.1rem; line-height: 1.6;}
footer {display:none !important;}
"""
theme = gr.themes.Soft(primary_hue="orange", secondary_hue="pink", radius_size="lg",
                       font=[gr.themes.GoogleFont("Noto Sans Thai"), "system-ui", "sans-serif"])


def tts(text, style, ref_audio, steps, cfg, progress=gr.Progress()):
    text = (text or "").strip()
    if not text:
        raise gr.Error("กรุณาพิมพ์ข้อความก่อน")
    if len(text) > MAX_CHARS:
        raise gr.Error(f"ข้อความยาวเกิน {MAX_CHARS} ตัวอักษร ลองแบ่งเป็นหลายส่วนเพื่อให้เร็วขึ้น")
    progress(0.1, desc="กำลังสร้างเสียง... (เครื่องที่ไม่มี GPU อาจใช้เวลาหลายสิบวินาที)")
    if model is None:  # preview
        t = np.linspace(0, 1, SR)
        return SR, (0.2 * np.sin(2 * np.pi * 440 * t)).astype("float32")
    if style and style.strip():
        text = f"({style.strip()}){text}"
    wav = model.generate(text=text, reference_wav_path=ref_audio or None,
                         inference_timesteps=int(steps), cfg_value=float(cfg))
    return SR, wav


with gr.Blocks(title="VoxCPM · แปลงข้อความเป็นเสียง") as demo:
    gr.HTML('<div id="hero"><h1>🎙️ VoxCPM</h1><p>พิมพ์ข้อความ แล้วให้ AI อ่านออกเสียงให้</p></div>')
    text = gr.Textbox(label="ข้อความที่ต้องการให้อ่าน", lines=5, max_lines=10, elem_id="text",
                      placeholder="พิมพ์หรือวางข้อความที่นี่ (แนะนำประโยคสั้นๆ ก่อน จะได้เร็ว)...",
                      info=f"ไม่เกิน {MAX_CHARS} ตัวอักษร")
    style = gr.Textbox(label="สไตล์เสียง (ไม่ต้องใส่ก็ได้)",
                       placeholder="เช่น เสียงผู้หญิงนุ่มนวล / young man, calm and deep voice")
    gr.Examples(EXAMPLES, inputs=[text, style], label="ลองกดตัวอย่างเหล่านี้")
    with gr.Accordion("🎭 โคลนเสียงจากไฟล์ตัวอย่าง (ไม่บังคับ)", open=False):
        ref = gr.Audio(label="อัปโหลดหรืออัดเสียงตัวอย่าง 5–15 วินาที", type="filepath",
                       sources=["upload", "microphone"])
    with gr.Accordion("⚙️ ตั้งค่าขั้นสูง", open=False):
        steps = gr.Slider(4, 30, value=10, step=1, label="คุณภาพ (steps) — มาก = ดีขึ้นแต่ช้าลง")
        cfg = gr.Slider(1.0, 3.0, value=2.0, step=0.1, label="CFG")
    btn = gr.Button("✨ สร้างเสียง", variant="primary", elem_id="go")
    out = gr.Audio(label="ผลลัพธ์ (กดดาวน์โหลดได้ที่ไอคอนมุมขวา)", type="numpy", autoplay=True)
    btn.click(tts, [text, style, ref, steps, cfg], out)

demo.queue(max_size=5).launch(server_name="127.0.0.1", server_port=args.port, theme=theme, css=CSS)
